"""Create deterministic synthetic CSV inputs for local demos and tests only."""
from pathlib import Path
import pandas as pd

def generate(output_dir="data/raw"):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    frames={
    "customers":pd.DataFrame([
        ["C001","Aarav Sharma",29,"M","Hyderabad","South"],["C002","Diya Reddy",46,"F","Bengaluru","South"],["C003","Kabir Mehta",61,"M","Mumbai","West"],["C004","Anaya Iyer",35,"F","Chennai","South"],["C005","Ishaan Das",52,"M","Kolkata","East"]],
        columns=["customer_id","customer_name","age","gender","city","region"]),
    "policies":pd.DataFrame([
        ["P001","C001","Individual","2025-01-01","2026-12-31",500000,18000,"Active"],["P002","C002","Family","2024-04-01","2027-03-31",1000000,32000,"Active"],["P003","C003","Senior","2025-06-01","2026-05-31",700000,28000,"Expired"],["P004","C004","Individual","2025-02-01","2027-01-31",600000,21000,"Active"],["P005","C005","Family","2025-03-01","2026-02-28",800000,26000,"Expired"]],
        columns=["policy_id","customer_id","policy_type","start_date","end_date","sum_insured","annual_premium","policy_status"]),
    "claims":pd.DataFrame([
        ["CL001","C001","P001","H001","T001",45000,"2025-02-12"],["CL002","C002","P002","H002","T002",125000,"2025-03-18"],["CL003","C003","P003","H001","T003",620000,"2025-07-21"],["CL004","C004","P004","H003","T001",78000,"2025-09-03"],["CL005","C005","P005","H002","T004",35000,"2025-10-14"]],
        columns=["claim_id","customer_id","policy_id","hospital_id","treatment_id","claim_amount","claim_date"]),
    "hospitals":pd.DataFrame([["H001","City Care Hospital","Hyderabad","South","Network"],["H002","Metro Health","Bengaluru","South","Network"],["H003","Westside Clinic","Chennai","South","Non-Network"]],columns=["hospital_id","hospital_name","city","region","network_status"]),
    "treatments":pd.DataFrame([["T001","General Surgery","Surgery"],["T002","Cardiac Care","Cardiology"],["T003","Joint Replacement","Orthopedics"],["T004","Diagnostics","Diagnostics"]],columns=["treatment_id","treatment_name","treatment_category"]),
    "premium_payments":pd.DataFrame([["PM001","P001","2025-01-02",18000,"Success"],["PM002","P002","2025-04-01",32000,"Success"],["PM003","P003","2025-06-01",28000,"Failed"],["PM004","P004","2025-02-02",21000,"Paid"],["PM005","P005","2025-03-02",26000,"Success"]],columns=["payment_id","policy_id","payment_date","premium_amount","payment_status"]),
    "claim_status":pd.DataFrame([["CS001","CL001","Settled","2025-02-13","","2025-02-20"],["CS002","CL002","Rejected","2025-03-20","Insufficient documentation",""],["CS003","CL003","Under Review","2025-07-22","",""],["CS004","CL004","Settled","2025-09-04","","2025-09-12"],["CS005","CL005","Rejected","2025-10-16","Policy exclusion",""]],columns=["claim_status_id","claim_id","status","status_date","rejection_reason","settlement_date"]),
    "policy_renewals":pd.DataFrame([["RN001","P001","2025-12-15","Renewed"],["RN002","P002","2025-03-20","Renewed"],["RN003","P003","2026-05-20","Not Renewed"],["RN004","P004","2026-01-10","Renewed"],["RN005","P005","2026-02-10","Not Renewed"]],columns=["renewal_id","policy_id","renewal_date","renewal_status"])
    }
    for name,df in frames.items(): df.to_csv(out/f"{name}.csv",index=False)
    print(f"Created {len(frames)} synthetic datasets in {out.resolve()}")
if __name__=="__main__": generate()
