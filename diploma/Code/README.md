# MuReD multi-label retinal disease classifier — DenseNet-121

Diploma project code for SHUTIS / SICT, Cyber Security department.
Author: Э.Түвшинжаргал (B190970135).

## Files

- `dataset.py`  — PyTorch `Dataset` for MuReD + albumentations transforms.
- `train.py`    — DenseNet-121 fine-tuning on MuReD with BCE or focal loss.
- `evaluate.py` — generates per-class CSV, ROC/PR/confusion plots.
- `gradcam.py`  — Grad-CAM overlays for 6 example validation images.
- `requirements.txt` — Python dependencies.

## Quick start (Kaggle — recommended)

GTX 1650 4 GB is workable but slow. Kaggle gives free T4 access (~5x faster).

1. Go to <https://kaggle.com/code> -> **+ New Notebook**.
2. **Settings -> Accelerator: GPU T4 x2** (just one is fine; one T4 is plenty).
3. **+ Add Data**, search "MURED" or paste the dataset slug
   `abhirampolisetti/multi-label-retinal-disease-mured-dataset`. The data
   appears mounted at `/kaggle/input/<dataset-name>/`. Open the file
   browser to confirm the layout (you should see `train_data.csv`,
   `val_data.csv`, `images/`).
4. In the first cell, upload these `.py` files (drag-and-drop into the
   notebook's working directory or use **File -> Upload**).
5. Run cell-by-cell:

```python
# cell 1 -- install deps not preinstalled
!pip -q install albumentations==1.4.0

# cell 2 -- check GPU + dataset path
import torch, os
print(torch.cuda.get_device_name(0))
DATA_ROOT = "/kaggle/input/multi-label-retinal-disease-mured-dataset"
# adjust the suffix above to whatever Kaggle mounted
print(os.listdir(DATA_ROOT))

# cell 3 -- inspect labels in the CSV (only run once)
import pandas as pd
df = pd.read_csv(f"{DATA_ROOT}/train_data.csv")
print(df.columns.tolist())
print(df.shape)
print(df.iloc[:, 1:].sum().sort_values(ascending=False))  # per-label count

# cell 4 -- BCE training
!python train.py --data-root {DATA_ROOT} --out runs/bce --loss bce --epochs 20

# cell 5 -- focal loss training
!python train.py --data-root {DATA_ROOT} --out runs/focal --loss focal --epochs 20

# cell 6 -- evaluation + plots
!python evaluate.py --data-root {DATA_ROOT} --ckpt runs/bce/best.pt   --out runs/bce/eval
!python evaluate.py --data-root {DATA_ROOT} --ckpt runs/focal/best.pt --out runs/focal/eval

# cell 7 -- Grad-CAM
!python gradcam.py --data-root {DATA_ROOT} --ckpt runs/bce/best.pt --out runs/bce/eval/gradcam --num 6
```

After everything finishes, **right-click the `runs/` folder in Kaggle's
file pane -> Download** to get all artefacts onto your laptop.

Estimated total wall-clock on Kaggle T4: **~1.5-2 hours** for both runs +
evaluation + Grad-CAM.

## Local run on the GTX 1650 laptop

```powershell
# in PowerShell, inside the Code/ folder
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Download MuReD from Mendeley to e.g. D:\datasets\mured
# Should contain train_data.csv, val_data.csv, images\

python train.py --data-root D:\datasets\mured --out runs/bce   --loss bce
python train.py --data-root D:\datasets\mured --out runs/focal --loss focal
python evaluate.py --data-root D:\datasets\mured --ckpt runs/bce/best.pt   --out runs/bce/eval
python evaluate.py --data-root D:\datasets\mured --ckpt runs/focal/best.pt --out runs/focal/eval
python gradcam.py  --data-root D:\datasets\mured --ckpt runs/bce/best.pt   --out runs/bce/eval/gradcam --num 6
```

Expected wall-clock on GTX 1650 4 GB: **~3 hours per training run**, so
plan to start before bed.

## What to plug back into the thesis

After the runs finish, copy these into the thesis:

| Source file                     | Goes into                        |
|---------------------------------|----------------------------------|
| `runs/*/eval/summary.json`      | Table 4.1 (BCE vs Focal)         |
| `runs/*/eval/per_class.csv`     | Table 4.2 (per-class metrics)    |
| `runs/*/eval/confusion.png`     | `Figures/confusion_<loss>.png`   |
| `runs/*/eval/roc.png`           | `Figures/roc_<loss>.png`         |
| `runs/*/eval/pr.png`            | `Figures/pr_<loss>.png`          |
| `runs/bce/eval/gradcam/*.png`   | `Figures/gradcam_*.png` (Appendix B) |
| label distribution from cell 3  | Table 3.1 (label distribution)   |

Then update the two numeric TODOs in `Conclusion.tex` and the abstract.

## Sanity checks before training

- `python -c "import torch; print(torch.cuda.is_available())"` should print `True`.
- The first epoch's loss should drop within ~50 batches; if it stays flat,
  you probably have a label-column mismatch — check `dataset.py`.
- If you OOM on GTX 1650, lower `--batch-size` to 4.

## Reproducibility

Random seed is fixed to 42. cuDNN deterministic mode is on. You should
get the same numbers ±0.5% across reruns.
