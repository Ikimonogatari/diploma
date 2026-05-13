"""
Generate Figures/architecture.png -- the system pipeline diagram for Chapter 3.

Run once locally (no GPU needed):
    cd D:\\diploma\\Code
    python architecture_diagram.py
The output `D:\\diploma\\Figures\\architecture.png` will be picked up by
Chapter 3's \\includegraphics.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt

OUT_PATH = Path(__file__).resolve().parent.parent / "Figures" / "architecture.png"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def draw_block(ax, x, y, w, h, title, subtitle=None, color="#dbeafe", edge="#1e3a8a"):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.08",
        linewidth=1.4, facecolor=color, edgecolor=edge,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h * 0.62, title,
            ha="center", va="center", fontsize=10, fontweight="bold")
    if subtitle:
        ax.text(x + w / 2, y + h * 0.30, subtitle,
                ha="center", va="center", fontsize=8, color="#374151")


def arrow(ax, x1, y1, x2, y2):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color="#374151", lw=1.5),
    )


def main():
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5)
    ax.axis("off")

    # Row 1: training pipeline
    blocks = [
        (0.2,  3.0, "MuReD CSV",       "train_data.csv\n+ images/",  "#fde68a", "#b45309"),
        (2.0,  3.0, "Preprocessing",   "resize 224x224\nnormalise",  "#dbeafe", "#1e3a8a"),
        (3.8,  3.0, "Augmentation",    "flip / rotate /\nbrightness", "#dbeafe", "#1e3a8a"),
        (5.6,  3.0, "DenseNet-121",    "ImageNet weights\n~8M params", "#bbf7d0", "#166534"),
        (7.4,  3.0, "Multi-label\nhead", "Linear -> 20 classes",     "#bbf7d0", "#166534"),
        (9.2,  3.0, "Loss",            "BCE / Focal",                 "#fecaca", "#991b1b"),
    ]
    w, h = 1.55, 1.1
    for x, y, t, s, c, e in blocks:
        draw_block(ax, x, y, w, h, t, s, c, e)

    # arrows between row1 blocks
    for i in range(len(blocks) - 1):
        x1 = blocks[i][0] + w
        x2 = blocks[i + 1][0]
        y = 3.55
        arrow(ax, x1, y, x2, y)

    # Row 2: evaluation pipeline
    eval_blocks = [
        (2.0, 0.8, "Validation set", "val_data.csv",                "#fde68a", "#b45309"),
        (3.8, 0.8, "Inference",      "trained ckpt",                "#dbeafe", "#1e3a8a"),
        (5.6, 0.8, "Threshold tuning","per-class\nF1 grid search",   "#dbeafe", "#1e3a8a"),
        (7.4, 0.8, "Metrics",        "mAP / AUC / F1 /\nHamming",   "#bbf7d0", "#166534"),
        (9.2, 0.8, "Outputs",        "ROC / PR / CM /\nGrad-CAM",   "#fecaca", "#991b1b"),
    ]
    for x, y, t, s, c, e in eval_blocks:
        draw_block(ax, x, y, w, h, t, s, c, e)
    for i in range(len(eval_blocks) - 1):
        x1 = eval_blocks[i][0] + w
        x2 = eval_blocks[i + 1][0]
        y = 1.35
        arrow(ax, x1, y, x2, y)

    # vertical arrow from loss/training to inference (model passes through)
    arrow(ax, 7.4 + w / 2, 3.0, 4.575, 1.9)
    ax.text(6.3, 2.45, "trained weights", fontsize=8, style="italic", color="#374151")

    # title labels
    ax.text(0.2, 4.4, "Training pipeline",  fontsize=12, fontweight="bold", color="#111827")
    ax.text(0.2, 2.2, "Evaluation pipeline", fontsize=12, fontweight="bold", color="#111827")

    plt.tight_layout()
    plt.savefig(OUT_PATH, dpi=200, bbox_inches="tight", facecolor="white")
    print(f"[saved] {OUT_PATH}")


if __name__ == "__main__":
    main()
