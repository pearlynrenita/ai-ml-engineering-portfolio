# Dog breed classification with MobileNetV2

[Open the notebook](notebooks/dog_breed_classification.ipynb)

Original capstone by Chandru S and Pearlyn Renita D · PRAICP-1007

Given a dog photograph, the model ranks three candidates from 120 breed folders. A frozen ImageNet feature extractor feeds a trainable classifier. The scores describe relative preferences among the available classes. The model always returns candidates, even for an unrelated image.

## Original training run

The saved notebook recorded 16,507 training images and 4,072 validation images. Validation accuracy peaked at **69.30% in epoch 5** and finished at 68.52% in epoch 10. Training accuracy reached 85.53%. The widening gap suggests overfitting. The original generator also augmented validation images, which can make the comparison noisy.

![Original accuracy by epoch](original_accuracy.png)

These measurements come from the original training log. No separate test score was recorded.

## Revised workflow

The revised notebook splits the files using a fixed seed and checks for overlapping file paths. It applies augmentation during training only, scales pixels to the MobileNetV2 input range of −1 to 1, and connects dropout to the classifier. Early stopping restores the weights with the best validation accuracy. The revised split can differ from the original. Full training on the breed photos is still needed to measure revised performance.

## Run locally

Keep the dataset outside Git. The dataset directory must contain 120 subfolders, one per breed. The notebook defaults to `data/Dogs_class` in this project. To reuse a separate directory, set the environment variable before starting the notebook kernel.

In Anaconda PowerShell from this project folder, run

```powershell
conda create -n dog-breeds python=3.12 -y
conda activate dog-breeds
python -m pip install -r requirements.txt
```

In VS Code choose the dog-breeds kernel. If the images are elsewhere, run this in a temporary cell before the first code cell, replacing the example path.

```python
import os
os.environ["DOG_BREED_DIR"] = r"D:\datasets\Dogs_class"
```

Run the notebook in order. Keras downloads ImageNet weights on first use. The final cell ranks breeds for a validation image. To try an external photo after fitting, call `top_three(path)` with a local image path. Keep personal paths and photos out of commits.
