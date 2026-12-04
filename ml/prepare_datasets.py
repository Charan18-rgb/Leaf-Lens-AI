"""Dataset verification, leaf_id split manifest generation, and PlantDoc audit."""

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from PIL import Image
from sklearn.model_selection import GroupShuffleSplit

SELECTED_15_CLASSES = [
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
]

REDUCED_6_CLASSES = [
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
]

# Strictly verified matching disease classes between PlantVillage and Original PlantDoc GitHub
PLANTDOC_VERIFIED_MAP = {
    "Tomato leaf bacterial spot": "Tomato___Bacterial_spot",
    "Tomato Early blight leaf": "Tomato___Early_blight",
    "Tomato leaf late blight": "Tomato___Late_blight",
    "Tomato mold leaf": "Tomato___Leaf_Mold",
    "Tomato Septoria leaf spot": "Tomato___Septoria_leaf_spot",
    "Tomato leaf mosaic virus": "Tomato___Tomato_mosaic_virus",
    "Potato leaf early blight": "Potato___Early_blight",
    "Potato leaf late blight": "Potato___Late_blight",
}


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_plantdoc(plantdoc_dir: Path, out_manifest: Path) -> None:
    """Audit Original PlantDoc train/test folders, duplicates, and verified test subset."""
    train_dir = plantdoc_dir / "train"
    test_dir = plantdoc_dir / "test"
    if not train_dir.exists() or not test_dir.exists():
        raise FileNotFoundError(f"Expected train/ and test/ inside {plantdoc_dir}")

    train_hashes: dict[str, list[str]] = {}
    train_count = 0
    corrupted_files: list[str] = []

    for p in train_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            train_count += 1
            digest = md5_file(p)
            train_hashes.setdefault(digest, []).append(str(p.relative_to(plantdoc_dir)))

    verified_test_samples: list[dict[str, str]] = []
    contaminated_duplicates: list[str] = []
    test_count = 0
    class_counts: Counter[str] = Counter()
    all_test_class_counts: Counter[str] = Counter()

    for p in test_dir.rglob("*"):
        if not (p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png")):
            continue
        test_count += 1
        label = p.parent.name
        all_test_class_counts[label] += 1
        try:
            with Image.open(p) as im:
                im.verify()
        except Exception:
            corrupted_files.append(str(p.relative_to(plantdoc_dir)))
            continue

        digest = md5_file(p)
        if digest in train_hashes:
            contaminated_duplicates.append(str(p.relative_to(plantdoc_dir)))
            continue
        if label in PLANTDOC_VERIFIED_MAP:
            pv_class = PLANTDOC_VERIFIED_MAP[label]
            verified_test_samples.append(
                {
                    "path": str(p.resolve()),
                    "plantdoc_label": label,
                    "plantvillage_class": pv_class,
                }
            )
            class_counts[pv_class] += 1

    git_sha = None
    try:
        git_sha = subprocess.check_output(
            ["git", "-C", str(plantdoc_dir), "rev-parse", "HEAD"], text=True
        ).strip()
    except Exception:
        pass

    report = {
        "repository": "https://github.com/pratikkayal/PlantDoc-Dataset",
        "commit_sha": git_sha,
        "total_train_files": train_count,
        "total_test_files": test_count,
        "total_files": train_count + test_count,
        "corrupted_test_files": corrupted_files,
        "cross_split_duplicate_count": len(contaminated_duplicates),
        "cross_split_duplicates": contaminated_duplicates,
        "all_test_label_counts": dict(all_test_class_counts),
        "verified_eval_class_counts": dict(class_counts),
        "verified_eval_samples": verified_test_samples,
    }
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        f"PlantDoc audit saved to {out_manifest}: {train_count} train, {test_count} test, "
        f"{len(contaminated_duplicates)} cross-split duplicates excluded, "
        f"{len(verified_test_samples)} clean verified test samples."
    )


def _resolve_leaf_id(file_name: str, class_name: str, leaf_map: dict[str, list[str]]) -> str:
    """Replicate official mohanty/PlantVillage leaf_id resolution from plant_village.py."""
    image_identifier = file_name.replace("_final_masked", "")
    if "___" in image_identifier:
        image_identifier = image_identifier.split("___")[-1]
    image_identifier = image_identifier.split("copy")[0]
    for ext in (".jpg", ".JPG", ".png", ".PNG"):
        image_identifier = image_identifier.replace(ext, "")
    image_identifier = image_identifier.strip()
    lookup_key = image_identifier.lower()

    if lookup_key in leaf_map:
        suggestions = leaf_map[lookup_key]
        if len(suggestions) == 1:
            return suggestions[0]
        for suggestion in suggestions:
            if class_name in suggestion:
                return suggestion
    return f"fallback_{image_identifier}"


def export_plantvillage_from_hf(output_dir: Path, scope: str = "15") -> None:
    """Download mohanty/PlantVillage color archive via HF Hub and export leaf-grouped splits."""
    import io
    import zipfile
    from huggingface_hub import dataset_info, hf_hub_download

    target_classes = set(SELECTED_15_CLASSES if scope == "15" else REDUCED_6_CLASSES)
    info = dataset_info("mohanty/PlantVillage")
    revision_sha = info.sha

    train_txt = Path(
        hf_hub_download("mohanty/PlantVillage", "splits/color_train.txt", repo_type="dataset", revision=revision_sha)
    )
    test_txt = Path(
        hf_hub_download("mohanty/PlantVillage", "splits/color_test.txt", repo_type="dataset", revision=revision_sha)
    )
    leaf_map_path = Path(
        hf_hub_download("mohanty/PlantVillage", "leaf_grouping/leaf-map.json", repo_type="dataset", revision=revision_sha)
    )
    data_zip_path = Path(
        hf_hub_download("mohanty/PlantVillage", "data.zip", repo_type="dataset", revision=revision_sha)
    )

    leaf_map: dict[str, list[str]] = json.loads(leaf_map_path.read_text(encoding="utf-8"))
    raw_train_paths = [l.strip() for l in train_txt.read_text(encoding="utf-8").splitlines() if l.strip()]
    raw_test_paths = [l.strip() for l in test_txt.read_text(encoding="utf-8").splitlines() if l.strip()]

    def _filter_entries(paths: list[str]) -> list[tuple[str, str, str]]:
        filtered = []
        for rel in paths:
            parts = rel.split("/")
            if len(parts) >= 4 and parts[2] in target_classes:
                cls_name = parts[2]
                fname = parts[3]
                filtered.append((rel, cls_name, _resolve_leaf_id(fname, cls_name, leaf_map)))
        return filtered

    train_entries = _filter_entries(raw_train_paths)
    test_entries = _filter_entries(raw_test_paths)

    groups = [item[2] for item in train_entries]
    gss = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=42)
    tr_pos, val_pos = next(gss.split(train_entries, groups=groups))
    tr_entries = [train_entries[p] for p in tr_pos]
    val_entries = [train_entries[p] for p in val_pos]

    output_dir.mkdir(parents=True, exist_ok=True)
    counts: dict[str, Counter[str]] = {"train": Counter(), "val": Counter(), "test": Counter()}
    corrupted_count = 0

    with zipfile.ZipFile(data_zip_path, "r") as zf:
        for split_name, entries in [("train", tr_entries), ("val", val_entries), ("test", test_entries)]:
            for idx, (rel_path, cls_name, _leaf_id) in enumerate(entries):
                cls_dir = output_dir / split_name / cls_name
                cls_dir.mkdir(parents=True, exist_ok=True)
                try:
                    raw_bytes = zf.read(rel_path)
                    with Image.open(io.BytesIO(raw_bytes)) as im:
                        rgb = im.convert("RGB")
                        rgb.save(cls_dir / f"{split_name}_{idx}.jpg", format="JPEG", quality=95)
                    counts[split_name][cls_name] += 1
                except Exception:
                    corrupted_count += 1

    meta = {
        "dataset": "mohanty/PlantVillage",
        "revision_sha": revision_sha,
        "config": "color",
        "license": "CC BY-SA 3.0",
        "has_leaf_id": True,
        "raw_total_train": len(raw_train_paths),
        "raw_total_test": len(raw_test_paths),
        "raw_total_images": len(raw_train_paths) + len(raw_test_paths),
        "scope": scope,
        "classes": sorted(target_classes),
        "corrupted_skipped": corrupted_count,
        "counts": {k: dict(v) for k, v in counts.items()},
        "split_totals": {k: sum(v.values()) for k, v in counts.items()},
    }
    (output_dir / "split_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(
        f"Exported PlantVillage rev={revision_sha} ({scope}-class): "
        f"train={meta['split_totals']['train']}, val={meta['split_totals']['val']}, test={meta['split_totals']['test']}"
    )


def clone_plantdoc(target_dir: Path) -> None:
    """Clone Original PlantDoc GitHub repository and extract safely on Windows."""
    if not (target_dir / ".git").exists():
        subprocess.run(
            [
                "git",
                "-c",
                "http.sslBackend=openssl",
                "clone",
                "--no-checkout",
                "--depth",
                "1",
                "https://github.com/pratikkayal/PlantDoc-Dataset.git",
                str(target_dir),
            ],
            check=True,
        )

    if (target_dir / ".extracted_ok").exists():
        return

    # Extract blobs via git cat-file blob <sha> to bypass Windows '?' and MAX_PATH limits
    tree_out = subprocess.check_output(
        ["git", "-C", str(target_dir), "ls-tree", "-r", "HEAD"],
        text=True,
    )
    sanitized_count = 0
    for line in tree_out.splitlines():
        if not line.strip():
            continue
        meta, rel_path = line.split("\t", 1)
        blob_sha = meta.split()[2]
        safe_rel = rel_path.replace("?", "_").replace(":", "_").replace("*", "_")
        p_rel = Path(safe_rel)
        if len(p_rel.name) > 100:
            safe_rel = str(p_rel.with_name(f"{p_rel.stem[:60]}_{blob_sha[:8]}{p_rel.suffix}"))
        if safe_rel != rel_path:
            sanitized_count += 1
        dest = target_dir / safe_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        blob = subprocess.check_output(
            ["git", "-C", str(target_dir), "cat-file", "blob", blob_sha]
        )
        dest.write_bytes(blob)
    (target_dir / ".extracted_ok").write_text("ok", encoding="utf-8")
    print(f"Extracted PlantDoc tree to {target_dir} ({sanitized_count} Windows paths sanitized)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare and verify LeafLens datasets.")
    parser.add_argument("--data-root", type=Path, default=Path("data"))
    parser.add_argument("--scope", choices=["15", "6"], default="15")
    parser.add_argument("--skip-pv", action="store_true")
    parser.add_argument("--skip-plantdoc", action="store_true")
    args = parser.parse_args()

    if not args.skip_pv:
        export_plantvillage_from_hf(args.data_root / "plantvillage", scope=args.scope)
    if not args.skip_plantdoc:
        pd_dir = args.data_root / "PlantDoc-Dataset"
        clone_plantdoc(pd_dir)
        audit_plantdoc(pd_dir, args.data_root / "plantdoc_audit.json")


if __name__ == "__main__":
    main()
