"""
Grad-CAM visualisations for DenseNet-121 on a handful of MuReD samples.

Output: <out>/gradcam_<label>_<idx>.png  -- side-by-side original / heatmap.

Usage:
    python gradcam.py --data-root /kaggle/input/mured-dataset \
                      --ckpt runs/bce/best.pt \
                      --out  runs/bce/eval/gradcam \
                      --num  6
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F

from dataset import MuReDDataset, build_transforms
from train import build_model, set_seed


class GradCAM:
    """Minimal Grad-CAM implementation for DenseNet-121."""

    def __init__(self, model: torch.nn.Module):
        self.model = model.eval()
        self.target_layer = model.features
        self.activations = None
        self.gradients = None
        self.target_layer.register_forward_hook(self._fwd)
        self.target_layer.register_full_backward_hook(self._bwd)

    def _fwd(self, _module, _inp, out):
        self.activations = out.detach()

    def _bwd(self, _module, _grad_in, grad_out):
        self.gradients = grad_out[0].detach()

    def __call__(self, x: torch.Tensor, class_idx: int) -> np.ndarray:
        x = x.requires_grad_(True)
        logits = self.model(x)
        score = logits[0, class_idx]
        self.model.zero_grad()
        score.backward(retain_graph=True)

        w = self.gradients.mean(dim=(2, 3), keepdim=True)
        cam = (w * self.activations).sum(dim=1, keepdim=True)
        cam = F.relu(cam)
        cam = F.interpolate(cam, size=x.shape[-2:], mode="bilinear",
                            align_corners=False)
        cam = cam[0, 0].cpu().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
        return cam


def denormalize(t: torch.Tensor) -> np.ndarray:
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    img = t.cpu().numpy().transpose(1, 2, 0)
    img = (img * std) + mean
    return np.clip(img, 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--num", type=int, default=6)
    ap.add_argument("--image-size", type=int, default=224)
    args = ap.parse_args()

    set_seed(42)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = build_model().to(device)
    state = torch.load(args.ckpt, map_location=device)
    model.load_state_dict(state["state_dict"])
    cam_engine = GradCAM(model)

    root = Path(args.data_root)
    val_ds = MuReDDataset(
        csv_path=root / "val_data.csv",
        images_dir=root / "images",
        transform=build_transforms(args.image_size, train=False),
    )
    labels = val_ds.label_columns

    picked = 0
    for idx in range(len(val_ds)):
        if picked >= args.num:
            break
        img, y = val_ds[idx]
        positives = np.where(y.numpy() > 0.5)[0]
        if len(positives) == 0:
            continue
        target_class = int(positives[0])
        x = img.unsqueeze(0).to(device)
        cam = cam_engine(x, class_idx=target_class)

        rgb = denormalize(img)
        fig, axes = plt.subplots(1, 2, figsize=(7, 3.5))
        axes[0].imshow(rgb); axes[0].axis("off")
        axes[0].set_title("Original", fontsize=10)
        axes[1].imshow(rgb)
        axes[1].imshow(cam, cmap="jet", alpha=0.45)
        axes[1].axis("off")
        axes[1].set_title(f"Grad-CAM: {labels[target_class]}", fontsize=10)
        plt.tight_layout()
        save_path = out / f"gradcam_{labels[target_class]}_{idx}.png"
        plt.savefig(save_path, dpi=180); plt.close()
        print(f"[saved] {save_path}")
        picked += 1


if __name__ == "__main__":
    main()
