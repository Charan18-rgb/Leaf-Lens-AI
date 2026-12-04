"""Evaluation script: PlantVillage metrics, confusion matrix PNG, threshold sweep, and PlantDoc audit."""

import argparse
import json
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

BACKEND_ROOT = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.ml_inference import build_model  # noqa: E402
from app.services.preprocessing import IMAGENET_MEAN, IMAGENET_STD  # noqa: E402


def _save_confusion_matrix_png(cm: np.ndarray, class_names: list[str], out_png: Path) -> None:
    short_names = [c.replace("___", "\n").replace("_", " ") for c in class_names]
    fig, ax = plt.subplots(figsize=(12, 10))
    im = ax.imshow(cm, interpolation="nearest", cmap="Greens")
    ax.figure.colorbar(im, ax=ax)
    ax.set(
        xticks=np.arange(len(class_names)),
        yticks=np.arange(len(class_names)),
        xticklabels=short_names,
        yticklabels=short_names,
        ylabel="True Label",
        xlabel="Predicted Label",
        title="LeafLens AI – PlantVillage Test Confusion Matrix",
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor", fontsize=8)
    plt.setp(ax.get_yticklabels(), fontsize=8)

    thresh = cm.max() / 2.0 if cm.size else 0.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j,
                i,
                format(cm[i, j], "d"),
                ha="center",
                va="center",
                fontsize=7,
                color="white" if cm[i, j] > thresh else "black",
            )
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)


def evaluate_in_domain(
    model: torch.nn.Module,
    test_dir: Path,
    class_names: list[str],
    image_size: int,
    mean: tuple[float, float, float],
    std: tuple[float, float, float],
    cm_out_png: Path,
) -> dict:
    tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean, std),
        ]
    )
    ds = datasets.ImageFolder(test_dir, transform=tf)
    loader = DataLoader(ds, batch_size=32, shuffle=False)

    y_true: list[int] = []
    y_pred: list[int] = []
    max_probs: list[float] = []
    latencies_ms: list[float] = []

    model.eval()
    device = next(model.parameters()).device
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device)
            t0 = time.perf_counter()
            logits = model(x)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            latencies_ms.append(elapsed_ms / x.size(0))
            probs = torch.softmax(logits, dim=1)
            confs, preds = torch.max(probs, dim=1)
            y_pred.extend(preds.cpu().tolist())
            max_probs.extend(confs.cpu().tolist())
            y_true.extend(y.tolist())

    cm = confusion_matrix(y_true, y_pred)
    _save_confusion_matrix_png(cm, class_names, cm_out_png)

    # Empirical threshold analysis (0.50 to 0.85)
    y_true_arr = np.array(y_true)
    y_pred_arr = np.array(y_pred)
    prob_arr = np.array(max_probs)
    threshold_sweep = []
    for thr in [0.50, 0.60, 0.65, 0.75, 0.85]:
        mask = prob_arr >= thr
        coverage = float(np.mean(mask))
        acc_kept = float(np.mean(y_true_arr[mask] == y_pred_arr[mask])) if np.any(mask) else 0.0
        threshold_sweep.append(
            {
                "threshold": thr,
                "accepted_fraction": round(coverage, 4),
                "accepted_accuracy": round(acc_kept, 4),
            }
        )

    return {
        "test_samples": len(y_true),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_precision": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_recall": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "avg_inference_latency_ms": round(float(np.mean(latencies_ms)), 3),
        "threshold_sweep": threshold_sweep,
        "classification_report": classification_report(
            y_true, y_pred, target_names=class_names, output_dict=True, zero_division=0
        ),
        "confusion_matrix": cm.tolist(),
        "confusion_matrix_image": str(cm_out_png),
    }


def evaluate_plantdoc_exploratory(
    model: torch.nn.Module,
    audit_json: Path,
    class_names: list[str],
    image_size: int,
    mean: tuple[float, float, float],
    std: tuple[float, float, float],
) -> dict:
    """Evaluate separately on clean verified PlantDoc samples (exploratory only)."""
    audit = json.loads(audit_json.read_text(encoding="utf-8"))
    samples = audit.get("verified_eval_samples", [])
    tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean, std),
        ]
    )

    y_true: list[str] = []
    y_pred: list[str] = []
    device = next(model.parameters()).device
    model.eval()
    with torch.no_grad():
        for item in samples:
            target_cls = item["plantvillage_class"]
            if target_cls not in class_names:
                continue
            img = Image.open(item["path"]).convert("RGB")
            tensor = tf(img).unsqueeze(0).to(device)
            pred_idx = int(model(tensor).argmax(dim=1).item())
            y_true.append(target_cls)
            y_pred.append(class_names[pred_idx])

    if not y_true:
        return {"note": "No matching verified PlantDoc samples for this class set.", "sample_count": 0}

    return {
        "note": "Exploratory cross-domain field evaluation on clean verified PlantDoc test images only.",
        "sample_count": len(y_true),
        "exploratory_accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "exploratory_macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "per_class_report": classification_report(y_true, y_pred, output_dict=True, zero_division=0),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate LeafLens model on PlantVillage and PlantDoc.")
    parser.add_argument("--model-path", type=Path, default=Path("backend/models/leaflens_model.pth"))
    parser.add_argument("--pv-test-dir", type=Path, default=Path("data/plantvillage/test"))
    parser.add_argument("--pv-val-dir", type=Path, default=Path("data/plantvillage/val"))
    parser.add_argument("--plantdoc-audit", type=Path, default=Path("data/plantdoc_audit.json"))
    parser.add_argument("--out-report", type=Path, default=Path("ml/evaluation_report.json"))
    parser.add_argument("--out-cm", type=Path, default=Path("ml/confusion_matrix.png"))
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ckpt = torch.load(args.model_path, map_location=device, weights_only=True)
    class_names = ckpt["class_names"]
    norm = ckpt.get("normalization", {})
    mean = tuple(norm.get("mean", IMAGENET_MEAN))
    std = tuple(norm.get("std", IMAGENET_STD))

    model = build_model(ckpt["architecture"], num_classes=len(class_names), pretrained=False)
    model.load_state_dict(ckpt["state_dict"])
    model.to(device)

    report = {
        "model_path": str(args.model_path),
        "architecture": ckpt["architecture"],
        "device_evaluated": str(device),
        "in_domain_plantvillage_test": evaluate_in_domain(
            model, args.pv_test_dir, class_names, int(ckpt["image_size"]), mean, std, args.out_cm
        ),
    }
    if args.pv_val_dir.exists():
        report["in_domain_plantvillage_val"] = evaluate_in_domain(
            model,
            args.pv_val_dir,
            class_names,
            int(ckpt["image_size"]),
            mean,
            std,
            args.out_cm.with_name("confusion_matrix_val.png"),
        )
    if args.plantdoc_audit.exists():
        report["exploratory_plantdoc"] = evaluate_plantdoc_exploratory(
            model, args.plantdoc_audit, class_names, int(ckpt["image_size"]), mean, std
        )

    args.out_report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Evaluation report written to {args.out_report}")


if __name__ == "__main__":
    main()
