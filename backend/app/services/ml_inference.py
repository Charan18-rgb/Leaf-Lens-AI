"""PyTorch model definitions, checkpoint loading, and inference service."""

from pathlib import Path
from typing import Any, Optional

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models

from app.core.config import CLASS_NAMES, DEFAULT_MODEL_PATH
from app.services.preprocessing import IMAGENET_MEAN, IMAGENET_STD, preprocess_image


class CustomLeafCNN(nn.Module):
    """Lightweight 5-layer CNN fallback (Path B when pretrained weights are disallowed)."""

    def __init__(self, num_classes: int) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(256, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(x))


def build_model(architecture: str, num_classes: int, pretrained: bool = False) -> nn.Module:
    """Construct supported classification model by architecture name."""
    arch = architecture.lower()
    if arch == "mobilenet_v2":
        weights = models.MobileNet_V2_Weights.IMAGENET1K_V1 if pretrained else None
        model = models.mobilenet_v2(weights=weights)
        model.classifier[1] = nn.Linear(model.last_channel, num_classes)
        return model
    if arch == "mobilenet_v3_small":
        weights = models.MobileNet_V3_Small_Weights.IMAGENET1K_V1 if pretrained else None
        model = models.mobilenet_v3_small(weights=weights)
        in_features = model.classifier[3].in_features
        model.classifier[3] = nn.Linear(in_features, num_classes)
        return model
    if arch == "custom_cnn":
        return CustomLeafCNN(num_classes=num_classes)
    raise ValueError(f"Unsupported architecture: {architecture}")


def get_gradcam_target_layer(model: nn.Module, architecture: str) -> Optional[nn.Module]:
    """Return the final convolutional layer for Grad-CAM visualization."""
    arch = architecture.lower()
    if arch in ("mobilenet_v2", "mobilenet_v3_small"):
        return model.features[-1]
    if arch == "custom_cnn":
        return model.features[-4]
    return None


class ModelService:
    """Manages loaded PyTorch checkpoint and inference."""

    def __init__(self, model_path: Path = DEFAULT_MODEL_PATH) -> None:
        self.model_path = model_path
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model: Optional[nn.Module] = None
        self.architecture: str = "mobilenet_v2"
        self.class_names: list[str] = list(CLASS_NAMES)
        self.class_to_idx: dict[str, int] = {c: i for i, c in enumerate(CLASS_NAMES)}
        self.image_size: int = 224
        self.mean: tuple[float, float, float] = IMAGENET_MEAN
        self.std: tuple[float, float, float] = IMAGENET_STD
        self.model_config: dict[str, Any] = {}
        self.load_error: Optional[str] = None

    @property
    def is_loaded(self) -> bool:
        return self.model is not None

    def load(self) -> bool:
        """Load trained checkpoint from disk without raising on missing file."""
        if not self.model_path.exists():
            self.model = None
            self.load_error = f"Model checkpoint not found at {self.model_path}"
            return False
        try:
            checkpoint: dict[str, Any] = torch.load(
                self.model_path, map_location=self.device, weights_only=True
            )
            self.architecture = checkpoint.get("architecture", "mobilenet_v2")
            self.class_names = list(checkpoint.get("class_names", CLASS_NAMES))
            self.class_to_idx = checkpoint.get(
                "class_to_idx", {c: i for i, c in enumerate(self.class_names)}
            )
            self.image_size = int(checkpoint.get("image_size", 224))
            norm = checkpoint.get("normalization", {})
            self.mean = tuple(norm.get("mean", IMAGENET_MEAN))
            self.std = tuple(norm.get("std", IMAGENET_STD))
            self.model_config = dict(checkpoint.get("config", {}))

            model = build_model(
                architecture=self.architecture,
                num_classes=len(self.class_names),
                pretrained=False,
            )
            model.load_state_dict(checkpoint["state_dict"])
            model.to(self.device)
            model.eval()
            self.model = model
            self.load_error = None
            return True
        except Exception as exc:
            self.model = None
            self.load_error = f"Failed to load model checkpoint: {exc}"
            return False

    def predict(self, image: Image.Image) -> tuple[str, float, torch.Tensor, torch.Tensor]:
        """Run inference and return (predicted_class, confidence, input_tensor, logits)."""
        if self.model is None:
            raise RuntimeError(self.load_error or "Model weights not loaded.")

        tensor = preprocess_image(
            image, image_size=self.image_size, mean=self.mean, std=self.std
        ).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0]
            conf, idx = torch.max(probs, dim=0)

        predicted_class = self.class_names[int(idx.item())]
        return predicted_class, float(conf.item()), tensor, logits
