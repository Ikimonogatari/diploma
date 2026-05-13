"""
Plot training curves from history.json files.
Saves figures to diploma/Figures/.

Usage:
    python3 plot_curves.py \
        --bce-history runs/bce/history.json \
        --focal-history runs/focal/history.json \
        --out-dir ../Figures
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load(path: str) -> list[dict]:
    return json.loads(Path(path).read_text())


def plot_metric(bce_h, foc_h, key: str, ylabel: str, title: str, out_path: Path, lower_better=False):
    epochs_b = [r["epoch"] for r in bce_h]
    vals_b   = [r[key] for r in bce_h]
    epochs_f = [r["epoch"] for r in foc_h]
    vals_f   = [r[key] for r in foc_h]

    plt.figure(figsize=(7, 4))
    plt.plot(epochs_b, vals_b, label="BCE", marker="o", markersize=3, linewidth=1.5)
    plt.plot(epochs_f, vals_f, label="Focal ($\\gamma=2$)", marker="s", markersize=3, linewidth=1.5)
    plt.xlabel("Epoch")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bce-history",   required=True)
    ap.add_argument("--focal-history", required=True)
    ap.add_argument("--out-dir",       required=True)
    args = ap.parse_args()

    bce_h = load(args.bce_history)
    foc_h = load(args.focal_history)
    out   = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    plot_metric(bce_h, foc_h, "mAP",       "mAP",          "Validation mAP",           out / "curve_map.png")
    plot_metric(bce_h, foc_h, "macro_auc", "macro-AUC",    "Validation macro-AUC",     out / "curve_auc.png")
    plot_metric(bce_h, foc_h, "micro_f1",  "micro-F1",     "Validation micro-F1",      out / "curve_f1.png")
    plot_metric(bce_h, foc_h, "hamming",   "Hamming loss", "Hamming loss (lower=better)", out / "curve_hamming.png", lower_better=True)
    plot_metric(bce_h, foc_h, "train_loss","Train loss",   "Training loss",            out / "curve_loss.png", lower_better=True)

    print(f"[done] Training curves saved to {out}")


if __name__ == "__main__":
    main()
