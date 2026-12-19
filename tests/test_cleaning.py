import pandas as pd
from src.cleaning.clean_dataset import clean_dataframe
def test_cleaning_splits_invalid_and_duplicate_customers():
    df=pd.DataFrame([{"customer_id":"C1","customer_name":" Alice ","age":"30","gender":"F","city":"X","region":"N"},{"customer_id":"C2","customer_name":"Bob","age":"999","gender":"M","city":"Y","region":"S"},{"customer_id":"C1","customer_name":"Dup","age":"40","gender":"F","city":"X","region":"N"}])
    good,bad=clean_dataframe(df,"customers")
    assert len(good)==1 and len(bad)==2 and good.iloc[0].customer_name=="Alice"
