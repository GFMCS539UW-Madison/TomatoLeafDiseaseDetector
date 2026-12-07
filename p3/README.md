# P3 - Leaf Localizer and Integration

For leaf localization, we used a pretrained Faster R-CNN
with a MobileNetV3-Large FPN backbone and fine-tuned it
on the PlantDoc dataset.

## Training

- 2,196 training images
- 7,826 bounding boxes
- 99 development images
- 5 epochs

Epoch 5 performed best on the development set, with
a recall of 91.92% and a mean IoU of 0.7938.

## Confidence threshold

We chose a confidence threshold of 0.85 to keep a good
balance between recall and precision.

- Recall: 90.91%
- Precision: 92.78%
- Coverage: 97.98%

Out of 99 development images, 97 were accepted and
2 were rejected.

The model crops the leaf with the highest confidence
score. If no leaf is detected or the score is below
0.85, the user is asked to retake the photo.

## Files

- `localizer.py`: Code for leaf detection and cropping.
- `leaf_localizer.pth`: Trained weights from epoch 5.
- `P3_Leaf_Localizer.ipynb`: Training and evaluation notebook.

The localizer will be used in `final/predict.py` before
passing the cropped image to the disease classifier.