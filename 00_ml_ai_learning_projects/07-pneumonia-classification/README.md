# Pneumonia classification from chest X-rays

[Open the revised notebook](notebooks/pneumonia_classification.ipynb)

Original capstone by Chandru S and Pearlyn Renita D · PRAICP-1012

This educational project compares four image classifiers against the dataset labels NORMAL and PNEUMONIA. It is unsuitable for diagnosis or clinical decisions.

## Original experiment

The saved training logs list 5,216 training images, 16 validation images and 624 test images. The test set contains 234 NORMAL and 390 PNEUMONIA images. The table uses the rounded test reports in the original notebook, with the exact single-class accuracy calculated from those counts.

| Model | Accuracy | Sensitivity (PNEUMONIA recall) | Specificity (NORMAL recall) |
|---|---:|---:|---:|
| Custom CNN | 87% | 85% | 91% |
| VGG16 | 91% | 97% | 82% |
| ResNet50 | 86% | 98% | 66% |
| EfficientNetB0 | 62.5% | 100% | 0% |

![Original test recall by class](original_recall.png)

VGG16 recorded the highest accuracy. ResNet50 had slightly higher sensitivity but lower specificity. EfficientNetB0 assigned the PNEUMONIA label to all 624 images at the original threshold. It matched the majority baseline and achieved only 50% balanced accuracy.

## What changed

The original EfficientNet pipeline divided pixel values by 255 before the backbone's internal rescaling. The revision feeds it pixels in the 0–255 range, uses ImageNet preprocessing for VGG16 and ResNet50, and rescales inputs to the custom CNN. Whether preprocessing caused the failure remains unconfirmed.

The revised benchmark freezes all three pretrained backbones, simplifies the classifier heads and uses early stopping. It collects predictions alongside the corresponding labels, reports confusion matrices and flags any single-class result. The decision threshold stays at 0.5. This is a revised experiment. Its performance requires a new run with the original images.

Only 16 validation images informed early stopping in the original split. The same test set was compared across multiple models. Patient overlap across folders has not been checked. Further evaluation would require an independent patient-level split.

## Run locally

Use authorized local images only. Keep the dataset outside Git. The root folder must contain train, val and test, each with NORMAL and PNEUMONIA subfolders.

In Anaconda PowerShell from this project directory, run

```powershell
conda create -n chest-cnn python=3.12 -y
conda activate chest-cnn
python -m pip install -r requirements.txt
```

Select the chest-cnn kernel in VS Code. The notebook looks under data/chest_xray by default. For an external folder, use a temporary cell before the first code cell and adjust this example.

```python
import os
os.environ["CHEST_XRAY_DIR"] = r"D:\datasets\chest_xray"
```

Run all cells in order. Keras downloads the ImageNet weights on first use. Remove local paths before committing. The notebook reports aggregate metrics without displaying X-rays.
