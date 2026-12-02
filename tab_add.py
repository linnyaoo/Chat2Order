# OWNER: Person 1
# Tab 1: paste chats -> AI extracts orders -> check/fix -> save
import pandas as pd
import streamlit as st

from ai_extract import extract_orders
from db import save_order


def show_add_tab():
    chat_text = st.text_area("Paste WhatsApp messages here", height=200)

    if st.button("Extract orders"):
        st.session_state["draft"] = extract_orders(chat_text)

    draft = st.session_state.get("draft", [])
    if len(draft) > 0:
        st.write("Check and fix any mistakes, then save. Add the price too.")
        edited = st.data_editor(pd.DataFrame(draft), num_rows="dynamic")

        if st.button("Save orders"):
            for order in edited.to_dict("records"):
                save_order(order)
            st.session_state["draft"] = []
            st.success("Saved!")
