# Face image classification · Gender Detection capstone

[Open the notebook](notebooks/gender_detection.ipynb)

Original capstone by Chandru S and Pearlyn Renita D · PRAICP-1001

This experiment compares a custom CNN and three ImageNet backbones on images organized into two folders labelled man and woman. Accuracy measures agreement with folder labels. A photograph cannot establish a person's gender identity. This exercise is unsuitable for decisions about people.

## Original validation results

The original notebook used 1,847 training and 460 validation images. All six evaluations used the same validation generator, including two outputs originally labelled as test scores. There was no independent test set.

| Model | Validation accuracy |
|---|---:|
| Custom CNN | 96% |
| VGG16 | 90% |
| ResNet50 | 73% |
| ResNet50 fine-tuned | 51% |
| MobileNetV2 | 92% |
| MobileNetV2 fine-tuned | 91% |

![Original validation scores](original_validation.png)

Fine-tuning reduced measured accuracy by 22 percentage points for ResNet50 and one point for MobileNetV2. These figures describe the original run only. The revised notebook replaces generic scaling with model-specific preprocessing and uses a new seeded split. Full training on the original data is needed to evaluate the revision.

## Limitations

Different photos of one person may appear on both sides of an image-level split. Independent evaluation would require a separate test set with no shared identities. Aggregate accuracy cannot establish subgroup performance.

## Run locally

Keep authorized images outside Git. The default location is data/gender_dataset_face with two class folders. In Anaconda PowerShell from this project directory, run

```powershell
conda create -n face-capstone python=3.12 -y
conda activate face-capstone
python -m pip install -r requirements.txt
```

Choose the face-capstone kernel in VS Code. To reuse an external dataset, run this in a temporary cell with your path before the first code cell.

```python
import os
os.environ["FACE_DATA_DIR"] = r"D:\datasets\gender_dataset_face"
```

Run all cells in order. Keras downloads ImageNet weights on first use. The final cell trains the models and prints aggregate validation scores. Remove temporary paths and local outputs before committing.
