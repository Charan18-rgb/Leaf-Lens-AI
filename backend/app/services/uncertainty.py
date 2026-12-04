"""Uncertainty evaluation and crop_hint mismatch checking."""

from dataclasses import dataclass
from typing import Optional

from app.core.config import CONFIDENCE_THRESHOLD, KVK_PORTAL_URL, SUPPORTED_CROPS


@dataclass
class UncertaintyDecision:
    """Structured uncertainty outcome from model confidence and crop_hint check."""

    is_confident: bool
    confidence: float
    crop_mismatch_warning: bool = False
    mismatch_message: Optional[str] = None
    low_confidence_message: Optional[str] = None
    kvk_url: str = KVK_PORTAL_URL


def normalize_crop_hint(crop_hint: Optional[str]) -> Optional[str]:
    """Validate optional crop_hint against supported crops."""
    if crop_hint is None:
        return None
    cleaned = crop_hint.strip()
    if not cleaned or cleaned.lower() in ("not specified", "none", "auto"):
        return None
    for crop in SUPPORTED_CROPS:
        if cleaned.lower() == crop.lower():
            return crop
    return None


def evaluate_prediction(
    predicted_crop: str,
    confidence: float,
    crop_hint: Optional[str] = None,
    threshold: float = CONFIDENCE_THRESHOLD,
) -> UncertaintyDecision:
    """Evaluate confidence against calibrated threshold and check crop_hint conflict.

    Note: crop_hint never overrides model evidence. If the predicted crop conflicts
    with crop_hint, the prediction is preserved and a verification warning is returned.
    """
    if confidence < threshold:
        return UncertaintyDecision(
            is_confident=False,
            confidence=round(confidence, 4),
            low_confidence_message=(
                "Unable to confidently identify this plant condition. "
                "Please upload a clearer image or consult an agricultural expert."
            ),
        )

    normalized_hint = normalize_crop_hint(crop_hint)
    mismatch = False
    mismatch_msg = None
    if normalized_hint and normalized_hint.lower() != predicted_crop.lower():
        mismatch = True
        mismatch_msg = (
            f"You selected '{normalized_hint}', but the model matched a pattern from "
            f"'{predicted_crop}'. Please verify that the uploaded leaf matches the selected crop."
        )

    return UncertaintyDecision(
        is_confident=True,
        confidence=round(confidence, 4),
        crop_mismatch_warning=mismatch,
        mismatch_message=mismatch_msg,
    )
