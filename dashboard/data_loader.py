from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def load_csv(path):
    f=ROOT/path
    if not f.exists(): return pd.DataFrame()
    try: return pd.read_csv(f,keep_default_na=False)
    except Exception: return pd.DataFrame()
def claims(): return load_csv("data/processed/integrated_claims.csv")
def policies(): return load_csv("data/processed/integrated_policies.csv")
def report(name): return load_csv(f"reports/{name}.csv")
