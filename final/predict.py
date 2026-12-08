import argparse
import time
import torch

from p3.localizer import load_localizer, localize_leaf


def predict(image_path, localizer):
    start = time.perf_counter()

    # C1: Leaf localization
    result = localize_leaf(localizer, image_path)

    if result["status"] == "retake_photo":
        return {
            "status": "retake_photo",
            "message": "Please retake the photo.",
            "localizer_confidence": result["confidence"],
            "runtime": time.perf_counter() - start
        }

    # Prepare crop for C2
    crop = result["crop"].resize((224, 224))

    # C2: Disease classification (P2) - pending
    # C3: Calibration and abstention (P4) - pending
    # C4: Grad-CAM and result card (P4) - pending

    return {
        "status": "localized",
        "box": result["box"],
        "localizer_confidence": result["confidence"],
        "crop": crop,
        "runtime": time.perf_counter() - start
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image", help="Path to input photo")
    args = parser.parse_args()

    model = load_localizer(device=torch.device("cpu"))
    result = predict(args.image, model)

    for key, value in result.items():
        if key != "crop":
            print(f"{key}: {value}")

    if result.get("crop") is not None:
        result["crop"].show()