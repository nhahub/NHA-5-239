# Project Documentation — Smart City Road Accident Risk Intelligence System

**Initiative:** Digital Egypt Pioneers Initiative (DEPI)  
**Project Folder:** `Final_Project`  
**Team Members:** Ahmed Harby (Team Leader), Abdelrahman Emad-Eldien, Sama Ahmed, Basmala, Ziad Medhat, Mahdy Diab  

---

## 1. Project Planning & Management

### 1.1 Project Overview & Objectives
The **Smart City Road Accident Risk Intelligence System** predicts road accident risk scores (`0.00`–`1.00`) using environmental, temporal, and traffic-condition features. Unlike naive post-accident models that leak outcome data (`casualties`, `accident_severity`), this system strictly uses **pre-accident** inputs so it can serve as a proactive decision-support tool.

### 1.2 Key Performance Indicators (KPIs)
| Category | Metric | Target | Achieved |
| :--- | :--- | :--- | :--- |
| **Data Quality** | Missing Values / Duplicates in Clean Dataset | `0` nulls, `0` duplicates | `0` nulls, `0` duplicates (`20,000 × 16`) |
| **Model Accuracy** | Test Coefficient of Determination ($R^2$) | $\ge 0.85$ | **`0.8898`** (Ridge / Linear Regression) |
| **Model Error** | Mean Absolute Error (MAE) / RMSE | $\le 0.06$ / $\le 0.08$ | **`0.0514`** MAE / **`0.0715`** RMSE |
| **Generalization** | Train-Test $R^2$ Gap (Overfitting Control) | $< 0.05$ | **`0.0027`** (Ridge: `0.8925` vs `0.8898`) |

### 1.3 Risk Assessment & Mitigation Plan
| Risk | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Data Leakage** (`casualties`, `accident_severity`) | Inflated offline metrics unusable in real-time prediction | Explicitly dropped `casualties` in `clean.ipynb` and excluded `accident_severity` from `X` in `code.ipynb`. |
| **Sparse Column Noise** (`festival` 99.42% NaN) | High-dimensional sparse dummies with negligible gain | Audited impact (`ΔR² = 0.0017`) and dropped `festival` cleanly. |
| **Overfitting on City/GPS Coordinates** | Model memorizes 8 Indian cities instead of road conditions | Dropped `city`, `state`, `latitude`, `longitude` before modeling so predictions generalize to any road. |
| **Misleading IQR Outliers on Binary Flags** | Binary `0/1` flags (`is_peak_hour`) flagged as 4,948 outliers | Excluded binary flags (`is_weekend`, `traffic_signal`, `is_peak_hour`) from IQR checks. |

---

## 2. Literature Review & Domain Insights
Traditional road-safety reporting is **reactive**—analyzing accidents only after casualties occur. Modern Smart City platforms apply supervised Machine Learning on historical traffic, weather, and temporal logs to estimate **pre-accident risk** in real time.

### Suggested Improvements (Future Enhancements)
1. **Live Weather & Traffic APIs:** Replace manual inputs with real-time OpenWeather and traffic-sensor feeds.
2. **Geospatial Blackspot Clustering:** Integrate real road-network GIS data (beyond synthetic city bounding boxes) to map physical blackspots.
3. **Computer Vision Integration:** Connect roadside camera feeds to automatically infer `visibility` and `traffic_density`.

---

## 3. Requirements Gathering

### 3.1 Stakeholder Analysis
- **Traffic & City Planners:** Need aggregate risk patterns by weather, visibility, and peak hours to optimize signals and patrols.
- **Commuters & Fleet Operators:** Need an instant risk score before starting a trip under given road/weather conditions.
- **DEPI Evaluators / Technical Reviewers:** Require reproducible code, clean documentation, and clear team accountability.

### 3.2 User Stories
- *As a city traffic analyst*, I want to see how fog, rain, and peak hours affect accident risk so I can prioritize safety interventions.
- *As a road user*, I want to input current weather, visibility, road type, and time of day to get an immediate risk score (`0`–`100%`).
- *As a data scientist*, I want a clean, leakage-free dataset and reproducible notebook pipeline so model metrics are trustworthy.

### 3.3 Functional & Non-Functional Requirements
- **Functional:** Load and audit raw CSV; clean and export `roads_dataset_cleaned.csv`; generate EDA plots; train and compare 4 regression models; serialize best model (`models/risk_model.joblib`); serve interactive risk predictions via UI.
- **Non-Functional:** Reproducible execution (`random_state=42`); fast inference (`< 100 ms` per prediction); zero data leakage; clean modular notebooks.

---

## 4. System Analysis & Design

### 4.1 Problem Statement
Road accidents cause severe human and economic losses, yet authorities often lack proactive tools that quantify how **weather, visibility, traffic density, and peak-hour timing** combine to elevate road risk before an incident occurs.

### 4.2 Software Architecture
```
[roads_dataset.csv (20,000 × 24)]
        │
        ▼
[1. Data Cleaning Pipeline — clean.ipynb]
   • Drop festival (99.42% NaN), casualties (leakage), accident_id, time, city, state, lat/lon
   • Verify 0 duplicates & IQR on continuous numeric features
        │
        ▼
[roads_dataset_cleaned.csv (20,000 × 16)]
        │
        ▼
[2. EDA & ML Pipeline — code.ipynb]
   • Date decomposition (month, day) + One-Hot Encoding (drop_first=True)
   • Exclude accident_severity (leakage) from X
   • Train & Compare: Ridge, LinearRegression, GradientBoosting, RandomForest
        │
        ▼
[models/risk_model.joblib] ──▶ [3. Streamlit Prediction UI] ──▶ [Risk Score + Level]
```

### 4.3 Data Flow Diagram (DFD — Level 0 / Level 1)
1. **External Entity (Data Source):** `roads_dataset.csv` provides raw accident records.
2. **Process 1.0 (Audit & Clean):** `clean.ipynb` validates types, removes leakage/redundant columns, and writes `roads_dataset_cleaned.csv`.
3. **Process 2.0 (Feature Engineering & Training):** `code.ipynb` extracts `month`/`day`, encodes categoricals, splits `80/20` train/test, trains 4 models, and saves `models/risk_model.joblib`.
4. **Process 3.0 (Inference):** User inputs road/weather conditions → Model outputs predicted `risk_score`.

### 4.4 Data Schema (`roads_dataset_cleaned.csv` — 16 Columns)
| Column | Type | Role | Description |
| :--- | :--- | :--- | :--- |
| `date` | `str` (`dd-mm-yyyy`) | Engineered → `month`, `day` | Accident date (`2022-01-01` to `2025-04-15`) |
| `hour` | `int64` (`0–23`) | Feature | Hour of day |
| `day_of_week` | `str` | Feature (One-Hot) | Monday–Sunday |
| `is_weekend` | `int64` (`0/1`) | Feature | Weekend flag |
| `road_type` | `str` | Feature (One-Hot) | `urban`, `rural`, `highway` |
| `lanes` | `int64` (`1–6`) | Feature | Number of road lanes |
| `traffic_signal` | `int64` (`0/1`) | Feature | Signal presence |
| `weather` | `str` | Feature (One-Hot) | `clear`, `rain`, `fog` |
| `visibility` | `str` | Feature (One-Hot) | `low`, `medium`, `high` |
| `temperature` | `int64` (`15–40`) | Feature | Ambient temperature (°C) |
| `traffic_density` | `str` | Feature (One-Hot) | `low`, `medium`, `high` |
| `cause` | `str` | Feature (One-Hot) | `distraction`, `overspeeding`, `weather`, `drunk driving`, `poor road` |
| `vehicles_involved` | `int64` (`1–5`) | Feature | Vehicles involved |
| `is_peak_hour` | `int64` (`0/1`) | Feature | Peak-hour flag (`8–10`, `17–19`) |
| `accident_severity` | `str` | Excluded from `X` | `minor`, `major`, `fatal` (EDA only; excluded to prevent leakage) |
| **`risk_score`** | **`float64` (`0.10–1.00`)** | **Target (`y`)** | **Predicted road risk score** |

---

## 5. Technical Documentation (Model Results)

Trained on `16,000` rows and evaluated on `4,000` held-out test rows (`test_size=0.2, random_state=42`):

| Model | Train $R^2$ | Test $R^2$ | MAE | RMSE | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Ridge Regression (`alpha=1.0`)** | **0.8925** | **0.8898** | **0.0514** | **0.0715** | Best generalization; zero overfitting |
| **Linear Regression** | 0.8925 | 0.8898 | 0.0514 | 0.0715 | Matches Ridge on encoded features |
| **Gradient Boosting Regressor** | 0.8939 | 0.8894 | 0.0514 | 0.0717 | Strong non-linear ensemble |
| **Random Forest (`max_depth=12, min_samples_leaf=5`)** | 0.9267 | 0.8859 | 0.0525 | 0.0728 | Tuned from untuned Train $R^2=0.9836$ |

**Top Feature Importances (Random Forest):** `visibility_low` (`0.4839`), `is_peak_hour` (`0.1827`), `traffic_density_medium` (`0.1209`), `traffic_density_low` (`0.0512`).

---

## 6. Testing & Quality Assurance

### 6.1 Test Cases
| Test ID | Scope | Test Scenario | Expected Outcome | Status |
| :--- | :--- | :--- | :--- | :---: |
| **TC-01** | Data Cleaning | Run `clean.ipynb` end-to-end on `roads_dataset.csv` | Outputs `roads_dataset_cleaned.csv` with `(20000, 16)`, `0` nulls, `0` duplicates | **Pass** |
| **TC-02** | Outlier Audit | Run IQR check on numeric columns excluding binary flags | `0` false-positive outliers on `is_peak_hour` | **Pass** |
| **TC-03** | Leakage Guard | Verify `accident_severity` & `casualties` are absent from `X.columns` | Neither column present in `X` | **Pass** |
| **TC-04** | Model Training | Run `code.ipynb` end-to-end | All 4 models fit cleanly; Test $R^2 \approx 0.89$ | **Pass** |
| **TC-05** | Serialization | Load `models/risk_model.joblib` and predict on sample input | Returns float score in `[0.0, 1.0]` | **Pass** |

### 6.2 Bug Reports (Identified & Resolved)
| Bug ID | Issue Description | Root Cause | Resolution |
| :--- | :--- | :--- | :--- |
| **BUG-01** | `clean.ipynb` reported `4,948` outliers in `is_peak_hour` | IQR applied to binary `0/1` flag (`Q1=Q3=0`) | Excluded `is_weekend`, `traffic_signal`, `is_peak_hour` from IQR check |
| **BUG-02** | `NameError: name 'df_encoded' is not defined` in `code.ipynb` | Leftover cells referencing deleted `df_encoded` variable | Removed redundant Cells 14–15; unified pipeline starting at clean `X, y` split |
| **BUG-03** | Potential Data Leakage from `accident_severity` & `casualties` | Post-accident outcomes correlated with `risk_score` | Dropped `casualties` in `clean.ipynb` and excluded `accident_severity` from `X` in `code.ipynb` |

---

## 7. User Manual
1. **Install dependencies:** `pip install pandas numpy scikit-learn matplotlib seaborn joblib streamlit`
2. **Run Data Cleaning (optional if CSV already exists):** Open `clean.ipynb` and click **Run All** to generate `roads_dataset_cleaned.csv`.
3. **Run Modeling & Export:** Open `code.ipynb` and click **Run All** to generate EDA plots, evaluation metrics, and `models/risk_model.joblib`.
4. **Launch Prediction App (if `app.py` is present):** Run `streamlit run app.py`, select weather, visibility, traffic density, road type, and time, then click **Predict Road Risk Score**.
