# FIFA 20 player analysis

[View the notebook and results](notebooks/fifa_player_analysis.ipynb)

Original capstone by Chandru S and Pearlyn Renita D · PRCP-1004

How do age, attacking role and playing style vary across the FIFA 20 roster? This revised analysis covers 18,278 unique players. It uses the first listed position as each player's primary role.

## Three findings

- England leads the roster with 1,667 players, followed by Germany with 1,216 and Spain with 1,035. These counts reflect game coverage.
- Average ratings rise from 57.3 at age 18 to 69.0 at 27, then stay near 69–70 through age 35. A single season cannot tell us when an individual stops improving.
- Right wingers have the highest mean wage (€15,848), but strikers have the highest median (€4,000 versus €3,000 for either wing). The answer depends on whether the question concerns average payroll or a typical player.

![Overall rating by age](age_ratings.png)

## What the clusters capture

Goalkeepers have distinct skill measures. The model therefore groups 16,242 outfield players using 15 standardized skills. Ten principal components retain 96.65% of their variance. Position, wage and nationality are excluded from fitting.

| Profile | Players | Evidence from the roster |
|---|---:|---|
| Balanced | 6,367 | Highest mean passing (64.6), including 1,634 central midfielders |
| Centre-back heavy | 4,075 | 2,633 centre-backs, with mean shooting of 36.2 across the group |
| Attack oriented | 5,800 | 2,298 strikers and the highest mean pace (72.8) |

The original notebook appended cluster IDs to the PCA table before scoring. This revision scores only the ten components. It also changes the population and feature set, so scores across versions are not directly comparable.

On a fixed sample of 2,500 players, two clusters scored 0.2284 and three scored 0.2268. We retain three for interpretation. The full three-cluster silhouette of **0.23435** indicates substantial overlap. These profiles describe tendencies and cannot predict future performance.

## Run locally

1. Create a local `data` folder alongside `notebooks`. Place the original FIFA 20 Career Mode file `players_20.csv` inside it. The dataset is excluded from Git.
2. In Anaconda PowerShell from the project directory, run

```powershell
conda create -n fifa-analysis python=3.12 -y
conda activate fifa-analysis
python -m pip install -r requirements.txt
```

3. In VS Code, open the notebook, select the fifa-analysis kernel and run all cells. The full silhouette calculation can take longer than fitting K-Means. Cluster numbers can vary across platforms. Compare the profiles using their skill averages.
