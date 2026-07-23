# Task 4 - Advanced Analytics Results

## Statistical tests

- Welch t-test, Consumer vs Corporate profit: statistic -0.8814, p=0.378147; **Fail to reject H0** at alpha 0.05.
- Chi-square, region vs category: statistic 5.5472, p=0.475766; **Fail to reject H0**.
- 95% confidence interval for mean order-line profit: $24.16 to $33.19.

## Time series

- 3-month moving-average forecast on the final 6 months.
- MAE: $19,921.56; RMSE: $23,874.51.
- This is a transparent baseline, not a production forecast.

## Customer segmentation

- Selected k=2 with silhouette score 0.255.
- Method: Highest silhouette score among k=2..7, checked against elbow curve.
- Cluster sizes: {'0': 493, '1': 311}.

## Profit model

- Model: Linear Regression with scaling and one-hot encoding.
- R-squared: 0.4893
- MAE: $61.68
- RMSE: $214.07
- Leakage control: Profit was excluded from all predictors; features are available at order-line level.

## Limitations

The regression is explanatory and uses a fictitious retail sample. Forecast validation has only six holdout months, and K-Means assumes roughly spherical standardized clusters.
