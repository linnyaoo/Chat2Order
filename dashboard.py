# OWNER: Person 2
# Charts, numbers and the AI summary button.
import pandas as pd
import streamlit as st

from summary import write_summary


def get_summary_numbers(orders):
    df = pd.DataFrame(orders)
    unpaid_names = df[~df["paid"]]["customer_name"].tolist()
    first_names = [name.split()[0] for name in unpaid_names if name]
    return {
        "total_orders": len(df),
        "best_item": df.groupby("item")["quantity"].sum().idxmax(),
        "busiest_pickup_day": str(df.groupby("pickup_date")["quantity"].sum().idxmax()),
        "unpaid_first_names": first_names,
    }


def show_dashboard(orders):
    if len(orders) == 0:
        st.info("No orders yet. Add some in the 'Add orders' tab.")
        return

    df = pd.DataFrame(orders)
    df["total"] = df["quantity"] * df["unit_price"]

    # Top numbers
    col1, col2, col3 = st.columns(3)
    col1.metric("Total orders", len(df))
    col2.metric("Unpaid orders", int((~df["paid"]).sum()))
    col3.metric("Money received (RM)", round(float(df[df["paid"]]["total"].sum()), 2))

    # AI summary
    st.subheader("AI summary")
    if st.button("Generate summary"):
        st.write(write_summary(get_summary_numbers(orders)))

    # Best sellers
    st.subheader("Best sellers")
    best = df.groupby("item")["quantity"].sum().sort_values(ascending=False)
    st.bar_chart(best)

    # Orders per pickup day
    st.subheader("Orders per pickup day")
    per_day = df.groupby("pickup_date")["quantity"].sum()
    st.bar_chart(per_day)

    # What to prepare (not done yet)
    st.subheader("To prepare (not done yet)")
    todo = df[~df["done"]].groupby(["pickup_date", "item"])["quantity"].sum()
    st.dataframe(todo)

    # Unpaid list
    st.subheader("Who has not paid")
    unpaid = df[~df["paid"]][["customer_name", "item", "quantity", "pickup_date"]]
    st.dataframe(unpaid)
