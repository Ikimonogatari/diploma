"""
Generate the artefacts you'll paste into Chapter 4:
    - per_class.csv  : per-class AUC, AP, F1 with best per-class threshold
    - summary.json   : top-line metrics
    - confusion.png  : per-class confusion-matrix grid
    - roc.png        : per-class ROC curves
    - pr.png         : per-class precision-recall curves

Usage:
    python evaluate.py --data-root /kaggle/input/mured-dataset \
                       --ckpt runs/bce/best.pt \
                       --out  runs/bce/eval
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import (
    average_precision_score,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from torch.utils.data import DataLoader

from dataset import MuReDDataset, build_transforms
from train import build_model, evaluate, set_seed


def best_threshold_per_class(probs: np.ndarray, targets: np.ndarray):
    """For each class, sweep thresholds in [0.05, 0.95] and pick the one
    that maximises F1. Returns (thresholds[k], f1[k])."""
    k = targets.shape[1]
    ts = np.zeros(k)
    f1s = np.zeros(k)
    for j in range(k):
        if targets[:, j].sum() == 0:
            ts[j], f1s[j] = 0.5, 0.0
            continue
        best_t, best_f1 = 0.5, 0.0
        for t in np.arange(0.05, 0.96, 0.05):
            pred = (probs[:, j] >= t).astype(int)
            tp = ((pred == 1) & (targets[:, j] == 1)).sum()
            fp = ((pred == 1) & (targets[:, j] == 0)).sum()
            fn = ((pred == 0) & (targets[:, j] == 1)).sum()
            denom = (2 * tp + fp + fn)
            f1 = (2 * tp / denom) if denom > 0 else 0.0
            if f1 > best_f1:
                best_t, best_f1 = float(t), float(f1)
        ts[j], f1s[j] = best_t, best_f1
    return ts, f1s


def plot_roc(probs, targets, labels, out_path):
    plt.figure(figsize=(8, 7))
    for j, name in enumerate(labels):
        if targets[:, j].sum() == 0:
            continue
        fpr, tpr, _ = roc_curve(targets[:, j], probs[:, j])
        auc = roc_auc_score(targets[:, j], probs[:, j])
        plt.plot(fpr, tpr, lw=1, alpha=0.8,
                 label=f"{name} (AUC={auc:.2f})")
    plt.plot([0, 1], [0, 1], ls="--", c="gray", lw=0.7)
    plt.xlabel("False Positive Rate"); plt.ylabel("True Positive Rate")
    plt.title("Per-class ROC curves")
    plt.legend(fontsize=7, loc="lower right", ncol=2)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200); plt.close()


def plot_pr(probs, targets, labels, out_path):
    plt.figure(figsize=(8, 7))
    for j, name in enumerate(labels):
        if targets[:, j].sum() == 0:
            continue
        precision, recall, _ = precision_recall_curve(targets[:, j], probs[:, j])
        ap = average_precision_score(targets[:, j], probs[:, j])
        plt.plot(recall, precision, lw=1, alpha=0.8,
                 label=f"{name} (AP={ap:.2f})")
    plt.xlabel("Recall"); plt.ylabel("Precision")
    plt.title("Per-class precision-recall curves")
    plt.legend(fontsize=7, loc="lower left", ncol=2)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200); plt.close()


def plot_confusion_grid(probs, targets, labels, thresholds, out_path):
    """4x5 grid of 2x2 confusion matrices, one per class."""
    n = len(labels)
    cols = 5; rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 2.2, rows * 2.2))
    axes = axes.flatten()
    for j, name in enumerate(labels):
        t = thresholds[j]
        pred = (probs[:, j] >= t).astype(int)
        tp = ((pred == 1) & (targets[:, j] == 1)).sum()
        fp = ((pred == 1) & (targets[:, j] == 0)).sum()
        fn = ((pred == 0) & (targets[:, j] == 1)).sum()
        tn = ((pred == 0) & (targets[:, j] == 0)).sum()
        cm = np.array([[tn, fp], [fn, tp]])
        ax = axes[j]
        ax.imshow(cm, cmap="Blues")
        ax.set_title(f"{name}  t={t:.2f}", fontsize=8)
        for i_ in range(2):
            for jj in range(2):
                ax.text(jj, i_, str(cm[i_, jj]),
                        ha="center", va="center",
                        color="white" if cm[i_, jj] > cm.max() / 2 else "black",
                        fontsize=8)
        ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
        ax.set_xticklabels(["pred-", "pred+"], fontsize=7)
        ax.set_yticklabels(["true-", "true+"], fontsize=7)
    for j in range(n, len(axes)):
        axes[j].axis("off")
    plt.tight_layout()
    plt.savefig(out_path, dpi=180); plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--images-dir", default=None)
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--image-size", type=int, default=224)
    args = ap.parse_args()

    set_seed(42)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model().to(device)
    state = torch.load(args.ckpt, map_location=device, weights_only=True)
    model.load_state_dict(state["state_dict"])

    root = Path(args.data_root)
    images_dir = Path(args.images_dir) if args.images_dir else root / "images"
    val_ds = MuReDDataset(
        csv_path=root / "val_data.csv",
        images_dir=images_dir,
        transform=build_transforms(args.image_size, train=False),
    )
    val_loader = DataLoader(val_ds, batch_size=args.batch_size,
                            shuffle=False, num_workers=2, pin_memory=True)

    metrics, probs, targets = evaluate(model, val_loader, device)
    labels = val_ds.label_columns
    thresholds, f1_at_t = best_threshold_per_class(probs, targets)

    rows = []
    for j, name in enumerate(labels):
        positives = int(targets[:, j].sum())
        if positives == 0:
            rows.append({"label": name, "n_pos": 0, "auc": None, "ap": None,
                         "f1@t": 0.0, "threshold": float(thresholds[j])})
            continue
        rows.append({
            "label": name,
            "n_pos": positives,
            "auc": float(roc_auc_score(targets[:, j], probs[:, j])),
            "ap": float(average_precision_score(targets[:, j], probs[:, j])),
            "f1@t": float(f1_at_t[j]),
            "threshold": float(thresholds[j]),
        })
    pd.DataFrame(rows).to_csv(out / "per_class.csv", index=False)

    with open(out / "summary.json", "w") as f:
        json.dump(metrics, f, indent=2)

    plot_roc(probs, targets, labels, out / "roc.png")
    plot_pr(probs, targets, labels, out / "pr.png")
    plot_confusion_grid(probs, targets, labels, thresholds, out / "confusion.png")

    print(f"[done] mAP={metrics['mAP']:.4f}  AUC={metrics['macro_auc']:.4f}  "
          f"micro-F1={metrics['micro_f1']:.4f}  ham={metrics['hamming']:.4f}")
    print(f"[done] artefacts in {out}")


if __name__ == "__main__":
    main()
