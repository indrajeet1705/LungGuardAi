"""Image model inference — EfficientNet-B0 loaded from saved checkpoint."""

import io
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from pathlib import Path

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "ml" / "saved_models"
MODEL_PATH = MODELS_DIR / "image_model.pth"

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD  = [0.229, 0.224, 0.225]

_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

_model   = None
_classes = None
_device  = None


def _load():
    global _model, _classes, _device
    if _model is not None:
        return
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Image model not found at {MODEL_PATH}. "
            "Run  ml/train_image_model.py  first."
        )
    _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ckpt    = torch.load(MODEL_PATH, map_location=_device)
    _classes = ckpt["classes"]

    try:
        m = models.efficientnet_b0(weights=None)
    except TypeError:
        m = models.efficientnet_b0(pretrained=False)

    m.classifier[1] = nn.Linear(m.classifier[1].in_features, len(_classes))
    m.load_state_dict(ckpt["model_state_dict"])
    m.eval()
    _model = m.to(_device)


def predict_image(image_bytes: bytes) -> dict:
    _load()

    img    = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = _transform(img).unsqueeze(0).to(_device)

    with torch.no_grad():
        logits = _model(tensor)
        probs  = F.softmax(logits, dim=1)[0].cpu().tolist()

    pred_idx   = int(max(range(len(probs)), key=lambda i: probs[i]))
    pred_class = _classes[pred_idx]
    confidence = probs[pred_idx]
    is_cancer  = pred_class != "normal"

    normal_prob = probs[_classes.index("normal")] if "normal" in _classes else 0.0

    return {
        "predicted_class":    pred_class,
        "is_cancer":          is_cancer,
        "confidence":         round(confidence, 4),
        "probabilities":      {c: round(p, 4) for c, p in zip(_classes, probs)},
        "cancer_probability": round(1.0 - normal_prob, 4),
    }
