"""Grad-CAM for the last DenseNet dense block."""
from __future__ import annotations

import base64
import io

import numpy as np
import torch
from PIL import Image


class GradCAM:
    def __init__(self, model: torch.nn.Module) -> None:
        self.model = model
        self._features: torch.Tensor | None = None
        self._grads: torch.Tensor | None = None
        target = model.features.denseblock4
        target.register_forward_hook(self._save_features)
        target.register_full_backward_hook(self._save_grads)

    def _save_features(self, _module, _input, output):
        self._features = output.detach()

    def _save_grads(self, _module, _grad_input, grad_output):
        self._grads = grad_output[0].detach()

    def generate(self, tensor: torch.Tensor, class_idx: int) -> str:
        """Return base64-encoded PNG heatmap overlaid on the input tensor."""
        self.model.zero_grad()
        output = self.model(tensor)
        score = output[0, class_idx]
        score.backward()

        weights = self._grads.mean(dim=(2, 3), keepdim=True)
        cam = torch.relu((weights * self._features).sum(dim=1, keepdim=True))
        cam = cam.squeeze().cpu().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
        cam_uint8 = (cam * 255).astype("uint8")

        cam_pil = Image.fromarray(cam_uint8).resize((224, 224), Image.BILINEAR)
        cam_arr = np.array(cam_pil)

        # Jet-like colormap
        r = np.clip(1.5 - abs(cam_arr / 127.5 - 1.0), 0, 1)
        g = np.clip(1.5 - abs(cam_arr / 127.5), 0, 1)
        b = np.clip(1.5 - abs(cam_arr / 127.5 + 1.0), 0, 1)
        heat = np.stack([r, g, b], axis=-1)
        heat_pil = Image.fromarray((heat * 255).astype("uint8"))

        orig_arr = tensor.squeeze(0).permute(1, 2, 0).cpu().numpy()
        orig_arr = (orig_arr * np.array([0.229, 0.224, 0.225]) +
                    np.array([0.485, 0.456, 0.406]))
        orig_arr = np.clip(orig_arr * 255, 0, 255).astype("uint8")
        orig_pil = Image.fromarray(orig_arr)

        blend = Image.blend(orig_pil, heat_pil, alpha=0.5)
        buf = io.BytesIO()
        blend.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode()
