"""Load DenseNet-121 checkpoint and run sigmoid inference."""
from __future__ import annotations

import numpy as np
import torch
import torchvision.models as tv_models
from PIL import Image
from torchvision import transforms

LABELS = [
    "DR", "NORMAL", "MH", "ODC", "TSLN", "ARMD", "DN", "MYA",
    "BRVO", "ODP", "CRVO", "CNV", "RS", "ODE", "LS", "CSR",
    "HTR", "ASR", "CRS", "OTHER",
]
NUM_CLASSES = len(LABELS)
THRESHOLD = 0.5

_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])


def load_model(ckpt_path: str) -> torch.nn.Module:
    model = tv_models.densenet121(weights=None)
    in_features = model.classifier.in_features
    model.classifier = torch.nn.Linear(in_features, NUM_CLASSES)
    state = torch.load(ckpt_path, map_location="cpu", weights_only=True)
    sd = state.get("state_dict", state)
    model.load_state_dict(sd)
    model.train(False)   # set to inference mode (same as .eval())
    return model


def preprocess(image: Image.Image) -> torch.Tensor:
    if image.mode != "RGB":
        image = image.convert("RGB")
    return _TRANSFORM(image).unsqueeze(0)


def predict(model: torch.nn.Module, tensor: torch.Tensor) -> dict:
    with torch.no_grad():
        logits = model(tensor)
        probs = torch.sigmoid(logits).squeeze(0).cpu().numpy()
    result: dict[str, float] = {label: float(probs[i]) for i, label in enumerate(LABELS)}
    top_labels = [label for label, prob in result.items() if prob >= THRESHOLD]
    return {"predictions": result, "top_labels": top_labels}
