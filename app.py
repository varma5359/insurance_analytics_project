import streamlit as st
from dashboard.pages import overview,claims_page,hospital_page,customer_page,policy_page,financial_page,rejection_page,settlement_page,renewal_page,regional_page
from admin.upload import render_admin
st.set_page_config(page_title="Insurance Analytics",page_icon="📊",layout="wide")
st.sidebar.title("Insurance Analytics")
pages={"Executive Dashboard":overview,"Claims Analytics":claims_page,"Hospital Analytics":hospital_page,"Customer Analytics":customer_page,"Policy Analytics":policy_page,"Premium Analytics":financial_page,"Rejection Analytics":rejection_page,"Settlement Analytics":settlement_page,"Renewal Analytics":renewal_page,"Regional Analytics":regional_page,"Admin Upload":render_admin}
choice=st.sidebar.radio("Navigation",list(pages))
st.sidebar.divider(); st.sidebar.caption("CSV analytics • Rule-based review only")
pages[choice]()
