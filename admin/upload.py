import streamlit as st
import pandas as pd
from pathlib import Path
from config.dataset_schemas import DATASET_SCHEMAS
from src.ingestion.validate_dataset import validate_dataframe

def render_admin():
    st.title("Admin Upload & Data Validation")
    st.warning("Use synthetic, anonymized, or otherwise authorized data only.")
    dataset=st.selectbox("Dataset",list(DATASET_SCHEMAS)); uploaded=st.file_uploader("Choose CSV",type=["csv"])
    if uploaded:
        try:
            df=pd.read_csv(uploaded,dtype=str,keep_default_na=False)
            st.subheader("Preview"); st.dataframe(df.head(25),use_container_width=True)
            result=validate_dataframe(df,dataset)
            a,b,c=st.columns(3); a.metric("Rows",result["rows"]); b.metric("Columns",result["columns"]); c.metric("Duplicate key rows",result["duplicate_primary_key_rows"])
            st.json(result)
            if st.button("Save source and run full pipeline",type="primary"):
                Path("data/raw").mkdir(parents=True,exist_ok=True); uploaded.seek(0)
                (Path("data/raw")/f"{dataset}.csv").write_bytes(uploaded.getvalue())
                from run_pipeline import main
                try: main(); st.success("Pipeline completed. Refresh the dashboard.")
                except Exception as exc: st.error(f"Pipeline failed: {exc}")
        except Exception as exc: st.error(f"CSV validation failed: {exc}")
    st.caption("Local-only upload; no authentication, upload history, or versioned archive is provided.")
