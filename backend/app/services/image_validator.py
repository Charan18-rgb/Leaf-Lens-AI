"""Image validation and quality gatekeeping service."""

from dataclasses import dataclass
from io import BytesIO
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import (
    MAX_BRIGHTNESS,
    MAX_FILE_SIZE_BYTES,
    MIN_BRIGHTNESS,
    MIN_CONTRAST_STD,
    MIN_IMAGE_DIM,
    MIN_LAPLACIAN_BLUR_VAR,
)

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class InvalidImageError(Exception):
    """Raised when uploaded bytes are not a valid supported JPG/PNG image."""


class FileTooLargeError(Exception):
    """Raised when uploaded bytes exceed MAX_FILE_SIZE_BYTES."""


@dataclass
class ValidationResult:
    """Result of pre-inference quality checks."""

    passed: bool
    reason: Optional[str] = None
    message: Optional[str] = None
    retake_tips: Optional[list[str]] = None
    image_rgb: Optional[Image.Image] = None
    metrics: Optional[dict[str, float]] = None


def verify_magic_bytes(data: bytes) -> None:
    """Validate that raw file bytes begin with a JPEG or PNG signature."""
    if not (data.startswith(JPEG_MAGIC) or data.startswith(PNG_MAGIC)):
        raise InvalidImageError(
            "Unsupported or corrupted image file. Upload JPG, JPEG, or PNG."
        )


def decode_and_strip_exif(data: bytes) -> Image.Image:
    """Safely decode image bytes into an RGB PIL Image with EXIF stripped."""
    if len(data) > MAX_FILE_SIZE_BYTES:
        raise FileTooLargeError("File exceeds 10 MB limit.")
    if len(data) == 0:
        raise InvalidImageError("Uploaded file is empty.")

    verify_magic_bytes(data)

    try:
        with Image.open(BytesIO(data)) as img:
            img.verify()
        with Image.open(BytesIO(data)) as img:
            oriented = ImageOps.exif_transpose(img)
            rgb = oriented.convert("RGB")
            # Reconstruct clean image without EXIF metadata
            return Image.fromarray(np.asarray(rgb))
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise InvalidImageError(
            "Unsupported or corrupted image file. Upload JPG, JPEG, or PNG."
        ) from exc


def validate_image_quality(data: bytes) -> ValidationResult:
    """Run format, size, resolution, blur, brightness, and contrast checks.

    Note: Passing these checks verifies basic photographic clarity only;
    it does not verify that the image contains a plant leaf.
    """
    clean_img = decode_and_strip_exif(data)
    width, height = clean_img.size

    if width < MIN_IMAGE_DIM or height < MIN_IMAGE_DIM:
        return ValidationResult(
            passed=False,
            reason="low_resolution",
            message=f"Image resolution ({width}x{height}) is too small. Minimum required is {MIN_IMAGE_DIM}x{MIN_IMAGE_DIM} pixels.",
            retake_tips=[
                "Move closer to the leaf so it fills most of the frame",
                "Upload an original uncropped camera photo",
            ],
        )

    gray = cv2.cvtColor(np.array(clean_img), cv2.COLOR_RGB2GRAY)
    blur_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    metrics = {
        "blur_variance": round(blur_var, 2),
        "brightness": round(brightness, 2),
        "contrast": round(contrast, 2),
    }

    if brightness < MIN_BRIGHTNESS:
        return ValidationResult(
            passed=False,
            reason="too_dark",
            message="Image is too dark for reliable screening.",
            retake_tips=[
                "Photograph the leaf in natural daylight",
                "Avoid heavy shadows over the leaf surface",
            ],
            metrics=metrics,
        )

    if brightness > MAX_BRIGHTNESS:
        return ValidationResult(
            passed=False,
            reason="overexposed",
            message="Image is overexposed (too bright) for reliable screening.",
            retake_tips=[
                "Avoid direct harsh glare or camera flash on the leaf",
                "Take the photo in diffused daylight",
            ],
            metrics=metrics,
        )

    if blur_var < MIN_LAPLACIAN_BLUR_VAR:
        return ValidationResult(
            passed=False,
            reason="blurry",
            message="Image appears too blurry for reliable screening.",
            retake_tips=[
                "Hold the camera steady and tap the leaf to focus",
                "Ensure bright daylight so the camera uses a faster shutter",
            ],
            metrics=metrics,
        )

    if contrast < MIN_CONTRAST_STD:
        return ValidationResult(
            passed=False,
            reason="low_contrast",
            message="Image has very low contrast (uniform or washed-out frame).",
            retake_tips=[
                "Ensure a single leaf is clearly visible against its background",
                "Avoid photographing blank walls or fogged lenses",
            ],
            metrics=metrics,
        )

    return ValidationResult(passed=True, image_rgb=clean_img, metrics=metrics)
