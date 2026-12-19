from pathlib import Path
import pandas as pd
from config.business_rules import REJECTED_STATUSES,SETTLED_STATUSES

def generate_reports(processed_dir="data/processed",reports_dir="reports"):
    p=Path(processed_dir); out=Path(reports_dir); out.mkdir(parents=True,exist_ok=True)
    cp,pp=p/"integrated_claims.csv",p/"integrated_policies.csv"
    if not cp.exists() or not pp.exists(): raise FileNotFoundError("Run integration before analytics.")
    c=pd.read_csv(cp,keep_default_na=False); pol=pd.read_csv(pp,keep_default_na=False)
    c["amount"]=pd.to_numeric(c.claim_amount,errors="coerce").fillna(0)
    c["date"]=pd.to_datetime(c.claim_date,errors="coerce")
    c["status_norm"]=c.get("status",pd.Series("",index=c.index)).astype(str).str.lower()
    c["rejected"]=c.status_norm.isin(REJECTED_STATUSES)
    def save(df,name): df.to_csv(out/f"{name}.csv",index=False)
    hospital="hospital_name" if "hospital_name" in c else "hospital_id"
    treatment="treatment_name" if "treatment_name" in c else "treatment_id"
    region="region" if "region" in c else "city"
    save(c.groupby(hospital,dropna=False).agg(claim_count=("claim_id","nunique"),claim_amount=("amount","sum")).reset_index().sort_values("claim_amount",ascending=False),"hospital_analysis")
    save(c.groupby(treatment,dropna=False).agg(claim_count=("claim_id","nunique"),claim_amount=("amount","sum")).reset_index().sort_values("claim_amount",ascending=False),"treatment_analysis")
    reg=c.groupby(region,dropna=False).agg(claim_count=("claim_id","nunique"),rejected_claims=("rejected","sum"),claim_amount=("amount","sum")).reset_index()
    reg["rejection_rate_pct"]=reg.rejected_claims.div(reg.claim_count.replace(0,pd.NA)).mul(100).fillna(0); save(reg,"regional_analysis")
    c["age_num"]=pd.to_numeric(c.get("age"),errors="coerce")
    c["age_group"]=pd.cut(c.age_num,bins=[-1,17,30,45,60,120],labels=["0-17","18-30","31-45","46-60","60+"])
    save(c.groupby("age_group",observed=False).agg(claim_count=("claim_id","nunique"),claim_amount=("amount","sum")).reset_index(),"customer_analysis")
    save(c[c.rejected].groupby("rejection_reason",dropna=False).agg(rejected_claims=("claim_id","nunique"),claim_amount=("amount","sum")).reset_index().sort_values("rejected_claims",ascending=False),"rejection_analysis")
    c["settlement"]=pd.to_datetime(c.get("settlement_date"),errors="coerce"); c["turnaround_days"]=(c.settlement-c.date).dt.days
    st=c[c.turnaround_days.ge(0)]
    save(st.groupby(region).agg(settled_claims=("claim_id","nunique"),avg_turnaround_days=("turnaround_days","mean"),median_turnaround_days=("turnaround_days","median")).reset_index(),"settlement_analysis")
    pol["annual"]=pd.to_numeric(pol.annual_premium,errors="coerce").fillna(0); pol["collected"]=pd.to_numeric(pol.total_premium_paid,errors="coerce").fillna(0)
    fin=pol.groupby("region" if "region" in pol else "policy_type").agg(annual_premium=("annual","sum"),collected_premium=("collected","sum")).reset_index()
    fin["collection_ratio_pct"]=fin.collected_premium.div(fin.annual_premium.replace(0,pd.NA)).mul(100).fillna(0); save(fin,"financial_analysis")
    renew=pol.groupby("latest_renewal_status",dropna=False).agg(policy_count=("policy_id","nunique"),renewal_count=("renewal_count","sum")).reset_index() if "latest_renewal_status" in pol else pd.DataFrame(columns=["latest_renewal_status","policy_count","renewal_count"])
    save(renew,"renewal_analysis")
    trend=c[c.date.notna()].assign(month=lambda x:x.date.dt.to_period("M").astype(str)).groupby("month").agg(claim_count=("claim_id","nunique"),claim_amount=("amount","sum")).reset_index(); save(trend,"trend_analysis")
    c["sum_insured_num"]=pd.to_numeric(c.get("sum_insured"),errors="coerce")
    c["utilization_pct"]=c.amount.div(c.sum_insured_num.replace(0,pd.NA)).mul(100)
    repeated=c.duplicated(["customer_id","hospital_id","claim_date"],keep=False)
    high=c.amount.ge(c.amount.quantile(.95)) if len(c) else pd.Series(False,index=c.index)
    flag=high|c.utilization_pct.ge(80)|repeated
    flagged=c[flag].copy()
    flagged["review_reason"]=["; ".join(reason for reason,ok in [("high_claim_amount",high.loc[i]),("high_sum_insured_utilization",pd.notna(c.loc[i,"utilization_pct"]) and c.loc[i,"utilization_pct"]>=80),("repeated_customer_hospital_date",repeated.loc[i])] if ok) for i in flagged.index]
    save(flagged.drop(columns=["amount","date","status_norm","rejected","age_num","age_group","settlement","turnaround_days","sum_insured_num","utilization_pct"],errors="ignore"),"suspicious_claims")
    return sorted(x.stem for x in out.glob("*.csv"))
