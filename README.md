# FinRisk Analytics
## Customer Payment Behavior & Default Prediction System

**Project Type:** Data Science  
**Industry:** Financial Services  
**Client Reference:** Money Fellows (inspiration only; no affiliation)  
**Project Status:** Environment Setup

---

## 1. Project Overview

FinRisk Analytics is a Data Science project that analyzes customer payment behavior and predicts the likelihood of significant installment payment delays.

The project uses a synthetic dataset inspired by installment-based financial services. It is designed for educational purposes and to demonstrate an end-to-end Data Science workflow.

## 2. Business Problem

Financial platforms that manage recurring installments need to understand customer payment behavior and identify installments that may become significantly overdue.

The project addresses this challenge by analyzing historical payment patterns and developing a Machine Learning classification model to estimate the probability of significant delay.

## 3. Machine Learning Objective

**Primary Task:** Binary Classification.

**Prediction Unit:** Individual installment.

**Prediction Timing:** Three calendar days before the effective due date.

**Target Definition:**
- `0`: Installment paid no more than 6 days after its effective due date.
- `1`: Installment paid 7 or more days after its effective due date, or remains unpaid/partially paid at the end of the 7-day grace period.

Cancelled installments and installments rescheduled after the prediction timestamp are excluded from the primary modeling datasets, according to the approved requirements.

## 4. Technology Stack

- **Programming:** Python
- **Data Manipulation:** Pandas, NumPy
- **Database:** PostgreSQL
- **Database Connectivity:** SQLAlchemy, Psycopg
- **Visualization:** Matplotlib, Seaborn
- **Statistical Analysis:** SciPy, Statsmodels
- **Machine Learning:** Scikit-learn, Imbalanced-learn
- **Development Environment:** JupyterLab, VS Code
- **Business Intelligence:** Power BI
- **Version Control:** Git, GitHub

## 5. High-Level Project Architecture

Synthetic Data Generation  
→ PostgreSQL Database  
→ SQL and Python Data Processing  
→ Exploratory Data Analysis  
→ Feature Engineering  
→ Dataset Preparation  
→ Model Training and Evaluation  
→ Customer Segmentation  
→ Power BI Dashboard  
→ Business Recommendations

## 6. Repository Structure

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
├── tests/
├── docs/
│
├── requirements.txt
└── README.md
```

## 7. Project Documentation

The project follows an approved requirements and architecture baseline:

- Business Requirements Document (BRD) — Version 1.0
- Product Requirements Document (PRD) — Version 1.2
- Technical Architecture Document (TAD) — Version 1.0
- Implementation Roadmap — Version 1.0

The `docs/README.md` file serves as the documentation index. Detailed document files will be maintained in the documentation directory.

## 8. Project Scope

The project covers:

- Synthetic data generation.
- Relational database design and SQL analysis.
- Data cleaning and validation.
- Exploratory Data Analysis (EDA).
- Statistical analysis.
- Feature engineering.
- Binary classification.
- Model comparison and evaluation.
- Imbalanced learning and hyperparameter tuning.
- Model interpretation and feature importance.
- Customer segmentation.
- Power BI dashboard development.
- Business recommendations and final documentation.

## 9. Important Limitations

- All project data is synthetic.
- The dataset does not contain actual Money Fellows customer or transaction records.
- Results cannot be interpreted as evidence of real-world company performance.
- Predictions are educational analytical outputs, not production credit decisions.
- The project does not automatically approve or reject customers.

## 10. Development Principles

- Follow the approved BRD, PRD, and TAD.
- Prevent data leakage.
- Preserve reproducibility and traceability.
- Validate data before analysis and modeling.
- Keep source data separate from processed and modeling datasets.
- Prefer clear, explainable solutions over unnecessary complexity.
- Document assumptions, limitations, and decisions.

## 11. Disclaimer

This is an independent educational portfolio project inspired by a publicly recognizable financial-services business model. It is not affiliated with, endorsed by, or based on the internal data or systems of Money Fellows.
