from pathlib import Path
import pandas as pd
from config.dataset_schemas import DATASET_SCHEMAS,NUMERIC_COLUMNS
from config.business_rules import NON_NEGATIVE,VALID_AGE_MIN,VALID_AGE_MAX

def validate_dataframe(df,dataset_name):
    if dataset_name not in DATASET_SCHEMAS: raise ValueError(f"Unknown dataset: {dataset_name}")
    schema=DATASET_SCHEMAS[dataset_name]; missing=[c for c in schema["required"] if c not in df]
    pk=schema["primary_key"]; duplicates=int(df[pk].duplicated(keep=False).sum()) if pk in df else 0
    missing_values={c:int(df[c].isna().sum()+df[c].astype(str).str.strip().eq("").sum()) for c in schema["required"] if c in df}
    issues=[]
    if missing: issues.append({"type":"missing_columns","columns":missing})
    if duplicates: issues.append({"type":"duplicate_primary_key","column":pk,"count":duplicates})
    for col in NON_NEGATIVE.get(dataset_name,[]):
        if col in df and (pd.to_numeric(df[col],errors="coerce")<0).any(): issues.append({"type":"negative_value","column":col})
    if dataset_name=="customers" and "age" in df:
        age=pd.to_numeric(df.age,errors="coerce")
        if (~age.between(VALID_AGE_MIN,VALID_AGE_MAX)).any(): issues.append({"type":"invalid_age"})
    return {"dataset":dataset_name,"rows":len(df),"columns":len(df.columns),"missing_columns":missing,"missing_values":missing_values,"duplicate_primary_key_rows":duplicates,"issues":issues,"valid_schema":not missing}

def validate_dataset(file_path,dataset_name):
    path=Path(file_path)
    if not path.exists(): raise FileNotFoundError(path)
    result=validate_dataframe(pd.read_csv(path,dtype=str,keep_default_na=False),dataset_name); print(result); return result
