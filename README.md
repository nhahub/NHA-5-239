# Road Risk Studio - Smart City Graduation Project

DEPI, AI & Data Science. A local Streamlit dashboard for 20,000 historical accident records and conditional road-risk scenarios.

The model estimates the supplied risk_score, not accident probability. Data provenance and target generation need confirmation. Cause and vehicles_involved are scenario assumptions; their pre-accident availability is not established.

## Run locally

The delivered environment was tested on Windows with Python 3.15.2 and scikit-learn 1.9.1. Exact package versions are pinned in requirements.txt; other environments need compatibility checks.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the printed local URL, normally http://localhost:8501. Run from the project directory for the theme. No credentials or external services are needed. Overview filters records and exports CSV; Scenario lab submits conditions and exports JSON; Model & data explains metrics and limits.

## Verify and reproduce

```powershell
python -m unittest discover -s tests -v
python scripts/evaluate_project.py
```

Evaluation runs the original 20 cleaning and 26 modeling code cells in a temporary directory, checks the reproduced CSV, all-record feature encoding and saved Ridge predictions, then exports measured metrics/charts. It does not overwrite original data, notebooks or trained weights. To deliberately retrain/export, run all cells in clean.ipynb followed by code.ipynb from the project directory using Jupyter.

| Model | Train R2 | Test R2 | MAE | RMSE |
|---|---:|---:|---:|---:|
| Ridge Regression | 0.8925 | 0.8898 | 0.0514 | 0.0715 |
| Linear Regression | 0.8925 | 0.8898 | 0.0514 | 0.0715 |
| Gradient Boosting | 0.8939 | 0.8894 | 0.0514 | 0.0717 |
| Random Forest (tuned) | 0.9267 | 0.8859 | 0.0525 | 0.0728 |

Development evaluation: random 80/20 split, seed 42, also used for model selection. This does not establish future-date/new-city performance. Display bands: Low <0.35, Medium 0.35 to <0.65, High >=0.65.

## Project map

- app.py / road_risk.py / .streamlit: UI, artifact validation, filtering/inference and theme.
- clean.ipynb / code.ipynb: original cleaning, EDA, modeling/export.
- roads_dataset.csv / roads_dataset_cleaned.csv: raw and cleaned data.
- models/risk_model.joblib: trusted Ridge estimator and 27-feature schema.
- docs/: proposal, requirements, design/UML/DFD, dictionary, plan, UX, tests, QA, manual and release checklist.
- tests/ / scripts/: behavioral QA, reproducibility, document/diagram builders and packaging.
- presentation/: PDF/editable slides, infographic and speaker/demo script.
- outputs/: measured metrics, notebook evidence, logs and chart data.

The unexecuted Road_Safety_Intelligence_System.ipynb is an alternative severity experiment with different path/schema expectations; it is outside this verified app. Final_Project.rar is an older incomplete archive. Use the new ZIP from scripts/package_delivery.py.

## Team

- Ahmed Harby - Project Team Leader & Data Engineering Lead
- Abdelrahman Emad-Eldien - Data Preparation & Preprocessing Engineer
- Sama Ahmed - EDA & Machine Learning Engineer
- Basmala - ML Evaluation & Modeling Engineer
- Ziad Medhat - UI/UX, Dashboard & Presentation Lead
- Mahdy Diab - System Analysis, QA Testing & Documentation Lead

Start handover at docs/Role_Deliverables.md and docs/Release_Checklist.md. Human UAT, lecturer acceptance, data-provenance confirmation and official Skills Dynamix organization-repository upload remain explicit team steps. No public deployment or upload is implied by local QA.
