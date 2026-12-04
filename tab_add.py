# OWNER: Person 1
# Tab 1: paste chats -> AI extracts orders -> check/fix -> save
from datetime import date as date_cls

import pandas as pd
import streamlit as st

from ai_extract import extract_orders
from db import save_order


def _prepare_editor_df(draft):
    """Build the editor DataFrame: friendly warning text, a real date for the
    picker, and a checkbox-friendly boolean for paid."""
    rows = []
    for order in draft:
        rows.append({
            "⚠️": "Needs checking - fix before saving" if order["needs_check"] else "",
            "Customer": order["customer_name"],
            "Item": order["item"],
            "Qty": order["quantity"],
            "Pickup date": _to_date(order["pickup_date"]),
            "Price (RM)": order["unit_price"],
            "Paid": bool(order["paid"]),
            "Done": bool(order["done"]),
        })
    return pd.DataFrame(rows)


def _to_date(value):
    if isinstance(value, date_cls):
        return value
    try:
        return date_cls.fromisoformat(str(value))
    except ValueError:
        return date_cls.today()


def _row_to_order(row):
    """Editor row -> database dict: no warning column, date as YYYY-MM-DD."""
    return {
        "customer_name": row["Customer"],
        "item": row["Item"],
        "quantity": int(row["Qty"]),
        "pickup_date": row["Pickup date"].strftime("%Y-%m-%d"),
        "unit_price": float(row["Price (RM)"]),
        "paid": bool(row["Paid"]),
        "done": bool(row["Done"]),
    }


# The warning column sits FIRST in the editor as a narrow, non-editable flag.
WARNING_COLUMN = "⚠️"


def show_add_tab():
    chat_text = st.text_area("Paste WhatsApp messages here", height=200,
                             key="chat_input")

    if st.button("Extract orders"):
        try:
            st.session_state["draft"] = extract_orders(chat_text)
            # New editor key each extraction so the editor starts fresh
            st.session_state["editor_key"] = (
                st.session_state.get("editor_key", 0) + 1)
            if not st.session_state["draft"]:
                st.info("No orders found in those messages.")
        except Exception as exc:
            st.session_state["draft"] = []
            st.error(f"Could not reach the ILMU model. Check your internet "
                     f"connection and ILMU_API_KEY. ({exc})")

    draft = st.session_state.get("draft", [])
    if len(draft) > 0:
        st.write("Check and fix any mistakes, then save. Rows with a warning "
                 "need your attention (missing date or item not on the menu).")
        edited = st.data_editor(
            _prepare_editor_df(draft),
            key=f"editor_{st.session_state.get('editor_key', 0)}",
            num_rows="dynamic",
            disabled=[WARNING_COLUMN],
            column_config={
                WARNING_COLUMN: st.column_config.TextColumn(
                    "⚠️", width="small", help="AI flagged this row"),
                "Pickup date": st.column_config.DateColumn(
                    "Pickup date", format="YYYY-MM-DD"),
                "Paid": st.column_config.CheckboxColumn("Paid"),
                "Done": st.column_config.CheckboxColumn("Done"),
            },
        )

        if st.button("Save orders"):
            total = len(edited)
            corrected = 0
            saved = 0
            errors = 0
            for row in edited.to_dict("records"):
                if row.get(WARNING_COLUMN):
                    corrected += 1
                try:
                    save_order(_row_to_order(row))
                    saved += 1
                except Exception as exc:
                    errors += 1
                    st.error(f"Could not save the order for "
                             f"\"{row.get('Customer', '?')}\" to the database. "
                             f"Check SUPABASE_URL and SUPABASE_KEY. ({exc})")
            if saved > 0 and errors == 0:
                st.success(f"Saved {saved} orders. You corrected {corrected} "
                           f"of the AI's {total} rows.")
                st.session_state["draft"] = []
                st.session_state["chat_input"] = ""
            elif errors > 0:
                st.warning(f"{saved} of {total} orders saved. Fix the errors "
                           f"above and click Save orders again.")
