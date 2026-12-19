from pathlib import Path
import pandas as pd
def read_clean(folder,name):
    path=Path(folder)/f"{name}_cleaned.csv"
    if not path.exists(): raise FileNotFoundError(path)
    return pd.read_csv(path,keep_default_na=False)
def integrate_datasets(processed_dir="data/processed"):
    names=["customers","policies","claims","hospitals","treatments","premium_payments","claim_status","policy_renewals"]
    d={n:read_clean(processed_dir,n) for n in names}
    s=d["claim_status"].copy()
    if not s.empty:
        s["_date"]=pd.to_datetime(s.status_date,errors="coerce")
        s=s.sort_values(["_date","claim_status_id"]).drop_duplicates("claim_id",keep="last").drop(columns="_date")
    c=d["claims"].merge(d["customers"],on="customer_id",how="left",suffixes=("","_customer"))
    c=c.merge(d["policies"],on=["policy_id","customer_id"],how="left",suffixes=("","_policy"))
    c=c.merge(d["hospitals"],on="hospital_id",how="left",suffixes=("","_hospital"))
    c=c.merge(d["treatments"],on="treatment_id",how="left",suffixes=("","_treatment"))
    c=c.merge(s,on="claim_id",how="left",suffixes=("","_status"))
    if c.claim_id.duplicated().any(): raise AssertionError("Claim integration multiplied rows")
    pay=d["premium_payments"].copy()
    pay["_amount"]=pd.to_numeric(pay.premium_amount,errors="coerce").where(pay.payment_status.str.lower().isin({"success","successful","paid","collected"}),0)
    ps=pay.groupby("policy_id").agg(total_premium_paid=("_amount","sum"),payment_count=("payment_id","count")).reset_index()
    rn=d["policy_renewals"].sort_values("renewal_date").groupby("policy_id").agg(latest_renewal_status=("renewal_status","last"),renewal_count=("renewal_id","count"),latest_renewal_date=("renewal_date","last")).reset_index()
    p=d["policies"].merge(d["customers"],on="customer_id",how="left",suffixes=("","_customer")).merge(ps,on="policy_id",how="left").merge(rn,on="policy_id",how="left")
    p[["total_premium_paid","payment_count","renewal_count"]]=p[["total_premium_paid","payment_count","renewal_count"]].fillna(0)
    if p.policy_id.duplicated().any(): raise AssertionError("Policy integration multiplied rows")
    Path(processed_dir).mkdir(parents=True,exist_ok=True); c.to_csv(Path(processed_dir)/"integrated_claims.csv",index=False); p.to_csv(Path(processed_dir)/"integrated_policies.csv",index=False)
    return {"claims":len(c),"policies":len(p)}
