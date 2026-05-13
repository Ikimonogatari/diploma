"""
Fill Chapter4.tex with actual training results.
Run after both BCE and focal evaluations are complete.

Usage:
    python3 fill_chapter4.py \
        --bce-summary runs/bce/metrics/summary.json \
        --focal-summary runs/focal/metrics/summary.json \
        --bce-per-class runs/bce/metrics/per_class.csv \
        --chapter4 ../Chapters/Chapter4.tex
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bce-summary",    required=True)
    ap.add_argument("--focal-summary",  required=True)
    ap.add_argument("--bce-per-class",  required=True)
    ap.add_argument("--focal-per-class", required=True)
    ap.add_argument("--chapter4",       required=True)
    args = ap.parse_args()

    bce = json.loads(Path(args.bce_summary).read_text())
    foc = json.loads(Path(args.focal_summary).read_text())
    bce_pc = pd.read_csv(args.bce_per_class)
    foc_pc = pd.read_csv(args.focal_per_class)

    tex = Path(args.chapter4).read_text(encoding="utf-8")

    # ---------- Overall comparison table ----------
    bce_row  = f"BCE (baseline)       & {bce['mAP']:.4f} & {bce['macro_auc']:.4f} & {bce['micro_f1']:.4f} & {bce['hamming']:.4f} \\\\"
    foc_row  = f"Focal ($\\gamma{{=}}2$) & {foc['mAP']:.4f} & {foc['macro_auc']:.4f} & {foc['micro_f1']:.4f} & {foc['hamming']:.4f} \\\\"

    tex = tex.replace(
        "BCE (baseline)         & --- & --- & --- & --- \\\\",
        bce_row
    ).replace(
        "Focal ($\\gamma{=}2$)   & --- & --- & --- & --- \\\\",
        foc_row
    )

    # Pick best model (higher mAP)
    best_pc = bce_pc if bce["mAP"] >= foc["mAP"] else foc_pc
    best_name = "BCE" if bce["mAP"] >= foc["mAP"] else "Focal"

    # ---------- Per-class table ----------
    rows = []
    for _, row in best_pc.iterrows():
        lbl   = row["label"]
        n_pos = int(row["n_pos"]) if not pd.isna(row["n_pos"]) else 0
        auc   = f"{row['auc']:.3f}" if not pd.isna(row.get("auc", float("nan"))) else "—"
        f1    = f"{row['f1@t']:.3f}" if not pd.isna(row.get("f1@t", float("nan"))) else "—"
        thr   = f"{row['threshold']:.2f}" if not pd.isna(row.get("threshold", float("nan"))) else "—"
        rows.append(f"        {lbl:<6}  & {n_pos:>4} & {auc} & {f1} & {thr} \\\\")

    per_class_block = "\n".join(rows)

    # Replace the placeholder per-class rows
    old_block = (
        "        DR        & --- & --- & --- & --- \\\\\n"
        "        Glaucoma  & --- & --- & --- & --- \\\\\n"
        "        AMD       & --- & --- & --- & --- \\\\\n"
        "        % TODO: 17 үлдсэн ангиудыг бөглөх"
    )
    tex = tex.replace(old_block, per_class_block)

    # ---------- Comparison table ----------
    best_row = f"        \\textbf{{Энэ ажил}} & DenseNet-121 ({best_name}) & {max(bce['mAP'], foc['mAP']):.4f} & {max(bce['macro_auc'], foc['macro_auc']):.4f} \\\\"
    tex = tex.replace(
        "        \\textbf{Энэ ажил}                  & DenseNet-121     & --- & --- \\\\",
        best_row
    )

    # ---------- Uncomment figures ----------
    tex = tex.replace("% \\begin{figure}[H]", "\\begin{figure}[H]")
    tex = tex.replace("%   \\centering", "  \\centering")
    tex = tex.replace(
        "%   \\includegraphics[width=0.7\\textwidth]{Figures/confusion_bce.png}",
        "  \\includegraphics[width=0.7\\textwidth]{Figures/confusion_bce.png}"
    )
    tex = tex.replace(
        "%   \\caption{DenseNet-121 + BCE loss-ийн per-class confusion matrix.}",
        "  \\caption{DenseNet-121 + BCE loss-ийн per-class confusion matrix.}"
    )
    tex = tex.replace("%   \\label{fig:cm}", "  \\label{fig:cm}")
    tex = tex.replace("% \\end{figure}", "\\end{figure}")

    # Add ROC/PR figure
    roc_fig = """
\\begin{figure}[H]
  \\centering
  \\includegraphics[width=0.75\\textwidth]{Figures/roc_bce.png}
  \\caption{DenseNet-121 + BCE loss-ийн per-class ROC муруй.}
  \\label{fig:roc}
\\end{figure}

\\begin{figure}[H]
  \\centering
  \\includegraphics[width=0.75\\textwidth]{Figures/pr_bce.png}
  \\caption{DenseNet-121 + BCE loss-ийн per-class Precision-Recall муруй.}
  \\label{fig:pr}
\\end{figure}
"""
    tex = tex.replace(
        "% TODO: Анги бүрийн ROC ба PR curve-уудыг харуулсан график.",
        roc_fig
    )

    Path(args.chapter4).write_text(tex, encoding="utf-8")
    print(f"[done] Chapter4.tex updated with real results.")
    print(f"  BCE  mAP={bce['mAP']:.4f}  AUC={bce['macro_auc']:.4f}  F1={bce['micro_f1']:.4f}  ham={bce['hamming']:.4f}")
    print(f"  Focal mAP={foc['mAP']:.4f}  AUC={foc['macro_auc']:.4f}  F1={foc['micro_f1']:.4f}  ham={foc['hamming']:.4f}")
    print(f"  Best model: {best_name}")


if __name__ == "__main__":
    main()
