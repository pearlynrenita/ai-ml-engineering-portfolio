# Machine learning and AI capstones

Eight Python projects explore tabular prediction, clustering, image classification and time series forecasting. Each project links to a notebook, explains its evaluation and includes a separate requirements file.

## Data science

| Project | Methods | Result from the revised notebook |
|---|---|---|
| [01 · Earthquake damage](01-earthquake-damage-prediction/) | Neural network, tree ensembles, logistic regression | Neural network achieved 69.21% validation accuracy and 0.6274 macro F1 across three grades. |
| [02 · FIFA player profiles](02-fifa-player-analysis/) | PCA and K-Means | Three overlapping profiles among 16,242 outfield players, with a silhouette score of 0.23435. |
| [03 · Handwritten digits](03-handwritten-digit-recognition/) | Convolutional neural network | 9,865 correct classifications on 10,000 MNIST test images. |
| [04 · Texas salary prediction](04-texas-salary-prediction/) | Regression and cross-fitted target encoding | Decision tree achieved the lowest mean absolute error at $3,532. Random forest achieved R² of 0.9294. |

## AI and forecasting

The following results come from the original notebooks. Revised code was checked with synthetic inputs. Reproducing the experiments requires the original datasets.

| Project | Methods | Original finding |
|---|---|---|
| [05 · Dog breeds](05-dog-breed-classification/) | MobileNetV2 transfer learning | Peak validation accuracy of 69.30% across 120 breeds. |
| [06 · Face image classification](06-gender-detection/) | Custom CNN and three pretrained networks | CNN matched 96% of validation folder labels. These labels cannot establish gender identity. |
| [07 · Chest X-ray classification](07-pneumonia-classification/) | CNN, VGG16, ResNet50 and EfficientNetB0 | VGG16 recorded 91% test accuracy. Class-specific recall exposed a single-class failure in EfficientNetB0. Educational use only. |
| [08 · Rainfall forecasting](08-rainfall-time-series-forecasting/) | LSTM, GRU, ARIMA and SARIMA | SARIMA achieved 20.37 mm mean absolute error on a fixed 12-month forecast. The revision aligns all forecast horizons. |

## Running a project

Open a project above and follow its README to create a separate Python 3.12 environment, locate the data and select the notebook kernel. Raw datasets, private images and model weights are excluded. Contributor credits appear in the individual projects where recorded.
