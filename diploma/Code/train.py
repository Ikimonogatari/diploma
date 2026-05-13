"""
Training entry-point for DenseNet-121 on MuReD.

Run examples:
    # default BCE run
    python train.py --data-root /kaggle/input/mured-dataset --out runs/bce

    # focal loss run
    python train.py --data-root /kaggle/input/mured-dataset --out runs/focal --loss focal
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    hamming_loss,
    roc_auc_score,
)
from torch.utils.data import DataLoader
from torchvision import models

from dataset import DEFAULT_LABEL_COLUMNS, MuReDDataset, build_transforms

NUM_LABELS = len(DEFAULT_LABEL_COLUMNS)


# --------------------------------------------------------------------------- #
# reproducibility
# --------------------------------------------------------------------------- #
def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


# --------------------------------------------------------------------------- #
# model
# --------------------------------------------------------------------------- #
def build_model(num_labels: int = NUM_LABELS) -> nn.Module:
    model = models.densenet121(weights=models.DenseNet121_Weights.IMAGENET1K_V1)
    model.classifier = nn.Linear(model.classifier.in_features, num_labels)
    return model


# --------------------------------------------------------------------------- #
# losses
# --------------------------------------------------------------------------- #
class FocalLossBCE(nn.Module):
    """Multi-label focal loss on raw logits."""

    def __init__(self, gamma: float = 2.0, alpha: float = 0.25):
        super().__init__()
        self.gamma = gamma
        self.alpha = alpha

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        bce = F.binary_cross_entropy_with_logits(logits, targets, reduction="none")
        p = torch.sigmoid(logits)
        p_t = targets * p + (1 - targets) * (1 - p)
        alpha_t = targets * self.alpha + (1 - targets) * (1 - self.alpha)
        loss = alpha_t * (1 - p_t).pow(self.gamma) * bce
        return loss.mean()


def get_loss(name: str) -> nn.Module:
    name = name.lower()
    if name == "bce":
        return nn.BCEWithLogitsLoss()
    if name == "focal":
        return FocalLossBCE(gamma=2.0, alpha=0.25)
    raise ValueError(f"Unknown loss: {name}")


# --------------------------------------------------------------------------- #
# evaluation
# --------------------------------------------------------------------------- #
@torch.no_grad()
def evaluate(model, loader, device) -> tuple[dict, np.ndarray, np.ndarray]:
    model.eval()
    all_logits, all_targets = [], []
    for x, y in loader:
        x = x.to(device, non_blocking=True)
        with torch.cuda.amp.autocast(enabled=device.type == "cuda"):
            logits = model(x)
        all_logits.append(logits.float().cpu().numpy())
        all_targets.append(y.numpy())
    logits = np.concatenate(all_logits)
    targets = np.concatenate(all_targets)
    probs = 1.0 / (1.0 + np.exp(-logits))
    preds = (probs >= 0.5).astype(np.int32)

    metrics: dict = {}
    aucs, aps = [], []
    for j in range(targets.shape[1]):
        if targets[:, j].sum() == 0:
            continue
        aucs.append(roc_auc_score(targets[:, j], probs[:, j]))
        aps.append(average_precision_score(targets[:, j], probs[:, j]))
    metrics["macro_auc"] = float(np.mean(aucs)) if aucs else 0.0
    metrics["mAP"] = float(np.mean(aps)) if aps else 0.0
    metrics["micro_f1"] = float(f1_score(targets, preds, average="micro", zero_division=0))
    metrics["macro_f1"] = float(f1_score(targets, preds, average="macro", zero_division=0))
    metrics["hamming"] = float(hamming_loss(targets, preds))
    return metrics, probs, targets


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True,
                    help="Folder containing train_data.csv, val_data.csv")
    ap.add_argument("--images-dir", default=None,
                    help="Folder containing images. Defaults to <data-root>/images")
    ap.add_argument("--out", required=True, help="Output folder for checkpoints + metrics")
    ap.add_argument("--loss", choices=["bce", "focal"], default="bce")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--weight-decay", type=float, default=1e-4)
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--image-size", type=int, default=224)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    set_seed(args.seed)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[info] device = {device}")
    if device.type == "cuda":
        print(f"[info] GPU = {torch.cuda.get_device_name(0)}, "
              f"VRAM = {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

    root = Path(args.data_root)
    images_dir = Path(args.images_dir) if args.images_dir else root / "images"
    train_ds = MuReDDataset(
        csv_path=root / "train_data.csv",
        images_dir=images_dir,
        transform=build_transforms(args.image_size, train=True),
    )
    val_ds = MuReDDataset(
        csv_path=root / "val_data.csv",
        images_dir=images_dir,
        transform=build_transforms(args.image_size, train=False),
    )
    print(f"[info] train={len(train_ds)}  val={len(val_ds)}  labels={NUM_LABELS}")

    train_loader = DataLoader(
        train_ds, batch_size=args.batch_size, shuffle=True,
        num_workers=args.workers, pin_memory=True, drop_last=True,
    )
    val_loader = DataLoader(
        val_ds, batch_size=args.batch_size, shuffle=False,
        num_workers=args.workers, pin_memory=True,
    )

    model = build_model(NUM_LABELS).to(device)
    criterion = get_loss(args.loss)
    optimizer = torch.optim.AdamW(model.parameters(),
                                  lr=args.lr, weight_decay=args.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    scaler = torch.amp.GradScaler("cuda", enabled=device.type == "cuda")

    history: list[dict] = []
    best_score = -1.0
    bad_epochs = 0

    for epoch in range(1, args.epochs + 1):
        model.train()
        running = 0.0
        for step, (x, y) in enumerate(train_loader):
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True).float()
            with torch.amp.autocast("cuda", enabled=device.type == "cuda"):
                logits = model(x)
                loss = criterion(logits, y)
            optimizer.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(optimizer); scaler.update()
            running += loss.item() * x.size(0)
        train_loss = running / len(train_ds)

        metrics, _, _ = evaluate(model, val_loader, device)
        scheduler.step()

        row = {"epoch": epoch, "train_loss": train_loss,
               "lr": optimizer.param_groups[0]["lr"], **metrics}
        history.append(row)
        print(f"[epoch {epoch:02d}] loss={train_loss:.4f}  "
              f"mAP={metrics['mAP']:.4f}  AUC={metrics['macro_auc']:.4f}  "
              f"microF1={metrics['micro_f1']:.4f}  ham={metrics['hamming']:.4f}")

        if metrics["mAP"] > best_score:
            best_score = metrics["mAP"]
            bad_epochs = 0
            torch.save({"epoch": epoch, "state_dict": model.state_dict(),
                        "metrics": metrics, "args": vars(args)},
                       out / "best.pt")
        else:
            bad_epochs += 1
            if bad_epochs >= args.patience:
                print(f"[info] early stop at epoch {epoch}")
                break

    with open(out / "history.json", "w") as f:
        json.dump(history, f, indent=2)
    print(f"[done] best mAP = {best_score:.4f}; artefacts in {out}")


if __name__ == "__main__":
    main()
