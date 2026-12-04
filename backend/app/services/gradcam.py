"""Optional Grad-CAM visual activation heatmap and overlay generator."""

import base64
from io import BytesIO
from typing import Optional

import cv2
import numpy as np
import torch
import torch.nn as nn
from PIL import Image

from app.services.ml_inference import get_gradcam_target_layer


def _encode_png(rgb_array: np.ndarray) -> str:
    buf = BytesIO()
    Image.fromarray(rgb_array).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def generate_gradcam_visuals(
    model: nn.Module,
    architecture: str,
    input_tensor: torch.Tensor,
    original_rgb: Image.Image,
    class_idx: int,
) -> Optional[dict[str, str]]:
    """Generate base64 PNGs for standalone Grad-CAM heatmap and combined overlay.

    Note: Grad-CAM highlights model activation regions only; it does not prove
    biological disease symptom recognition. Returns None cleanly on any failure.
    """
    target_layer = get_gradcam_target_layer(model, architecture)
    if target_layer is None:
        return None

    activations: list[torch.Tensor] = []
    gradients: list[torch.Tensor] = []

    def forward_hook(_module: nn.Module, _inp: tuple, output: torch.Tensor) -> None:
        activations.append(output.detach())

    def backward_hook(_module: nn.Module, _grad_in: tuple, grad_out: tuple) -> None:
        gradients.append(grad_out[0].detach())

    fwd_handle = target_layer.register_forward_hook(forward_hook)
    bwd_handle = target_layer.register_full_backward_hook(backward_hook)

    try:
        model.zero_grad()
        tensor = input_tensor.clone().detach().requires_grad_(True)
        logits = model(tensor)
        score = logits[0, class_idx]
        score.backward()

        if not activations or not gradients:
            return None

        act = activations[0][0]
        grad = gradients[0][0]
        weights = torch.mean(grad, dim=(1, 2))
        cam = torch.zeros(act.shape[1:], dtype=torch.float32, device=act.device)
        for i, w in enumerate(weights):
            cam += w * act[i]

        cam = torch.relu(cam)
        max_val = float(cam.max().item())
        if max_val <= 1e-8:
            return None
        cam_np = (cam / max_val).cpu().numpy()

        orig_np = np.array(original_rgb)
        h, w = orig_np.shape[:2]
        heatmap = cv2.resize(cam_np, (w, h))
        heatmap_uint8 = np.uint8(255 * heatmap)
        heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        heatmap_rgb = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
        overlay = cv2.addWeighted(orig_np, 0.6, heatmap_rgb, 0.4, 0)

        return {
            "heatmap_base64": _encode_png(heatmap_rgb),
            "overlay_base64": _encode_png(overlay),
        }
    except Exception:
        return None
    finally:
        fwd_handle.remove()
        bwd_handle.remove()
