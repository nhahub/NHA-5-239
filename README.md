# 🚦 Smart City — Road Accident Risk Intelligence System

A Machine Learning & Data Analytics project built for the **Digital Egypt Pioneers Initiative (DEPI)** to analyze road accident patterns and predict pre-accident **Road Risk Scores (`0.00` – `1.00`)** using weather, visibility, traffic density, and temporal features.

---

## 📁 Project Structure

```text
Final_Project/
├── clean.ipynb                  # Data audit, cleaning, and feature selection
├── code.ipynb                   # EDA, model training, evaluation, and model export
├── roads_dataset.csv            # Raw dataset (20,000 rows × 24 columns)
├── roads_dataset_cleaned.csv    # Cleaned dataset (20,000 rows × 16 columns)
├── models/
│   └── risk_model.joblib        # Serialized best model (Ridge Regression) + feature schema
└── docs/
    ├── Project_Proposal.md      # DEPI Project Proposal & 4-week team plan
    └── Project_Documentation.md # Full SRS, Architecture, DFD, QA Test Cases & User Manual
```

---

## 📊 Key Results (from `code.ipynb`)

| Model | Train $R^2$ | Test $R^2$ | MAE | RMSE |
| :--- | :---: | :---: | :---: | :---: |
| **Ridge Regression** | **0.8925** | **0.8898** | **0.0514** | **0.0715** |
| **Linear Regression** | 0.8925 | 0.8898 | 0.0514 | 0.0715 |
| **Gradient Boosting** | 0.8939 | 0.8894 | 0.0514 | 0.0717 |
| **Random Forest (Tuned)** | 0.9267 | 0.8859 | 0.0525 | 0.0728 |

---

## ⚙️ System Requirements & Installation

- Python 3.10+
- Install required packages:
```bash
pip install pandas numpy scikit-learn matplotlib seaborn joblib
```

---

## 🚀 Execution Guide

1. **Data Cleaning:**
   Open `clean.ipynb` and run all cells to audit `roads_dataset.csv` and produce `roads_dataset_cleaned.csv`.
2. **EDA & Model Training:**
   Open `code.ipynb` and run all cells to generate visualizations, compare the 4 regression models, and save `models/risk_model.joblib`.

---

## 👥 Team Members (DEPI)

- **Ahmed (أحمد)** — Project Team Leader & Data Engineering Lead
- **Abdelrahman / Abdo (عبدالرحمن)** — Data Preparation & Preprocessing Engineer
- **Sama (سما)** — EDA & Machine Learning Engineer
- **Basmala (بسملة)** — ML Evaluation & Modeling Engineer
- **Ziad (زياد)** — UI/UX, Dashboard & Presentation Lead
- **Mahdy (مهدي)** — System Analysis, QA Testing & Documentation Lead
