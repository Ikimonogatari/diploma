"""
MuReD multi-label retinal disease dataset loader.

Expected layout (matching the Mendeley release):
    <root>/
        train_data.csv
        val_data.csv
        images/
            <id>.png  or  <id>.tiff
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import torch
from PIL import Image
from torch.utils.data import Dataset


# The 20 MuReD label columns (verify against your CSV header on first run).
# If your CSV uses different column names, update this list accordingly.
DEFAULT_LABEL_COLUMNS = [
    "DR", "NORMAL", "MH", "ODC", "TSLN", "ARMD", "DN", "MYA",
    "BRVO", "ODP", "CRVO", "CNV", "RS", "ODE", "LS", "CSR",
    "HTR", "ASR", "CRS", "OTHER",
]


class MuReDDataset(Dataset):
    """PyTorch Dataset for the MuReD multi-label retinal images.

    Args:
        csv_path:   Path to train_data.csv or val_data.csv.
        images_dir: Directory containing the image files.
        transform:  An albumentations.Compose or torchvision.transforms.Compose.
                    If using albumentations, the __call__ should be
                    `transform(image=np.array)["image"]`.
        label_columns: Override label column names if your CSV differs.
        id_column:  Column name that holds the image filename (with or
                    without extension). Auto-detected if None.
    """

    def __init__(
        self,
        csv_path: str | Path,
        images_dir: str | Path,
        transform=None,
        label_columns: Optional[list[str]] = None,
        id_column: Optional[str] = None,
    ) -> None:
        self.df = pd.read_csv(csv_path)
        self.images_dir = Path(images_dir)
        self.transform = transform
        self.label_columns = label_columns or DEFAULT_LABEL_COLUMNS

        # Auto-detect the ID column if not given.
        if id_column is None:
            for cand in ("ID", "id", "Image", "image", "filename", "Filename"):
                if cand in self.df.columns:
                    id_column = cand
                    break
        if id_column is None:
            # Fall back to the first non-label column.
            non_label = [c for c in self.df.columns if c not in self.label_columns]
            if not non_label:
                raise ValueError(
                    "Could not auto-detect ID column. Pass `id_column=` explicitly."
                )
            id_column = non_label[0]
        self.id_column = id_column

        # Sanity check label columns exist.
        missing = [c for c in self.label_columns if c not in self.df.columns]
        if missing:
            raise ValueError(
                f"These label columns are missing from the CSV: {missing}. "
                f"Found columns: {list(self.df.columns)}"
            )

    def __len__(self) -> int:
        return len(self.df)

    def _resolve_path(self, image_id) -> Path:
        """Find the actual file (.png or .tiff)."""
        s = str(image_id)
        # If the value already contains an extension, use it as-is.
        if "." in s:
            return self.images_dir / s
        # Otherwise probe both formats.
        for ext in (".png", ".tiff", ".tif", ".jpg", ".jpeg"):
            p = self.images_dir / (s + ext)
            if p.exists():
                return p
        # Last-resort: glob.
        matches = list(self.images_dir.glob(f"{s}.*"))
        if matches:
            return matches[0]
        raise FileNotFoundError(f"Image not found for id={s} in {self.images_dir}")

    def __getitem__(self, idx: int):
        row = self.df.iloc[idx]
        path = self._resolve_path(row[self.id_column])

        img = Image.open(path).convert("RGB")
        img_arr = np.array(img)

        if self.transform is not None:
            # Support both albumentations and torchvision style.
            try:
                img_t = self.transform(image=img_arr)["image"]
            except TypeError:
                img_t = self.transform(img)
        else:
            img_t = torch.from_numpy(img_arr).permute(2, 0, 1).float() / 255.0

        labels = row[self.label_columns].to_numpy(dtype=np.float32)
        return img_t, torch.from_numpy(labels)


def build_transforms(image_size: int = 224, train: bool = True):
    """Albumentations transforms tuned for fundus images on a small GPU."""
    import albumentations as A
    from albumentations.pytorch import ToTensorV2

    mean = (0.485, 0.456, 0.406)
    std = (0.229, 0.224, 0.225)

    if train:
        return A.Compose([
            A.LongestMaxSize(max_size=image_size + 16),
            A.PadIfNeeded(image_size + 16, image_size + 16,
                          border_mode=0),
            A.RandomCrop(image_size, image_size),
            A.HorizontalFlip(p=0.5),
            A.VerticalFlip(p=0.2),
            A.Rotate(limit=15, p=0.5, border_mode=0),
            A.RandomBrightnessContrast(p=0.3),
            A.Normalize(mean=mean, std=std),
            ToTensorV2(),
        ])
    return A.Compose([
        A.LongestMaxSize(max_size=image_size),
        A.PadIfNeeded(image_size, image_size, border_mode=0),
        A.Normalize(mean=mean, std=std),
        ToTensorV2(),
    ])
