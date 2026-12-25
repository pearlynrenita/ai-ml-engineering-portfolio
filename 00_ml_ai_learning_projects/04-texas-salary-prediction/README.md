# Texas state employee salary prediction

[Explore the executed notebook](notebooks/texas_salary_prediction.ipynb)

Original capstone by Chandru S and Pearlyn Renita D · PRCP-1024

How closely can job characteristics explain annual salary in this Texas payroll snapshot? The decision tree had the lowest mean absolute error, **$3,532 per record**, compared with $15,873 for predicting the training median. Random forest performed best when large misses received more weight.

![Average absolute error by model](errors.png)

## Held-out comparison

| Model | MAE (USD) | RMSE (USD) | R² |
|---|---:|---:|---:|
| Decision tree | 3,531.67 | 6,681.37 | 0.9272 |
| XGBoost | 3,555.54 | 6,595.35 | 0.9291 |
| Random forest | 3,608.13 | 6,582.13 | 0.9294 |
| Linear regression | 3,868.94 | 7,473.01 | 0.9090 |
| Median baseline | 15,872.93 | 25,484.64 | −0.0586 |

The comparison uses 119,470 training records and 29,868 held-out records from the same snapshot. The models use agency, job class, employment status and weekly hours. Five-fold cross-fitting encodes each training row's categories from other folds. Held-out rows use mappings learned exclusively from training. Reported R² is unadjusted.

## Payroll findings

- Of 149,481 rows, 149,338 remained across 112 agencies after excluding records flagged as hidden or duplicated. The median annual salary was $44,642.
- The interquartile range rule flagged 13 salaries below $3,042 and 8,994 above $91,565. We retained them because unusual pay can reflect hours or job responsibilities.
- Among 40-hour positions, the Teacher Retirement System had the largest observed difference in median pay between management-labelled and other titles ($95,603). The comparison requires at least 30 records per group and uses the words manager, director or supervisor as a proxy. Job mix and seniority can affect this gap.

## Limits and privacy

This snapshot cannot establish changes in pay or staffing over time. A hire date alone gives no history of salary changes. Randomly held-out rows may share job classes and agencies with training rows. Performance on future payrolls or new agencies remains unknown.

The notebook reads selected columns and reports aggregate results. It excludes names, state employee numbers, gender, ethnicity, hourly rates, monthly pay and combined salary totals. The exercise describes historical patterns and should not determine individual pay.

## Reproduce

Place your authorized copy of the original CSV at `data/salary.csv` beside the notebooks folder. Keep it local. From this project directory in Anaconda PowerShell, run

```powershell
conda create -n texas-salary python=3.12 -y
conda activate texas-salary
python -m pip install -r requirements.txt
```

Open the notebook in VS Code, choose the texas-salary kernel and run all cells. The recorded run used Linux and the CPU build of XGBoost. Windows uses the standard XGBoost package. Small numerical differences are possible.
