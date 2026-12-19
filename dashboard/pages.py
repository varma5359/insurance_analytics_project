import streamlit as st
import pandas as pd
import plotly.express as px
from .data_loader import claims,policies,report

def show_table(df):
    if df.empty: st.info("No data available. Add the eight source CSV files and run the pipeline.")
    else:
        st.caption(f"{len(df):,} records"); st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Download CSV",df.to_csv(index=False).encode("utf-8"),"data_export.csv","text/csv")
def chart(df,x,y,title):
    if not df.empty and x in df and y in df: st.plotly_chart(px.bar(df,x=x,y=y,title=title),use_container_width=True)
def overview():
    st.title("Executive Dashboard"); c=claims(); p=policies()
    if c.empty and p.empty: st.info("Run the pipeline to populate KPIs."); return
    a,b,d,e=st.columns(4)
    a.metric("Claims received",f"{c.claim_id.nunique():,}" if "claim_id" in c else "0")
    b.metric("Claim amount",f"₹{pd.to_numeric(c.get('claim_amount',pd.Series(dtype=float)),errors='coerce').sum():,.0f}")
    d.metric("Policies",f"{p.policy_id.nunique():,}" if "policy_id" in p else "0")
    e.metric("Premium collected",f"₹{pd.to_numeric(p.get('total_premium_paid',pd.Series(dtype=float)),errors='coerce').sum():,.0f}")
    t=report("trend_analysis"); chart(t,"month","claim_count","Monthly claim volume")
    st.subheader("Regional performance"); show_table(report("regional_analysis"))
def claims_page():
    st.title("Claims Analytics"); df=claims()
    if not df.empty and "region" in df:
        regions=["All"]+sorted(df.region.astype(str).unique()); r=st.selectbox("Region",regions)
        if r!="All": df=df[df.region.astype(str)==r]
    if not df.empty and "claim_date" in df:
        dates=pd.to_datetime(df.claim_date,errors="coerce").dropna()
        if not dates.empty:
            date_range=st.date_input("Claim date range",(dates.min().date(),dates.max().date()))
            if isinstance(date_range,tuple) and len(date_range)==2:
                d=pd.to_datetime(df.claim_date,errors="coerce").dt.date
                df=df[(d>=date_range[0])&(d<=date_range[1])]
    show_table(df); st.subheader("Rule-based review queue"); show_table(report("suspicious_claims"))
def hospital_page():
    st.title("Hospital Analytics"); d=report("hospital_analysis"); chart(d,d.columns[0] if len(d.columns) else "","claim_amount","Claims by hospital"); show_table(d)
def customer_page():
    st.title("Customer Analytics"); d=report("customer_analysis"); chart(d,"age_group","claim_count","Claims by age group"); show_table(d)
def policy_page():
    st.title("Policy Analytics"); d=policies()
    if not d.empty:
        for col in ["policy_type","policy_status"]:
            if col in d: chart(d.groupby(col).size().reset_index(name="policies"),col,"policies",f"Policies by {col}")
    show_table(d)
def financial_page():
    st.title("Premium Analytics"); d=report("financial_analysis"); chart(d,d.columns[0] if len(d.columns) else "","collected_premium","Premium collected"); show_table(d)
def rejection_page():
    st.title("Rejection Analytics"); d=report("rejection_analysis"); chart(d,"rejection_reason","rejected_claims","Rejection reasons"); show_table(d)
def settlement_page():
    st.title("Settlement Analytics"); d=report("settlement_analysis"); chart(d,d.columns[0] if len(d.columns) else "","avg_turnaround_days","Settlement turnaround"); show_table(d)
def renewal_page():
    st.title("Renewal Analytics"); d=report("renewal_analysis"); chart(d,"latest_renewal_status","policy_count","Renewal status"); show_table(d)
def regional_page():
    st.title("Regional Analytics"); d=report("regional_analysis"); chart(d,d.columns[0] if len(d.columns) else "","rejection_rate_pct","Regional rejection rate"); show_table(d)
