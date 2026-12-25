# Forecasting monthly peak daily rainfall

[Open the forecasting notebook](notebooks/rainfall_forecasting.ipynb) · PRAICP-1004

The target is the highest single-day rainfall total in the next month, in millimetres. The recurrent networks use 12 months of rainy-day counts and peak daily rainfall. The statistical models use rainfall history alone.

## Original notebook results

The original files yielded 462 monthly observations. The last 12 months were used for evaluation.

| Model | Forecast design | RMSE (mm) | MAE (mm) |
|---|---|---:|---:|
| LSTM | Rolling one month | 27.59 | 22.90 |
| GRU | Rolling one month | 27.72 | 22.10 |
| ARIMA | Fixed 12 months | 26.25 | 21.73 |
| SARIMA | Fixed 12 months | 24.68 | 20.37 |

SARIMA recorded lower errors than ARIMA under the same fixed forecast design. The original neural models had access to more recent observations and used scaling fitted on the full series. The four historical scores cannot establish an overall winner.

## Revised comparison

Every model predicts one month ahead across the same 12 months. A seasonal baseline uses the observation from the same month one year earlier. ARIMA and SARIMA update their state only after each prediction. LSTM and GRU use earlier observations and a separate 12-month validation period for early stopping. The scaler learns only from the neural training period.

The notebook plots forecasts and calculates both error metrics in millimetres. Lower is better. The revised workflow was checked on synthetic monthly inputs only. Run it on the original files before reporting new results. A single year of forecasts gives limited evidence about unusual seasons.

## Reproduce

Place these original two-column CSVs in a local data folder beside notebooks, or set RAINFALL_DIR to their existing directory before the first cell. Each file must contain a header, a YYYY-MM month and one numeric value per row.

- rainfall-monthly-number-of-rain-days.csv
- rainfall-monthly-highest-daily-total.csv

In Anaconda PowerShell from this project folder, run

```powershell
conda create -n rainfall-ts python=3.12 -y
conda activate rainfall-ts
python -m pip install -r requirements.txt
```

Open the notebook in VS Code, select the rainfall-ts kernel and run all cells. Inspect any model convergence warnings before interpreting results.
