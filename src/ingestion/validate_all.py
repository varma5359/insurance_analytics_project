from pathlib import Path
import pandas as pd
from config.dataset_schemas import DATASET_SCHEMAS
from .validate_dataset import validate_dataframe

def validate_all(raw_dir="data/raw"):
    results=[]
    for name in DATASET_SCHEMAS:
        path=Path(raw_dir)/f"{name}.csv"
        results.append({"dataset":name,"error":f"Missing file: {path}"} if not path.exists() else validate_dataframe(pd.read_csv(path,dtype=str,keep_default_na=False),name))
    for result in results: print(result)
    return results
if __name__=="__main__": validate_all()
