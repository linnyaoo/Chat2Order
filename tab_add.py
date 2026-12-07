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
            "⚠️": "Needs checking - missing or weekend date, or item not on the menu"
            if order["needs_check"] else "",
            "Customer": order["customer_name"],
            "Item": order["item"],
            "Qty/day": order["quantity"],
            "Plan": order["plan"],
            "First delivery": _to_date(order["pickup_date"]),
            "Last delivery": _to_date(order["end_date"]),
            "Price (RM)": order["unit_price"],
            "Far area": bool(order["far_area"]),
            "Remark": order.get("remark", ""),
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


def _clean_text(value):
    """Blank cells can come back as None or NaN; turn them into ""."""
    if value is None or value != value:
        return ""
    return str(value).strip()


def _row_to_order(row):
    """Editor row -> database dict: no warning column, date as YYYY-MM-DD."""
    return {
        "customer_name": row["Customer"],
        "item": row["Item"],
        "quantity": int(row["Qty/day"]),
        "plan": row["Plan"],
        "pickup_date": row["First delivery"].strftime("%Y-%m-%d"),
        "end_date": row["Last delivery"].strftime("%Y-%m-%d"),
        "unit_price": float(row["Price (RM)"]),
        "far_area": bool(row["Far area"]),
        "remark": _clean_text(row.get("Remark")),
        "paid": bool(row["Paid"]),
        "done": bool(row["Done"]),
    }


def _is_empty_row(row):
    """True for a row the user added but left blank (all fields empty/0)."""
    return (not str(row.get("Customer") or "").strip()
            and not str(row.get("Item") or "").strip())


# The warning column sits FIRST in the editor as a narrow, non-editable flag.
WARNING_COLUMN = "⚠️"

# Path to the sample messages, relative to where the app is launched.
SAMPLE_FILE = "sample_data/test_chats.txt"


def load_sample():
    """on_click callback: runs before the widgets are drawn, so it is safe to
    set st.session_state["chat_input"] here."""
    try:
        with open(SAMPLE_FILE, encoding="utf-8") as f:
            st.session_state["chat_input"] = f.read()
    except FileNotFoundError:
        st.session_state["sample_file_missing"] = True


def show_add_tab():
    # These flags are set during the previous run (after the widgets existed),
    # so they are handled here at the top, BEFORE any widget is drawn.
    if st.session_state.pop("sample_file_missing", False):
        st.error(f"{SAMPLE_FILE} was not found.")

    if st.session_state.pop("clear_after_save", False):
        st.session_state["draft"] = []
        st.session_state["chat_input"] = ""
        st.session_state["editor_key"] = st.session_state.get("editor_key", 0) + 1

    save_message = st.session_state.pop("save_message", None)
    if save_message:
        st.success(save_message)

    chat_text = st.text_area("Paste WhatsApp messages here", height=200,
                             key="chat_input")

    st.button("Load sample chats", on_click=load_sample)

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
                 "need your attention (missing or weekend date, or item not "
                 "on the menu).")
        edited = st.data_editor(
            _prepare_editor_df(draft),
            key=f"editor_{st.session_state.get('editor_key', 0)}",
            num_rows="dynamic",
            disabled=[WARNING_COLUMN],
            column_config={
                WARNING_COLUMN: st.column_config.TextColumn(
                    "⚠️", width="small", help="AI flagged this row"),
                "Plan": st.column_config.SelectboxColumn(
                    "Plan", options=["single", "week", "month"],
                    help="Y&Y Mon-Fri meal plan"),
                "First delivery": st.column_config.DateColumn(
                    "First delivery", format="YYYY-MM-DD"),
                "Last delivery": st.column_config.DateColumn(
                    "Last delivery", format="YYYY-MM-DD"),
                "Far area": st.column_config.CheckboxColumn(
                    "Far area", help="Customer is 5 km or more away"),
                "Remark": st.column_config.TextColumn(
                    "Remark", help="Allergy, halal / non-halal, no spicy..."),
                "Paid": st.column_config.CheckboxColumn("Paid"),
                "Done": st.column_config.CheckboxColumn("Done"),
            },
        )

        if st.button("Save orders"):
            rows = [row for row in edited.to_dict("records")
                    if not _is_empty_row(row)]
            total = len(rows)
            saved = 0
            try:
                for row in rows:
                    save_order(_row_to_order(row))
                    saved += 1
            except Exception as exc:
                text = str(exc)
                if "connect" in text.lower() or "network" in text.lower() or \
                        "url" in text.lower() or "supabase" in text.lower():
                    st.error(f"Could not save orders: check SUPABASE_URL and "
                             f"SUPABASE_KEY in .env ({exc}). "
                             f"{saved} of {total} orders were saved.")
                else:
                    st.error(f"Could not save orders: the database rejected "
                             f"the data ({exc}). "
                             f"{saved} of {total} orders were saved.")
            else:
                st.session_state["save_message"] = (
                    f"Saved {saved} orders. You fixed {_count_fixed(draft, rows)} "
                    f"of the AI's {total} rows.")
                st.session_state["clear_after_save"] = True
                st.rerun()


def _count_fixed(draft, rows):
    """Count rows the user changed, deleted or added, comparing the saved
    rows with the AI's original draft (warning column ignored)."""
    comparable_cols = ["Customer", "Item", "Qty/day", "Plan", "First delivery",
                       "Last delivery", "Price (RM)", "Far area", "Remark", "Paid",
                       "Done"]
    base_rows = _prepare_editor_df(draft)[comparable_cols].to_dict("records")

    fixed = 0
    for i, original_row in enumerate(base_rows):
        if i >= len(rows):
            fixed += 1  # row was deleted
            continue
        edited_row = rows[i]
        for col in comparable_cols:
            a, b = original_row[col], edited_row[col]
            if isinstance(a, float) or isinstance(b, float):
                if abs(float(a) - float(b)) > 0.005:
                    fixed += 1
                    break
            if a != b:
                fixed += 1
                break
    if len(rows) > len(base_rows):
        fixed += len(rows) - len(base_rows)  # rows the user added
    return fixed
