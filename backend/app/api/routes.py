"""FastAPI route handlers for LeafLens AI."""

from typing import Any, Optional

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse

from app.core.config import MAX_FILE_SIZE_BYTES
from app.services.gradcam import generate_gradcam_visuals
from app.services.image_validator import (
    FileTooLargeError,
    InvalidImageError,
    validate_image_quality,
)
from app.services.uncertainty import evaluate_prediction

router = APIRouter(prefix="/api")


@router.get("/health")
def health_check(request: Request) -> JSONResponse:
    """Report actual model loading status."""
    model_service = request.app.state.model_service
    if not model_service.is_loaded:
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "model_loaded": False,
                "detail": model_service.load_error or "Model weights not loaded.",
            },
        )
    return JSONResponse(
        status_code=200,
        content={
            "status": "ok",
            "model_loaded": True,
            "architecture": model_service.architecture,
            "num_classes": len(model_service.class_names),
            "device": str(model_service.device),
        },
    )


@router.post("/analyze")
async def analyze_leaf(
    request: Request,
    file: UploadFile = File(...),
    crop_hint: Optional[str] = Form(default=None),
    include_gradcam: bool = Form(default=False),
) -> JSONResponse:
    """Validate uploaded leaf photo, run ML screening, and return guidance."""
    model_service = request.app.state.model_service
    guidance_service = request.app.state.guidance_service
    history_db = request.app.state.history_db

    try:
        raw_bytes = await file.read(MAX_FILE_SIZE_BYTES + 1)
        if len(raw_bytes) > MAX_FILE_SIZE_BYTES:
            return JSONResponse(
                status_code=413,
                content={"detail": "File exceeds 10 MB limit."},
            )

        validation = validate_image_quality(raw_bytes)
    except FileTooLargeError as exc:
        return JSONResponse(status_code=413, content={"detail": str(exc)})
    except InvalidImageError as exc:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
    except Exception:
        return JSONResponse(
            status_code=500,
            content={"detail": "Unexpected error during image validation."},
        )

    if not validation.passed or validation.image_rgb is None:
        if history_db is not None:
            history_db.record_scan(status="rejected_quality")
        return JSONResponse(
            status_code=200,
            content={
                "status": "rejected_quality",
                "reason": validation.reason,
                "message": validation.message,
                "retake_tips": validation.retake_tips or [],
                "quality_metrics": validation.metrics,
            },
        )

    if not model_service.is_loaded:
        return JSONResponse(
            status_code=503,
            content={"detail": "Inference service unavailable: model not loaded."},
        )

    try:
        predicted_class, confidence, input_tensor, _logits = model_service.predict(
            validation.image_rgb
        )
        guidance = guidance_service.get_guidance(predicted_class)
        decision = evaluate_prediction(
            predicted_crop=guidance["crop"],
            confidence=confidence,
            crop_hint=crop_hint,
        )

        if not decision.is_confident:
            if history_db is not None:
                history_db.record_scan(
                    status="low_confidence", confidence=decision.confidence
                )
            return JSONResponse(
                status_code=200,
                content={
                    "status": "low_confidence",
                    "confidence": decision.confidence,
                    "message": decision.low_confidence_message,
                    "kvk_url": decision.kvk_url,
                    "quality_metrics": validation.metrics,
                },
            )

        gradcam_heatmap_b64: Optional[str] = None
        gradcam_overlay_b64: Optional[str] = None
        if include_gradcam and model_service.model is not None:
            class_idx = model_service.class_names.index(predicted_class)
            visuals = generate_gradcam_visuals(
                model=model_service.model,
                architecture=model_service.architecture,
                input_tensor=input_tensor,
                original_rgb=validation.image_rgb,
                class_idx=class_idx,
            )
            if visuals is not None:
                gradcam_heatmap_b64 = visuals["heatmap_base64"]
                gradcam_overlay_b64 = visuals["overlay_base64"]

        if history_db is not None:
            history_db.record_scan(
                status="success",
                crop=guidance["crop"],
                condition_name=guidance["condition_name"],
                condition_type=guidance["condition_type"],
                is_healthy=guidance["is_healthy"],
                confidence=decision.confidence,
            )

        payload: dict[str, Any] = {
            "status": "success",
            "predicted_class": predicted_class,
            "crop": guidance["crop"],
            "condition_name": guidance["condition_name"],
            "condition_type": guidance["condition_type"],
            "is_healthy": guidance["is_healthy"],
            "confidence": decision.confidence,
            "crop_mismatch_warning": decision.crop_mismatch_warning,
            "crop_mismatch_message": decision.mismatch_message,
            "disclaimer": guidance["screening_disclaimer"],
            "description": guidance.get("description", ""),
            "symptoms": guidance["symptoms"],
            "preventive_measures": guidance["preventive_measures"],
            "source_title": guidance["source_title"],
            "source_institution": guidance["source_institution"],
            "source_url": guidance["source_url"],
            "applicability_note": guidance["applicability_note"],
            "requires_kvk_referral": guidance["requires_kvk_referral"],
            "quality_metrics": validation.metrics,
            "gradcam_heatmap_base64": gradcam_heatmap_b64,
            "gradcam_base64": gradcam_overlay_b64,
        }
        return JSONResponse(status_code=200, content=payload)
    except Exception:
        return JSONResponse(
            status_code=500,
            content={"detail": "Unexpected error during image analysis."},
        )


@router.get("/history")
def get_history(request: Request) -> JSONResponse:
    """Return recent anonymized screening records (optional MVP feature)."""
    history_db = request.app.state.history_db
    if history_db is None:
        return JSONResponse(status_code=200, content={"items": []})
    return JSONResponse(status_code=200, content={"items": history_db.get_recent()})


@router.get("/analytics")
def get_analytics(request: Request) -> JSONResponse:
    """Return aggregated screening counts (optional MVP feature)."""
    history_db = request.app.state.history_db
    if history_db is None:
        return JSONResponse(status_code=200, content={"total_scans": 0})
    return JSONResponse(status_code=200, content=history_db.get_analytics())
