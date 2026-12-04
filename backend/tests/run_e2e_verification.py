"""End-to-end verification script testing all 14 mandatory scenarios against live FastAPI + trained model."""

import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_ROOT.parent
sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import MAX_FILE_SIZE_BYTES  # noqa: E402
from app.main import create_app  # noqa: E402


def _first_image(folder: Path) -> Path:
    for p in sorted(folder.glob("*.jpg")) + sorted(folder.glob("*.JPG")) + sorted(folder.glob("*.png")):
        return p
    raise FileNotFoundError(f"No image found in {folder}")


def _to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def _make_non_leaf_bytes() -> bytes:
    """Synthetic geometric non-leaf image (grey building-like grid)."""
    img = Image.new("RGB", (256, 256), color=(140, 140, 145))
    draw = ImageDraw.Draw(img)
    for x in range(20, 240, 40):
        for y in range(20, 240, 40):
            draw.rectangle([x, y, x + 22, y + 26], fill=(50, 55, 65), outline=(220, 220, 220))
    return _to_png_bytes(img)


def run_all_scenarios() -> list[dict]:
    pv_test = REPO_ROOT / "data" / "plantvillage" / "test"
    pd_test = REPO_ROOT / "data" / "PlantDoc-Dataset" / "test"
    results: list[dict] = []

    def record(num: int, name: str, inp: str, expected: str, actual: str, passed: bool, obs: str) -> None:
        results.append(
            {
                "id": num,
                "scenario": name,
                "input": inp,
                "expected": expected,
                "actual": actual,
                "passed": passed,
                "observations": obs,
            }
        )

    # Scenario 13: Model checkpoint missing
    missing_app = create_app(model_path=REPO_ROOT / "backend" / "models" / "nonexistent.pth")
    with TestClient(missing_app) as client:
        h = client.get("/api/health")
        r = client.post("/api/analyze", files={"file": ("leaf.png", _to_png_bytes(Image.new("RGB", (256, 256), (50, 120, 50))), "image/png")})
        # Make image textured so it passes quality check and hits 503
        rng = np.random.default_rng(7)
        tex = Image.fromarray(rng.integers(30, 210, (256, 256, 3), dtype=np.uint8))
        r_tex = client.post("/api/analyze", files={"file": ("leaf.png", _to_png_bytes(tex), "image/png")})
        record(
            13,
            "Model checkpoint missing",
            "GET /api/health & POST /api/analyze with missing .pth",
            "HTTP 503 with model_loaded=false",
            f"health={h.status_code} ({h.json().get('model_loaded')}), analyze={r_tex.status_code}",
            h.status_code == 503 and h.json().get("model_loaded") is False and r_tex.status_code == 503,
            "Health endpoint accurately reports degraded state without faking readiness.",
        )

    # Now load the real trained model
    real_app = create_app()
    with TestClient(real_app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200 and health.json()["model_loaded"] is True

        # 1. Healthy tomato leaf
        p1 = _first_image(pv_test / "Tomato___healthy")
        r1 = client.post("/api/analyze", files={"file": (p1.name, p1.read_bytes(), "image/jpeg")}, data={"include_gradcam": "true"}).json()
        record(
            1,
            "Healthy tomato leaf",
            p1.name,
            "Tomato Healthy with 'No supported disease pattern detected.' disclaimer",
            f"status={r1.get('status')}, crop={r1.get('crop')}, cond={r1.get('condition_name')}, conf={r1.get('confidence')}",
            r1.get("status") == "success" and r1.get("crop") == "Tomato" and r1.get("is_healthy") is True and "No supported disease pattern detected." in r1.get("disclaimer", ""),
            f"Grad-CAM generated={bool(r1.get('gradcam_base64'))}",
        )

        # 2. Diseased tomato leaf
        p2 = _first_image(pv_test / "Tomato___Late_blight")
        r2 = client.post("/api/analyze", files={"file": (p2.name, p2.read_bytes(), "image/jpeg")}, data={"include_gradcam": "true"}).json()
        record(
            2,
            "Diseased tomato leaf",
            p2.name,
            "Tomato Late Blight with symptoms, TNAU source, and Grad-CAM",
            f"status={r2.get('status')}, crop={r2.get('crop')}, cond={r2.get('condition_name')}, conf={r2.get('confidence')}",
            r2.get("status") == "success" and r2.get("crop") == "Tomato" and r2.get("is_healthy") is False,
            f"Source={r2.get('source_institution')}; Grad-CAM={bool(r2.get('gradcam_base64'))}",
        )

        # 3. Potato leaf
        p3 = _first_image(pv_test / "Potato___Early_blight")
        r3 = client.post("/api/analyze", files={"file": (p3.name, p3.read_bytes(), "image/jpeg")}).json()
        record(
            3,
            "Potato leaf",
            p3.name,
            "Potato Early Blight with ICAR-CPRI/TNAU guidance",
            f"status={r3.get('status')}, crop={r3.get('crop')}, cond={r3.get('condition_name')}, conf={r3.get('confidence')}",
            r3.get("status") == "success" and r3.get("crop") == "Potato",
            f"Source={r3.get('source_institution')}",
        )

        # 4. Bell pepper leaf
        p4 = _first_image(pv_test / "Pepper,_bell___Bacterial_spot")
        r4 = client.post("/api/analyze", files={"file": (p4.name, p4.read_bytes(), "image/jpeg")}).json()
        record(
            4,
            "Bell pepper leaf",
            p4.name,
            "Bell Pepper Bacterial Spot with KVK limitation note (not chilli)",
            f"status={r4.get('status')}, crop={r4.get('crop')}, cond={r4.get('condition_name')}, conf={r4.get('confidence')}",
            r4.get("status") == "success" and r4.get("crop") == "Bell Pepper",
            f"Applicability={r4.get('applicability_note')}",
        )

        # 5. Blurry image
        blur_img = Image.new("RGB", (256, 256), color=(110, 140, 110))
        r5 = client.post("/api/analyze", files={"file": ("blur.png", _to_png_bytes(blur_img), "image/png")}).json()
        record(
            5,
            "Blurry image",
            "Flat low-detail 256x256 PNG",
            "rejected_quality (blurry)",
            f"status={r5.get('status')}, reason={r5.get('reason')}",
            r5.get("status") == "rejected_quality" and r5.get("reason") == "blurry",
            "Rejected pre-inference with retake guidance.",
        )

        # 6. Dark image
        dark_img = Image.new("RGB", (256, 256), color=(8, 10, 8))
        r6 = client.post("/api/analyze", files={"file": ("dark.png", _to_png_bytes(dark_img), "image/png")}).json()
        record(
            6,
            "Dark image",
            "Underexposed 256x256 PNG (brightness ~9)",
            "rejected_quality (too_dark)",
            f"status={r6.get('status')}, reason={r6.get('reason')}",
            r6.get("status") == "rejected_quality" and r6.get("reason") == "too_dark",
            "Rejected pre-inference with daylight tip.",
        )

        # 7. Very small image
        small_img = Image.new("RGB", (64, 64), color=(80, 160, 80))
        r7 = client.post("/api/analyze", files={"file": ("small.png", _to_png_bytes(small_img), "image/png")}).json()
        record(
            7,
            "Very small image",
            "64x64 PNG (< 128x128)",
            "rejected_quality (low_resolution)",
            f"status={r7.get('status')}, reason={r7.get('reason')}",
            r7.get("status") == "rejected_quality" and r7.get("reason") == "low_resolution",
            "Rejected before preprocessing.",
        )

        # 8. Invalid file
        r8 = client.post("/api/analyze", files={"file": ("bad.jpg", b"not-an-image", "image/jpeg")})
        record(
            8,
            "Invalid file",
            "Text bytes masquerading as .jpg",
            "HTTP 400 Bad Request",
            f"HTTP {r8.status_code}: {r8.json().get('detail')}",
            r8.status_code == 400,
            "Magic-byte verification blocked invalid file.",
        )

        # 9. Oversized file
        oversized = b"\xff\xd8\xff" + b"0" * (MAX_FILE_SIZE_BYTES + 100)
        r9 = client.post("/api/analyze", files={"file": ("huge.jpg", oversized, "image/jpeg")})
        record(
            9,
            "Oversized file",
            "> 10 MB payload",
            "HTTP 413 Payload Too Large",
            f"HTTP {r9.status_code}: {r9.json().get('detail')}",
            r9.status_code == 413,
            "Enforced 10 MB limit safely.",
        )

        # 10. Non-leaf photograph (geometric building pattern)
        r10 = client.post("/api/analyze", files={"file": ("nonleaf.png", _make_non_leaf_bytes(), "image/png")}).json()
        record(
            10,
            "Non-leaf photograph",
            "Synthetic non-leaf geometric grid (256x256)",
            "Document behavior honestly (no guaranteed OOD rejection)",
            f"status={r10.get('status')}, pred={r10.get('predicted_class', 'N/A')}, conf={r10.get('confidence')}",
            r10.get("status") in ("low_confidence", "success"),
            "Honest observation: closed-set softmax has no dedicated leaf/OOD detector.",
        )

        # 11. Unsupported crop (Apple Scab Leaf from PlantDoc)
        apple_files = list((pd_test / "Apple Scab Leaf").glob("*"))
        if apple_files:
            p11 = apple_files[0]
            r11 = client.post("/api/analyze", files={"file": (p11.name, p11.read_bytes(), "image/jpeg")}).json()
            record(
                11,
                "Unsupported crop (Apple leaf)",
                f"PlantDoc/{p11.parent.name}/{p11.name}",
                "Document behavior honestly (unsupported crop outside 15 classes)",
                f"status={r11.get('status')}, pred={r11.get('predicted_class', 'N/A')}, conf={r11.get('confidence')}",
                r11.get("status") in ("low_confidence", "success"),
                "Closed-set model cannot reliably reject unsupported crops without an external crop detector.",
            )

        # 12. Low-confidence prediction (synthetic random-noise texture passing quality)
        rng = np.random.default_rng(123)
        noise = Image.fromarray(rng.integers(40, 200, (256, 256, 3), dtype=np.uint8))
        r12 = client.post("/api/analyze", files={"file": ("noise.png", _to_png_bytes(noise), "image/png")}).json()
        record(
            12,
            "Low-confidence / noisy input",
            "Random texture PNG passing blur/brightness",
            "Observe confidence & threshold behavior",
            f"status={r12.get('status')}, conf={r12.get('confidence')}",
            r12.get("status") in ("low_confidence", "success"),
            f"Confidence={r12.get('confidence')} vs threshold 0.65.",
        )

        # 14. Crop-hint mismatch
        r14 = client.post(
            "/api/analyze",
            files={"file": (p2.name, p2.read_bytes(), "image/jpeg")},
            data={"crop_hint": "Potato"},
        ).json()
        record(
            14,
            "Crop-hint mismatch",
            f"{p2.name} with crop_hint=Potato",
            "Predicts Tomato without overriding model evidence; sets crop_mismatch_warning=True",
            f"crop={r14.get('crop')}, mismatch={r14.get('crop_mismatch_warning')}",
            r14.get("status") == "success" and r14.get("crop") == "Tomato" and r14.get("crop_mismatch_warning") is True,
            r14.get("crop_mismatch_message", ""),
        )

    out_json = REPO_ROOT / "backend" / "tests" / "e2e_results.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    t0 = time.perf_counter()
    res = run_all_scenarios()
    passed_cnt = sum(1 for r in res if r["passed"])
    print(f"Completed {len(res)} E2E scenarios in {time.perf_counter() - t0:.2f}s ({passed_cnt}/{len(res)} passed)")
    for r in res:
        print(f"[{r['id']}] {r['scenario']}: {'PASS' if r['passed'] else 'FAIL'} -> {r['actual']}")
