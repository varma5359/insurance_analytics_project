from pathlib import Path
from config.dataset_schemas import DATASET_SCHEMAS
from src.cleaning.clean_dataset import clean_dataset
def run_cleaning_pipeline(file_path,dataset_name): return clean_dataset(file_path,dataset_name)
def run_all_cleaning(raw_dir="data/raw"):
    results=[]
    for name in DATASET_SCHEMAS:
        path=Path(raw_dir)/f"{name}.csv"
        if not path.exists(): raise FileNotFoundError(f"Required source file missing: {path}")
        results.append(run_cleaning_pipeline(path,name))
    return results
