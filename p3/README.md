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

## Fallback decision

The original proposal sets a minimum field-dev recall of 80% at IoU >= 0.5. The trained localizer reached 91.92%, correctly localizing leaves in 91 out of 99 images. Even with the confidence threshold set to 0.85, recall was still at 90.91%.

Since both results are above the required 80%, there is no need to switch to the Segment Anything fallback. The Faster R-CNN model was also tested locally on CPU, and the leaf detection, cropping and retake-photo mechanism all worked as expected.

## Local pipeline testing

The localization part of final/predict.py was tested on CPU with two different images, one showing a tomato leaf and one unrelated to plants. The tomato leaf was detected with a confidence of 99.73% and successfully cropped and resized to 224 x 224 pixels. This took around 0.25 seconds. The non-leaf image had a confidence of 82.31% and was correctly rejected since it was below the threshold of 0.85. This took around 0.31 seconds.

Both tests worked as expected. The reported times do not include loading the model. The next step is to connect the localizer with the classifier and the calibration and Grad-CAM components.

## Leaf Localization Examples

The figure below shows six examples from the development set, including the predicted bounding boxes, confidence scores and resulting leaf crops.

The examples show predictions before applying the confidence threshold of 0.85. Predictions below this threshold are rejected in the final pipeline.

![Development overlays](development_overlays.png)

## Cropped Development Images for P2

The ZIP file containing the 97 cropped development images and the corresponding CSV file can be accessed here:

https://drive.google.com/file/d/119rOt4XlvUARdfNUn_gPTkFQa2O_fsUa/view?usp=sharing

## Training and Evaluation Results

The training loss over the five epochs is shown below.

![Training loss](training_loss.png)

Additional evaluation results are in the following files:

- `localizer_dev_results.csv`: Recall and mean IoU for each of the five checkpoints.
- `threshold_results.csv`: Evaluation results for different confidence thresholds.