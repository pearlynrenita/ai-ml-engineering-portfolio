# Earthquake damage prediction

[Open the analysis notebook](notebooks/earthquake_damage_prediction.ipynb)

**Original capstone contributors** · Chandru S and Pearlyn Renita D · PRCP-1015

Can building characteristics help distinguish three levels of observed earthquake damage? This portfolio revision compares five models against a classifier that always predicts grade 2.

## Validation results

The feature and label files matched one-to-one on 260,601 building IDs. A stratified split with seed 42 assigned 208,480 buildings to training and 52,121 to validation. Grade 1 accounts for only 9.6% of records. Macro F1 gives it the same weight as each of the other grades.

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Neural network | 69.21% | 0.6274 |
| XGBoost | 69.11% | 0.6143 |
| Decision tree | 68.21% | 0.6056 |
| Random forest | 68.31% | 0.5931 |
| Logistic regression | 67.40% | 0.5910 |
| Majority class | 56.89% | 0.2417 |

The neural network ranked first by macro F1, with accuracy only 0.11 percentage points above XGBoost. It identified 81.6% of grade 2 buildings but only 43.8% of grade 1 and 55.4% of grade 3. Of the 17,444 grade 3 buildings, 7,689 were classified as grade 2. This tendency to predict the middle grade matters more for interpreting the results than the small accuracy gap between the leading models.


## Reproduce the comparison

1. Obtain the two training CSVs for the Richter’s Predictor building damage dataset from your authorized copy. Create a local `data` folder beside `notebooks` and place `train_values.csv` and `train_labels.csv` inside it. Keep both files out of Git.
2. From this project folder, run the following in an Anaconda PowerShell terminal.

```powershell
conda create -n earthquake-ml python=3.12 -y
conda activate earthquake-ml
python -m pip install -r requirements.txt
```

3. Open the notebook in VS Code with the Jupyter extension, select the earthquake-ml kernel and choose **Run All**. The last code cell computes the ranking, per-grade report and confusion matrix.

The recorded run used Python 3.12 and the CPU build of XGBoost on Linux. The requirements use the standard XGBoost distribution for Windows. Results may vary slightly by platform.

## Method and scope

This revision replaces manual scores and repeated split selection with one common evaluation. Preprocessing learns categories and scaling parameters from training rows only. The model uses the broad geographic code and excludes the two finer location identifiers. XGBoost receives grades 0–2 internally, and the report restores grades 1–3.

The same validation set is used for comparison and selection. A random split may place nearby buildings on both sides. A geographic holdout would better assess transfer to a new region. This educational analysis cannot determine whether a building is safe to occupy.
