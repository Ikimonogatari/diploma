"""FastAPI inference service — /health and /predict endpoints."""
from __future__ import annotations

import io
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

from cam import GradCAM
from model import LABELS, load_model, predict, preprocess

MODEL_PATH = os.environ.get(
    "MODEL_PATH",
    "/home/dicky/Diploma/diploma/Code/runs/bce/best.pt",
)

app = FastAPI(title="Retinal ML Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_model = None
_gradcam = None


@app.on_event("startup")
def _startup():
    global _model, _gradcam
    _model = load_model(MODEL_PATH)
    _gradcam = GradCAM(_model)


@app.get("/health")
def health():
    return {"status": "ok", "model": "densenet121", "labels": LABELS}


@app.post("/predict")
async def predict_route(file: UploadFile = File(...)):
    data = await file.read()
    try:
        image = Image.open(io.BytesIO(data))
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image")

    tensor = preprocess(image)
    result = predict(_model, tensor)

    probs_list = list(result["predictions"].values())
    best_idx = int(max(range(len(probs_list)), key=lambda i: probs_list[i]))
    gradcam_b64 = _gradcam.generate(tensor, best_idx)

    return {**result, "gradcam_b64": gradcam_b64}
