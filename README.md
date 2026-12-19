# Insurance Claims & Business Performance Analytics Platform

A function-based Python and Streamlit analytics platform for health-insurance claims, policies, hospitals, customers, premium collections, rejections, settlement turnaround, renewals, and rule-based claim-review indicators.

## Scope

Complete CSV workflow: ingest and validate eight source datasets; clean and preprocess while preserving rejected records; integrate claim and policy master datasets using safe pre-aggregated left joins; generate ten business reports; and explore KPIs and records in a multi-page Streamlit dashboard.

**Privacy:** Use synthetic, anonymized, or otherwise authorized data only. Never commit real customer, policy, payment, medical, or claim records. Runtime data and reports are excluded from Git.

## Technology

Python 3.10+, Pandas, NumPy, Streamlit, Plotly, pytest. CSV storage. No database, machine learning, or fraud model is required.

## Source datasets

Place these exact files in data/raw/:

| File | Primary key | Required columns |
|---|---|---|
| customers.csv | customer_id | customer_id, customer_name, age, gender, city, region |
| policies.csv | policy_id | policy_id, customer_id, policy_type, start_date, end_date, sum_insured, annual_premium, policy_status |
| claims.csv | claim_id | claim_id, customer_id, policy_id, hospital_id, treatment_id, claim_amount, claim_date |
| hospitals.csv | hospital_id | hospital_id, hospital_name, city, region, network_status |
| treatments.csv | treatment_id | treatment_id, treatment_name, treatment_category |
| premium_payments.csv | payment_id | payment_id, policy_id, payment_date, premium_amount, payment_status |
| claim_status.csv | claim_status_id | claim_status_id, claim_id, status, status_date, rejection_reason, settlement_date |
| policy_renewals.csv | renewal_id | renewal_id, policy_id, renewal_date, renewal_status |

Keep identifiers as strings (C001, P001, CL001) and use consistent keys across files.

## Setup on Windows

    git clone https://github.com/varma5359/insurance_analytics_project.git
    cd insurance_analytics_project
    python -m venv env
    env\Scripts\activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt

Copy the eight CSV files into data/raw/. For a disposable local demonstration, generate synthetic records instead:\n\n    python generate_demo_data.py\n\nThe generator writes five synthetic rows per dataset; it does not represent real policyholders or insurance activity.

## Run the complete workflow

    python run_pipeline.py

Or run individual stages:

    python -m src.ingestion.validate_all
    python -c "from pipelines.cleaning_pipeline import run_all_cleaning; run_all_cleaning()"
    python -c "from pipelines.integration_pipeline import run_integration_pipeline; run_integration_pipeline()"
    python -c "from pipelines.analytics_pipeline import run_analytics_pipeline; run_analytics_pipeline()"

Outputs: accepted data in data/processed/*_cleaned.csv; rejected rows in data/rejected/*_rejected.csv; integrated_claims.csv and integrated_policies.csv in data/processed/; ten reports in reports/.

## Run the dashboard

    streamlit run app.py

Open http://localhost:8501. Pages: Executive Dashboard, Claims Analytics, Hospital Analytics, Customer Analytics, Policy Analytics, Premium Analytics, Rejection Analytics, Settlement Analytics, Renewal Analytics, Regional Analytics, and Admin Upload.

Admin Upload previews and validates CSVs and can run processing after explicit confirmation. Uploads are local to the running app; this is not a multi-user production ingestion service.

## Pipeline design

    8 raw CSV files
      -> ingestion/schema and business-rule validation
      -> cleaning, normalization, deduplication, accepted/rejected split
      -> 8 cleaned CSV files
      -> integration (one row per claim / policy)
      -> integrated_claims.csv + integrated_policies.csv
      -> 10 analytics reports
      -> Streamlit dashboard

Status, payment, and renewal histories are aggregated before joining so one-to-many relationships do not multiply master rows. Left joins preserve base claims and policies.

## Business definitions and caveats

- Rejection rate = rejected claims / claims in the selected analysis population × 100. Interpret status definitions and time window.
- Settlement turnaround = settlement date − claim date in days; only valid settled records are included.
- Premium collection ratio compares successful recorded payments with annual premium values. It is indicative, not a period-based accounting reconciliation, and may exceed 100%.
- Renewal summaries describe available history; formal retention requires explicit eligibility windows.
- Suspicious-claim flags are illustrative rules (large amount, high sum-insured utilization, repeated same-customer/hospital/date). A flag is not proof of fraud and requires human review.

## Weekly refresh

Keep unchanged copies of incoming files, validate schemas, replace or append source data using a documented deduplication strategy, run all pipeline stages, and review rejected rows and report changes. This is a full local refresh; it does not implement incremental loads, automated scheduling, versioned raw archives, or cross-week deduplication.

## Tests

    pytest -q

## Limitations

CSV-based local storage; no authentication or role-based access; no transactional database; no production audit trail; no certified claims adjudication; no ML fraud detection. Do not expose sensitive operational data through an unsecured Streamlit deployment.

## License

No license is specified. Add a license before permitting reuse or redistribution.
