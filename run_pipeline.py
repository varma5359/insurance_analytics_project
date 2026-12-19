from src.ingestion.validate_all import validate_all
from pipelines.cleaning_pipeline import run_all_cleaning
from pipelines.integration_pipeline import run_integration_pipeline
from pipelines.analytics_pipeline import run_analytics_pipeline

def main():
    checks=validate_all()
    errors=[x for x in checks if x.get("error") or not x.get("valid_schema",True)]
    if errors: raise SystemExit(f"Fix input validation issues before processing: {errors}")
    print("Cleaning:",run_all_cleaning())
    print("Integration:",run_integration_pipeline())
    print("Analytics reports:",run_analytics_pipeline())
    print("Pipeline completed.")
if __name__=="__main__": main()
