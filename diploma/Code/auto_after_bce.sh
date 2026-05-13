#!/bin/bash
# Auto-pipeline: waits for BCE, runs focal, evaluates both, fills Chapter 4
set -e

DATASET="$HOME/.cache/kagglehub/datasets/abhirampolisetti/multi-label-retinal-disease-mured-dataset/versions/1"
CODE_DIR="/home/dicky/Diploma/diploma/Code"
FIGURES_DIR="/home/dicky/Diploma/diploma/Figures"

cd "$CODE_DIR"

echo "[auto] Waiting for all training to finish..."
while ps aux | grep -q "[p]ython3 train.py"; do
    sleep 30
done

echo "[auto] BCE training finished."
ls -lh runs/bce/best.pt

echo "[auto] Starting focal loss training..."
mkdir -p runs/focal
python3 train.py \
    --data-root "$DATASET" \
    --images-dir "$DATASET/images/images" \
    --out runs/focal \
    --loss focal \
    --epochs 25 \
    --batch-size 8 \
    --patience 7 \
    --seed 42 \
    > runs/focal/train.log 2>&1

echo "[auto] Focal done. Running evaluation on both..."
mkdir -p runs/bce/metrics runs/focal/metrics

python3 evaluate.py \
    --data-root "$DATASET" \
    --images-dir "$DATASET/images/images" \
    --ckpt runs/bce/best.pt \
    --out runs/bce/metrics \
    2>&1 | tee runs/bce/metrics/eval.log

python3 evaluate.py \
    --data-root "$DATASET" \
    --images-dir "$DATASET/images/images" \
    --ckpt runs/focal/best.pt \
    --out runs/focal/metrics \
    2>&1 | tee runs/focal/metrics/eval.log

echo "[auto] Plotting training curves..."
python3 plot_curves.py \
    --bce-history   runs/bce/history.json \
    --focal-history runs/focal/history.json \
    --out-dir       "$FIGURES_DIR"

echo "[auto] Copying evaluation figures..."
mkdir -p "$FIGURES_DIR"
cp runs/bce/metrics/roc.png       "$FIGURES_DIR/roc_bce.png"
cp runs/bce/metrics/pr.png        "$FIGURES_DIR/pr_bce.png"
cp runs/bce/metrics/confusion.png "$FIGURES_DIR/confusion_bce.png"
cp runs/focal/metrics/roc.png     "$FIGURES_DIR/roc_focal.png"
cp runs/focal/metrics/pr.png      "$FIGURES_DIR/pr_focal.png"

echo "[auto] Filling Chapter 4..."
python3 fill_chapter4.py \
    --bce-summary    runs/bce/metrics/summary.json \
    --focal-summary  runs/focal/metrics/summary.json \
    --bce-per-class  runs/bce/metrics/per_class.csv \
    --focal-per-class runs/focal/metrics/per_class.csv \
    --chapter4       ../Chapters/Chapter4.tex

echo "[auto] ALL DONE. Check diploma/Chapters/Chapter4.tex and diploma/Figures/"
