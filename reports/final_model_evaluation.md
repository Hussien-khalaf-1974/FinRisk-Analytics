# FinRisk Analytics — Final Model Evaluation

## 1. Selected Model

- Model: Balanced Logistic Regression
- Dataset: Version 2
- Features: 12 (including historical behavioral features)
- Classification Threshold: 0.55

## 2. Test Dataset

- Test Records: 340
- Class 0 (No Significant Delay): 278
- Class 1 (Significant Delay): 62

## 3. Final Evaluation Metrics

| Metric | Score |
|---|---:|
| Accuracy | 0.7000 |
| Precision | 0.3333 |
| Recall | 0.6452 |
| F1 Score | 0.4396 |
| ROC-AUC | 0.7188 |
| PR-AUC | 0.3433 |

## 4. Confusion Matrix

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | 198 | 80 |
| Actual 1 | 22 | 40 |

- True Negatives: 198
- False Positives: 80
- False Negatives: 22
- True Positives: 40

## 5. Business Interpretation

At the selected threshold, the model identified 40 out of
62 significant-delay cases, achieving approximately 64.5% recall.

It also generated 80 false positives, meaning some installments
predicted as high risk did not experience significant delays.

The model can support risk monitoring and prioritization,
but its predictions should not be treated as definitive decisions.

## 6. Limitations

- The project uses synthetic data, not real Money Fellows data.
- The model is an educational MVP, not a production credit-risk system.
- The threshold of 0.55 was selected using the Test Set.
  Therefore, the reported metrics are exploratory and may be
  optimistic; an untouched test set would be needed for an
  unbiased final evaluation after threshold selection.
- Model performance may differ significantly on real-world data.
- Predictions indicate estimated risk, not certainty.

## 7. Saved Artifacts

- Model: models/finrisk_logistic_regression_v2.joblib
- Predictions: data/predictions/installment_predictions_v2.csv