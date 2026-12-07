from pathlib import Path

import torch
from PIL import Image, ImageOps
from torchvision.transforms import functional as F
from torchvision.models.detection import (
    fasterrcnn_mobilenet_v3_large_fpn
)
from torchvision.models.detection.faster_rcnn import (
    FastRCNNPredictor
)


DEFAULT_THRESHOLD = 0.85
MODEL_PATH = Path(__file__).parent / "leaf_localizer.pth"


def load_localizer(model_path=MODEL_PATH, device=None):

    if device is None:
        device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

    # Reconstruct the trained model architecture
    model = fasterrcnn_mobilenet_v3_large_fpn(
        weights=None,
        weights_backbone=None
    )

    in_features = model.roi_heads.box_predictor.cls_score.in_features

    model.roi_heads.box_predictor = FastRCNNPredictor(
        in_features, 2
    )

    # Load trained weights
    model.load_state_dict(
        torch.load(
            model_path,
            map_location=device,
            weights_only=True
        )
    )

    model.to(device)
    model.eval()

    return model


@torch.no_grad()
def localize_leaf(model, image, threshold=DEFAULT_THRESHOLD):

    # Accept either an image path or a PIL image
    if isinstance(image, (str, Path)):
        image = Image.open(image)

    image = ImageOps.exif_transpose(image).convert("RGB")

    device = next(model.parameters()).device
    image_tensor = F.to_tensor(image).to(device)

    prediction = model([image_tensor])[0]

    # No leaf detected
    if len(prediction["boxes"]) == 0:
        return {
            "status": "retake_photo",
            "confidence": 0.0,
            "box": None,
            "crop": None
        }

    # Select the highest-confidence prediction
    best_idx = prediction["scores"].argmax()
    confidence = prediction["scores"][best_idx].item()
    box = prediction["boxes"][best_idx].cpu().tolist()

    # Reject low-confidence predictions
    if confidence < threshold:
        return {
            "status": "retake_photo",
            "confidence": confidence,
            "box": box,
            "crop": None
        }

    # Crop the detected leaf
    crop = image.crop(tuple(round(x) for x in box))

    return {
        "status": "accepted",
        "confidence": confidence,
        "box": box,
        "crop": crop
    }