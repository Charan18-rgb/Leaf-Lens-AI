"""Automated API & service tests for LeafLens AI backend."""

from io import BytesIO
from pathlib import Path

import numpy as np
import torch
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app.core.config import CLASS_NAMES, MAX_FILE_SIZE_BYTES
from app.main import create_app
from app.services.ml_inference import build_model


def _make_sharp_leaf_png(size: tuple[int, int] = (256, 256)) -> bytes:
    """Create a crisp synthetic textured image that passes quality checks."""
    rng = np.random.default_rng(42)
    arr = rng.integers(30, 210, size=(size[1], size[0], 3), dtype=np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, 210, 210], outline=(20, 180, 40), width=4)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_blurry_or_dark_png(dark: bool = False) -> bytes:
    """Create a flat/dark synthetic image to trigger quality gatekeeper."""
    val = 5 if dark else 130
    arr = np.full((256, 256, 3), val, dtype=np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _save_dummy_checkpoint(path: Path, bias_class_idx: int = 2, bias_value: float = 8.0) -> None:
    """Save a deterministic CustomLeafCNN checkpoint for API contract testing."""
    torch.manual_seed(0)
    model = build_model("custom_cnn", num_classes=len(CLASS_NAMES), pretrained=False)
    with torch.no_grad():
        if bias_value == 0.0:
            for p in model.classifier.parameters():
                p.zero_()
        else:
            model.classifier[2].bias[bias_class_idx] = bias_value + 20.0
    torch.save(
        {
            "architecture": "custom_cnn",
            "class_names": list(CLASS_NAMES),
            "image_size": 224,
            "state_dict": model.state_dict(),
        },
        path,
    )


def test_health_reports_degraded_when_model_missing(tmp_path: Path) -> None:
    app = create_app(
        model_path=tmp_path / "missing.pth",
        db_path=tmp_path / "test.db",
    )
    with TestClient(app) as client:
        resp = client.get("/api/health")
    assert resp.status_code == 503
    data = resp.json()
    assert data["model_loaded"] is False
    assert data["status"] == "degraded"


def test_analyze_rejects_invalid_magic_bytes(tmp_path: Path) -> None:
    ckpt = tmp_path / "model.pth"
    _save_dummy_checkpoint(ckpt)
    app = create_app(model_path=ckpt, db_path=tmp_path / "test.db")
    with TestClient(app) as client:
        resp = client.post(
            "/api/analyze",
            files={"file": ("fake.jpg", b"NOT_AN_IMAGE_DATA", "image/jpeg")},
        )
    assert resp.status_code == 400


def test_analyze_rejects_oversize_file(tmp_path: Path) -> None:
    ckpt = tmp_path / "model.pth"
    _save_dummy_checkpoint(ckpt)
    app = create_app(model_path=ckpt, db_path=tmp_path / "test.db")
    with TestClient(app) as client:
        oversized = b"\xff\xd8\xff" + b"0" * (MAX_FILE_SIZE_BYTES + 10)
        resp = client.post(
            "/api/analyze",
            files={"file": ("big.jpg", oversized, "image/jpeg")},
        )
    assert resp.status_code == 413


def test_analyze_rejects_blurry_and_dark_images(tmp_path: Path) -> None:
    ckpt = tmp_path / "model.pth"
    _save_dummy_checkpoint(ckpt)
    app = create_app(model_path=ckpt, db_path=tmp_path / "test.db")
    with TestClient(app) as client:
        resp_blur = client.post(
            "/api/analyze",
            files={"file": ("blur.png", _make_blurry_or_dark_png(dark=False), "image/png")},
        )
        resp_dark = client.post(
            "/api/analyze",
            files={"file": ("dark.png", _make_blurry_or_dark_png(dark=True), "image/png")},
        )
    assert resp_blur.status_code == 200
    assert resp_blur.json()["status"] == "rejected_quality"
    assert resp_dark.status_code == 200
    assert resp_dark.json()["status"] == "rejected_quality"
    assert resp_dark.json()["reason"] == "too_dark"


def test_analyze_returns_503_when_model_unloaded(tmp_path: Path) -> None:
    app = create_app(model_path=tmp_path / "missing.pth", db_path=tmp_path / "test.db")
    with TestClient(app) as client:
        resp = client.post(
            "/api/analyze",
            files={"file": ("leaf.png", _make_sharp_leaf_png(), "image/png")},
        )
    assert resp.status_code == 503


def test_analyze_low_confidence_rejection(tmp_path: Path) -> None:
    ckpt = tmp_path / "model.pth"
    # Equal zero logits -> ~1/15 = 0.067 confidence < 0.65
    _save_dummy_checkpoint(ckpt, bias_class_idx=0, bias_value=0.0)
    app = create_app(model_path=ckpt, db_path=tmp_path / "test.db")
    with TestClient(app) as client:
        resp = client.post(
            "/api/analyze",
            files={"file": ("leaf.png", _make_sharp_leaf_png(), "image/png")},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "low_confidence"
    assert "kvk.icar.gov.in" in body["kvk_url"]


def test_analyze_success_and_crop_mismatch_warning(tmp_path: Path) -> None:
    ckpt = tmp_path / "model.pth"
    # Class index 7 = Tomato___Late_blight
    _save_dummy_checkpoint(ckpt, bias_class_idx=7, bias_value=8.0)
    app = create_app(model_path=ckpt, db_path=tmp_path / "test.db")
    with TestClient(app) as client:
        resp = client.post(
            "/api/analyze",
            files={"file": ("leaf.png", _make_sharp_leaf_png(), "image/png")},
            data={"crop_hint": "Potato", "include_gradcam": "true"},
        )
        hist = client.get("/api/history")
        analytics = client.get("/api/analytics")

    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "success"
    assert body["crop"] == "Tomato"
    assert body["condition_name"] == "Late Blight"
    assert body["crop_mismatch_warning"] is True
    assert "Potato" in body["crop_mismatch_message"]
    assert len(body["description"]) > 10
    assert body["gradcam_heatmap_base64"] is not None
    assert body["gradcam_base64"] is not None
    assert hist.json()["items"][0]["crop"] == "Tomato"
    assert analytics.json()["total_scans"] == 1


def test_healthy_and_pest_wording(tmp_path: Path) -> None:
    # Index 10 = Spider_mites, Index 14 = Tomato___healthy
    ckpt_pest = tmp_path / "pest.pth"
    _save_dummy_checkpoint(ckpt_pest, bias_class_idx=10, bias_value=8.0)
    app_pest = create_app(model_path=ckpt_pest, db_path=tmp_path / "pest.db")
    with TestClient(app_pest) as client:
        r_pest = client.post(
            "/api/analyze",
            files={"file": ("leaf.png", _make_sharp_leaf_png(), "image/png")},
        ).json()
    assert r_pest["condition_type"] == "pest"

    ckpt_healthy = tmp_path / "healthy.pth"
    _save_dummy_checkpoint(ckpt_healthy, bias_class_idx=14, bias_value=8.0)
    app_healthy = create_app(model_path=ckpt_healthy, db_path=tmp_path / "healthy.db")
    with TestClient(app_healthy) as client:
        r_healthy = client.post(
            "/api/analyze",
            files={"file": ("leaf.png", _make_sharp_leaf_png(), "image/png")},
        ).json()
    assert r_healthy["is_healthy"] is True
    assert "No supported disease pattern detected." in r_healthy["disclaimer"]
