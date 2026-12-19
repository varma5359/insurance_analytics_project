from pathlib import Path
import pandas as pd
from config.dataset_schemas import DATASET_SCHEMAS,DATE_COLUMNS,NUMERIC_COLUMNS
from config.business_rules import NON_NEGATIVE,VALID_AGE_MIN,VALID_AGE_MAX

def clean_dataframe(df,dataset_name):
    if dataset_name not in DATASET_SCHEMAS: raise ValueError(f"Unknown dataset: {dataset_name}")
    schema=DATASET_SCHEMAS[dataset_name]; missing=[c for c in schema["required"] if c not in df]
    if missing: raise ValueError(f"{dataset_name}: missing columns {missing}")
    out=df.copy()
    for col in out.select_dtypes(include=["object","string"]).columns:
        out[col]=out[col].astype("string").str.strip().replace("",pd.NA)
    for col in NUMERIC_COLUMNS.get(dataset_name,[]): out[col]=pd.to_numeric(out[col],errors="coerce")
    for col in DATE_COLUMNS.get(dataset_name,[]): out[col]=pd.to_datetime(out[col],errors="coerce")
    reasons=pd.Series("",index=out.index,dtype="string")
    def mark(mask,reason):
        idx=mask.fillna(False); reasons.loc[idx]=reasons.loc[idx].map(lambda x:f"{x};{reason}" if x else reason)
    pk=schema["primary_key"]; mandatory=[pk]
    if dataset_name in {"policies","claims","premium_payments","claim_status","policy_renewals"}:
        mandatory += [c for c in schema["required"] if c.endswith("_id") and c!=pk]
    for col in mandatory: mark(out[col].isna(),f"missing_{col}")
    mark(out[pk].duplicated(keep="first"),f"duplicate_{pk}")
    for col in NON_NEGATIVE.get(dataset_name,[]):
        mark(out[col].isna(),f"invalid_{col}"); mark(out[col]<0,f"negative_{col}")
    if dataset_name=="customers": mark(out.age.isna()|~out.age.between(VALID_AGE_MIN,VALID_AGE_MAX),"invalid_age")
    for col in DATE_COLUMNS.get(dataset_name,[]):
        if col in {"claim_date","start_date","payment_date","status_date","renewal_date"}: mark(out[col].isna(),f"invalid_{col}")
    out["_reject_reason"]=reasons; rejected=out[reasons.ne("")].copy(); accepted=out[reasons.eq("")].drop(columns="_reject_reason").copy()
    for col in DATE_COLUMNS.get(dataset_name,[]):
        accepted[col]=accepted[col].dt.strftime("%Y-%m-%d"); rejected[col]=rejected[col].dt.strftime("%Y-%m-%d")
    return accepted.reset_index(drop=True),rejected.reset_index(drop=True)

def clean_dataset(file_path,dataset_name,processed_dir="data/processed",rejected_dir="data/rejected"):
    good,bad=clean_dataframe(pd.read_csv(file_path,dtype=str,keep_default_na=False),dataset_name)
    Path(processed_dir).mkdir(parents=True,exist_ok=True); Path(rejected_dir).mkdir(parents=True,exist_ok=True)
    good.to_csv(Path(processed_dir)/f"{dataset_name}_cleaned.csv",index=False); bad.to_csv(Path(rejected_dir)/f"{dataset_name}_rejected.csv",index=False)
    return {"dataset":dataset_name,"accepted":len(good),"rejected":len(bad)}
