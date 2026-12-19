import pandas as pd
from src.ingestion.validate_dataset import validate_dataframe
def test_missing_columns_are_reported():
    result=validate_dataframe(pd.DataFrame({"claim_id":["CL1"]}),"claims")
    assert not result["valid_schema"] and "claim_amount" in result["missing_columns"]
