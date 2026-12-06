# End-to-End Credit Risk & Loan Approval Assessment System

An end-to-end data engineering and machine learning project built with **PostgreSQL 18**, **Python (Scikit-Learn, SQLAlchemy, Pandas, Altair)**, and **Streamlit**. The pipeline profiles and normalizes a 20,000-row financial dataset into a **3NF relational schema**, reduces analytical query latency using **B-Tree, Composite, and Partial Indexes**, extracts domain features via a SQL view, and serves real-time credit risk predictions through a two-page Streamlit web interface.

## Architecture & Workflow

1. **Staging Profiling & 3NF Normalization (`00`–`02`):** Inspects raw staging data (`stg_loan_raw`) and normalizes 20,000 records into four relational tables (`customers`, `financial_profiles`, `credit_histories`, `loan_applications`) with primary/foreign key constraints.
2. **Indexing & Query Optimization (`03`):** Creates targeted B-Tree, Composite, and Partial Indexes on filter and join columns, reducing analytical query execution time from **14.64 ms to 3.26 ms (~4.5x speedup)** verified via `EXPLAIN (ANALYZE, BUFFERS)`.
3. **Analytical Queries & Feature Engineering (`04`–`05`):** Uses CTEs and Window Functions (`DENSE_RANK()`, `NTILE(4)`) for risk segmentation and exposes 38 non-null features (`vw_ml_loan_features`) directly to Python.
4. **ML Pipeline Training (`06`):** Encapsulates preprocessing (`StandardScaler` + `OneHotEncoder`) and model evaluation inside a Scikit-Learn `Pipeline`, saving the selected model as `loan_risk_pipeline.pkl`.
5. **Interactive Web Interface (`app.py`):** Provides a dark-themed two-step Streamlit application (Application Entry Form -> Risk Analysis Report).

## Database Engineering & SQL Optimization (PostgreSQL 18)

- **3NF Relational Schema:** Normalized the flat dataset into `customers` (1:1), `financial_profiles` (1:1), `credit_histories` (1:1), and `loan_applications` (1:N) to eliminate data redundancy and enforce referential integrity.
- **Query Optimization (`03_indexes_and_performance.sql`):** Added **B-Tree**, **Composite** (`application_date, loan_approved`), and **Partial** (`WHERE loan_approved = false`) indexes. Execution plans verified with `EXPLAIN (ANALYZE, BUFFERS)` confirmed a reduction in query latency from **14.64 ms to 3.26 ms**.
- **Feature Engineering View (`vw_ml_loan_features`):** Excludes post-outcome `risk_score` to prevent data leakage and computes financial ratios (`loan_to_income_ratio`, `net_worth_to_loan_ratio`, `monthly_payment_burden`) in SQL.

## Machine Learning Pipeline & Model Evaluation

Due to class imbalance (**76.1%** rejected vs. **23.9%** approved), models were evaluated using an **80/20 stratified split** (`stratify=y`, `random_state=42`) with `class_weight="balanced"`. All preprocessing steps (`StandardScaler` for numerical/binary features, `OneHotEncoder(handle_unknown="ignore")` for categorical features) run inside a single Scikit-Learn `Pipeline`.

| Model | ROC-AUC | Accuracy | Macro F1-Score | Class 1 (Approval) Recall |
| :--- | :---: | :---: | :---: | :---: |
| **Logistic Regression (Selected)** | **0.9944** | **95.47%** | **0.9404** | **96.06%** |
| Random Forest (`n_estimators=200`) | 0.9761 | 92.47% | 0.8999 | 89.23% |

**Model Selection Note:**  
Linear decision boundaries over scaled financial ratios (`total_debt_to_income_ratio`, `interest_rate`, `monthly_income`, `net_worth`, `monthly_payment_burden`) achieved higher discrimination (**0.9944 ROC-AUC**) than Random Forest while preserving direct coefficient interpretability.

## Web Application (`app.py`)

Built with **Streamlit** and **Altair** using a dark UI and a two-step workflow:
1. **Application Entry Screen:** Collects core financial and credit history parameters across wide numeric bounds while populating remaining features from database medians and modes.
2. **Risk Analysis Report Screen:** Displays approval probability, rejection risk, model decision (`ONAY` / `RED`), a horizontal Altair bar chart of the top-10 feature coefficients, and a formatted summary table of submitted inputs.

## Project Structure

```text
financial-loan-risk/
├── 00_staging_data_profiling.sql     # Staging table inspection and raw data quality checks
├── 01_schema_and_tables.sql          # 3NF table definitions and constraints
├── 02_migrate_staging_to_3nf.sql     # Staging to 3NF relational data migration
├── 03_indexes_and_performance.sql    # B-Tree, Composite & Partial Indexes + EXPLAIN ANALYZE
├── 04_analytical_queries.sql         # CTEs, DENSE_RANK(), NTILE(4) segmentation queries
├── 05_ml_feature_view.sql            # vw_ml_loan_features view definition
├── 06_train_model.py                 # Preprocessing, model comparison & .pkl serialization
├── app.py                            # Two-page Streamlit & Altair web application
├── csv_generation.py                 # Synthetic loan dataset generation script
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variable template
└── README.md                         # Project documentation