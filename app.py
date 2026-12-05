# OWNER: Person 3 (keep this file small - the real work is in the tab files)
# Run with:  python -m streamlit run app.py
import streamlit as st

from dashboard import show_dashboard
from db import get_orders, is_logged_in, login, logout
from tab_add import show_add_tab
from tab_orders import show_orders_tab

SHOP_NAME = "Y&Y Food"

st.set_page_config(page_title="Y&Y Food - Order Assistant")


def show_login_page():
    st.title(SHOP_NAME + " - Order Assistant")
    st.subheader("Log in")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")

    if submitted:
        logged_in = False
        try:
            logged_in = login(email, password)
        except Exception:
            logged_in = False

        if logged_in:
            st.rerun()
        else:
            st.error("Wrong email or password. Please try again.")


# Show the login page first. Nothing else is shown until the user logs in.
if not is_logged_in():
    show_login_page()
    st.stop()

st.title(SHOP_NAME + " - Order Assistant")
st.caption("Mon-Fri meal orders: single day, 1 week or 1 month")

if st.sidebar.button("Log out"):
    logout()
    st.rerun()

tab1, tab2, tab3 = st.tabs(["Add orders", "Order list", "Dashboard"])

with tab1:
    show_add_tab()

with tab2:
    show_orders_tab(SHOP_NAME)

with tab3:
    show_dashboard(get_orders())
