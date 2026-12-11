# FinRisk Analytics
## Customer Payment Behavior & Significant Delay Prediction System

**Project Type:** End-to-End Data Science MVP
**Industry:** Financial Services
**Inspiration:** Money Fellows (independent educational project; no affiliation)
**Project Status:** MVP Completed

---

## 1. Project Overview

FinRisk Analytics is an end-to-end Data Science project that analyzes installment payment behavior and predicts the likelihood of significant payment delays.

The project uses synthetic data inspired by installment-based financial services to demonstrate a practical Machine Learning workflow, from data generation and database design to model development, evaluation, and dashboard deployment.

The main objective is to identify installments that may experience significant payment delays and provide analytical insights that can support risk monitoring and prioritization.

## 2. Business Problem

Financial platforms managing recurring installment payments need to understand payment behavior and identify potential delays before they occur.

Without early risk indicators, it can be difficult to prioritize monitoring activities and identify installments that may require additional attention.

FinRisk Analytics addresses this problem by developing a classification model that estimates the probability of significant installment payment delays using historical and installment-related information.

## 3. Machine Learning Objective

**Primary Task:** Binary Classification

**Prediction Unit:** Individual installment

**Prediction Timing:** Three calendar days before the effective due date.

**Target Definition:**

- `0`: Installment paid on time or no more than 6 calendar days after its effective due date.
- `1`: Installment paid 7 or more calendar days late, or remains unpaid at the end of the 7-day grace period.
- `NULL`: Excluded or incomplete observations.

Cancelled installments and installments rescheduled after the prediction timestamp are excluded from the primary modeling dataset.

The model uses only information available at prediction time and eligible historical payment behavior.

## 4. Dataset

The project uses a synthetic Dataset v2 generated specifically for this MVP.

| Dataset Component | Records |
|---|---:|
| Customers | 300 |
| Money Circles | 30 |
| Circle Memberships | 304 |
| Installments | 2,874 |
| Successful Payments | 2,668 |
| Reschedules | 153 |
| Prediction Snapshots | 2,874 |
| Eligible Modeling Records | 2,819 |

**Eligible target distribution:**

- Class 0: 2,354 records (83.5%)
- Class 1: 465 records (16.5%)
- Excluded observations: 55

Customer risk profiles were introduced into synthetic data generation to create a relationship between historical payment behavior and future payment outcomes.

These profiles are used to generate realistic behavioral patterns and are not directly exposed as model features.

## 5. Feature Engineering

The final model uses 12 features:

**Installment and Circle Features**
- `installment_number`
- `installment_amount`
- `payout_position`
- `duration_months`
- `member_count`
- `monthly_payin`

**Due Date Features**
- `due_month`
- `due_day`
- `due_weekday`

**Historical Behavioral Features**
- `prior_installments_count`
- `prior_significant_delays`
- `prior_delay_rate`

Historical features are calculated using eligible prior installment outcomes available before the current prediction timestamp.

Identifiers and post-outcome information are excluded from model training to reduce data leakage.

## 6. Modeling Approach

Several classification approaches were evaluated, including:

- Dummy Classifier
- Random Forest
- Extra Trees
- Gradient Boosting
- Logistic Regression

The selected model is:

**Balanced Logistic Regression with Historical Features**

The model was selected based on its performance in identifying significant-delay cases while considering the class imbalance in the dataset.

A classification threshold of `0.55` was selected to balance Precision and Recall, with F1 Score used as the selection metric.

## 7. Model Evaluation

The selected model was evaluated on a chronological held-out Test Set containing 340 records.

| Metric | Result |
|---|---:|
| Accuracy | 70.00% |
| Precision | 33.33% |
| Recall | 64.52% |
| F1 Score | 43.96% |
| ROC-AUC | 71.88% |
| PR-AUC | 34.33% |

**Confusion Matrix**

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | 198 | 80 |
| Actual 1 | 22 | 40 |

The model identified 40 out of 62 significant-delay cases, achieving approximately 64.5% Recall.

This means the model can identify a meaningful portion of significant-delay cases, although false positives remain an important limitation.

**Evaluation Note:** The threshold was selected using the held-out Test Set. Therefore, these metrics are exploratory and should not be considered an unbiased final performance estimate. A separate validation set and untouched final test set would be required for a stronger evaluation.

## 8. Prediction Results

The saved model was used to generate predictions for all 2,819 eligible records.

| Prediction Category | Records |
|---|---:|
| Low Risk | 2,139 |
| Significant Delay Risk | 680 |
| Total | 2,819 |

Approximately 24.1% of eligible installments were classified as Significant Delay Risk.

These are model predictions, not actual observed delay counts.

## 9. Dashboard

An interactive dashboard was developed using Streamlit.

The dashboard provides:

- Total installment predictions.
- Predicted risk distribution.
- High-risk prediction rate.
- Average predicted probability.
- Actual target distribution.
- Monthly prediction trends.
- Model evaluation metrics.
- Confusion matrix.
- Installment-level prediction details.
- CSV export of filtered predictions.

## 10. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Manipulation | Pandas, NumPy |
| Database | PostgreSQL |
| Database Connectivity | SQLAlchemy, Psycopg |
| Data Visualization | Matplotlib, Seaborn |
| Statistical Analysis | SciPy, Statsmodels |
| Machine Learning | Scikit-learn, Imbalanced-learn |
| Model Serialization | Joblib |
| Dashboard | Streamlit |
| Development | JupyterLab, VS Code |
| Version Control | Git, GitHub |

## 11. High-Level Project Architecture

Synthetic Data Generation
→ PostgreSQL Source Database
→ SQL Data Extraction
→ Python Data Processing
→ Exploratory Data Analysis
→ Feature Engineering
→ Chronological Dataset Preparation
→ Model Training and Comparison
→ Model Evaluation and Threshold Selection
→ Model Serialization
→ Installment-Level Predictions
→ Streamlit Dashboard

## 12. Repository Structure

```text
FinRisk_Analytics/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── predictions/
│
├── notebooks/
│
├── src/
│   ├── data_generation/
│   ├── data_processing/
│   ├── features/
│   ├── modeling/
│   └── evaluation/
│
├── sql/
│   ├── schema/
│   └── analysis/
│
├── models/
├── reports/
├── dashboard/
│   └── app.py
├── tests/
├── docs/
│
├── requirements.txt
└── README.md
```

## 13. Key Project Artifacts

| Artifact | Location |
|---|---|
| Dataset v2 Generator | `src/data_generation/generate_data_v2.py` |
| EDA Notebook | `notebooks/02_exploratory_data_analysis_v2.ipynb` |
| Saved Model | `models/finrisk_logistic_regression_v2.joblib` |
| Predictions | `data/predictions/installment_predictions_v2.csv` |
| Evaluation Report | `reports/final_model_evaluation.md` |
| Streamlit Dashboard | `dashboard/app.py` |

## 14. How to Run the Dashboard

Clone the repository and activate the project virtual environment.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

The dashboard reads the generated predictions from:

`data/predictions/installment_predictions_v2.csv`

## 15. Limitations and Future Improvements

- The project uses synthetic data, not actual Money Fellows customer or transaction records.
- Synthetic behavioral patterns may not represent real-world payment behavior.
- The selected threshold was tuned using the Test Set, which limits the independence of the reported evaluation.
- The model has not been validated on real financial data.
- Predictions are risk indicators, not definitive financial decisions.
- The project is an educational MVP and is not intended for production credit decisions.

Potential future improvements include:

- Evaluating the model using an independent validation and final test strategy.
- Testing on representative real-world data, where legally authorized.
- Improving model calibration and explainability.
- Monitoring model performance over time.
- Expanding analytical insights and dashboard capabilities.

## 16. Project Documentation

The project follows its documented requirements and architecture baseline:

- Business Requirements Document (BRD) — Version 1.0
- Product Requirements Document (PRD) — Version 1.3
- Technical Architecture Document (TAD) — Version 1.0
- Business Rules Specification — Version 1.0

The `docs/README.md` file serves as the documentation index.

## 17. Disclaimer

FinRisk Analytics is an independent educational portfolio project inspired by a publicly recognizable financial-services business model.

It is not affiliated with, endorsed by, or based on the internal data, proprietary systems, or confidential business rules of Money Fellows.

All generated data and results are synthetic and intended solely for educational and portfolio demonstration purposes.
