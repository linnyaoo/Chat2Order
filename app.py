# OWNER: Person 3 (keep this file tiny - the real work is in the tab files)
# Run with:  streamlit run app.py
import streamlit as st

from dashboard import show_dashboard
from db import get_orders
from tab_add import show_add_tab
from tab_orders import show_orders_tab

SHOP_NAME = "My Shop Name"  # TODO: change to your seller's real shop name

st.set_page_config(page_title="Order Assistant")
st.title(SHOP_NAME + " - Order Assistant")

tab1, tab2, tab3 = st.tabs(["Add orders", "Order list", "Dashboard"])

with tab1:
    show_add_tab()

with tab2:
    show_orders_tab(SHOP_NAME)

with tab3:
    show_dashboard(get_orders())
