DATASET_SCHEMAS = {
"customers":{"primary_key":"customer_id","required":["customer_id","customer_name","age","gender","city","region"]},
"policies":{"primary_key":"policy_id","required":["policy_id","customer_id","policy_type","start_date","end_date","sum_insured","annual_premium","policy_status"]},
"claims":{"primary_key":"claim_id","required":["claim_id","customer_id","policy_id","hospital_id","treatment_id","claim_amount","claim_date"]},
"hospitals":{"primary_key":"hospital_id","required":["hospital_id","hospital_name","city","region","network_status"]},
"treatments":{"primary_key":"treatment_id","required":["treatment_id","treatment_name","treatment_category"]},
"premium_payments":{"primary_key":"payment_id","required":["payment_id","policy_id","payment_date","premium_amount","payment_status"]},
"claim_status":{"primary_key":"claim_status_id","required":["claim_status_id","claim_id","status","status_date","rejection_reason","settlement_date"]},
"policy_renewals":{"primary_key":"renewal_id","required":["renewal_id","policy_id","renewal_date","renewal_status"]}}
DATE_COLUMNS={"policies":["start_date","end_date"],"claims":["claim_date"],"premium_payments":["payment_date"],"claim_status":["status_date","settlement_date"],"policy_renewals":["renewal_date"]}
NUMERIC_COLUMNS={"customers":["age"],"policies":["sum_insured","annual_premium"],"claims":["claim_amount"],"premium_payments":["premium_amount"]}
