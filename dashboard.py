# OWNER: Person 2
# Business dashboard for Y&Y Food meal plans.

from datetime import timedelta

import pandas as pd
import streamlit as st

from summary import write_summary

from receipt import (
    get_totals,
    get_plan,
    get_end_date,
    plan_label,
    to_date
)


# 1. Calculate order information
def build_order_dataframe(orders):

    rows = []

    for order in orders:

        per_day, days, total_boxes, food, postage, total = (
            get_totals(order)
        )

        rows.append({
            "id": order["id"],
            "customer_name": order["customer_name"],
            "item": order["item"],
            "plan": plan_label(order),
            "pickup_date": order["pickup_date"],
            "end_date": get_end_date(order),
            "boxes_per_day": per_day,
            "meal_days": days,
            "total_boxes": total_boxes,
            "food_price": food,
            "postage": postage,
            "total": total,
            "paid": bool(order.get("paid", False)),
            "done": bool(order.get("done", False))
        })

    return pd.DataFrame(rows)


# 2. Get all delivery dates for an order
def get_delivery_dates(order):

    start = to_date(order.get("pickup_date"))
    end = get_end_date(order)

    if start is None or end is None:
        return []

    if get_plan(order) == "single":
        return [start]

    dates = []
    current = start

    while current <= end:

        if current.weekday() < 5:
            dates.append(current)

        current += timedelta(days=1)

    # Match the fallback rule in receipt.py
    return dates if dates else [start]


# 3. Build the daily preparation schedule
def build_daily_schedule(orders, pending_only=False):

    rows = []

    for order in orders:

        if pending_only and order.get("done", False):
            continue

        per_day = get_totals(order)[0]

        for delivery_date in get_delivery_dates(order):

            rows.append({
                "date": delivery_date,
                "boxes": per_day,
                "far_area_boxes": (
                    per_day if order.get("far_area") else 0
                )
            })

    if not rows:
        return pd.DataFrame(
            columns=["date", "boxes", "far_area_boxes"]
        )

    df = pd.DataFrame(rows)

    return (
        df.groupby("date", as_index=False)
        [["boxes", "far_area_boxes"]]
        .sum()
        .sort_values("date")
    )


# 4. Prepare numbers for AI summary
def get_summary_numbers(orders):

    if not orders:
        return {}

    df = build_order_dataframe(orders)
    schedule = build_daily_schedule(orders)

    unpaid = df[~df["paid"]]

    plan_counts = df["plan"].value_counts()

    busiest_day = "No scheduled deliveries"
    busiest_boxes = 0

    if not schedule.empty:

        busiest = schedule.loc[
            schedule["boxes"].idxmax()
        ]

        busiest_day = str(busiest["date"])
        busiest_boxes = int(busiest["boxes"])

    return {
        "total_orders": len(df),
        "total_boxes": int(df["total_boxes"].sum()),
        "total_order_value_rm": round(
            float(df["total"].sum()), 2
        ),
        "money_received_rm": round(
            float(df[df["paid"]]["total"].sum()), 2
        ),
        "outstanding_rm": round(
            float(unpaid["total"].sum()), 2
        ),
        "unpaid_orders": len(unpaid),
        "most_popular_plan": str(plan_counts.idxmax()),
        "busiest_delivery_day": busiest_day,
        "busiest_day_boxes": busiest_boxes
    }


# 5. Display Dashboard
def show_dashboard(orders):

    st.header("Business Dashboard")
    st.caption("Y&Y Food - Meal Plan Overview")

    if not orders:
        st.info("No orders yet. Add some orders first.")
        return

    df = build_order_dataframe(orders)

    total_value = df["total"].sum()
    received = df[df["paid"]]["total"].sum()
    outstanding = df[~df["paid"]]["total"].sum()

    # 5.1 Key performance indicators
    col1, col2 = st.columns(2)

    col1.metric("Total Orders", len(df))
    col2.metric(
        "Total Order Value",
        f"RM {total_value:,.2f}"
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Money Received",
        f"RM {received:,.2f}"
    )

    col4.metric(
        "Outstanding Payments",
        f"RM {outstanding:,.2f}"
    )

    st.divider()

    # 5.2 Meal plan breakdown
    st.subheader("Meal Plan Breakdown")

    plan_counts = df["plan"].value_counts()

    st.bar_chart(plan_counts)

    st.divider()

    # 5.3 Daily meal schedule
    st.subheader("Daily Meal Schedule")

    schedule = build_daily_schedule(orders)

    if schedule.empty:
        st.info("No scheduled deliveries.")
    else:
        st.bar_chart(
            schedule.set_index("date")["boxes"]
        )

    st.divider()

    # 5.4 Pending preparation schedule
    st.subheader("Preparation List")
    st.caption("Deliveries belonging to unfinished orders")

    pending = build_daily_schedule(
        orders,
        pending_only=True
    )

    if pending.empty:
        st.success("No unfinished orders.")
    else:

        pending = pending.rename(columns={
            "date": "Delivery Date",
            "boxes": "Boxes to Prepare",
            "far_area_boxes": "Far Area Boxes"
        })

        st.dataframe(
            pending,
            hide_index=True,
            use_container_width=True
        )

    st.divider()

    # 5.5 Outstanding payments
    st.subheader("Outstanding Payments")

    unpaid = df[~df["paid"]].copy()

    if unpaid.empty:
        st.success("All orders have been paid.")
    else:

        unpaid = unpaid[[
            "customer_name",
            "plan",
            "pickup_date",
            "end_date",
            "total"
        ]]

        unpaid = unpaid.rename(columns={
            "customer_name": "Customer",
            "plan": "Meal Plan",
            "pickup_date": "Start Date",
            "end_date": "End Date",
            "total": "Amount (RM)"
        })

        st.dataframe(
            unpaid,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Amount (RM)":
                    st.column_config.NumberColumn(
                        format="RM %.2f"
                    )
            }
        )

    st.divider()

    # 5.6 AI Business Summary
    st.subheader("AI Business Summary")

    st.caption(
        "Generate a short summary of your business performance."
    )

    if st.button("Generate Summary"):

        try:

            with st.spinner("Generating summary..."):

                numbers = get_summary_numbers(orders)

                result = write_summary(numbers)

                st.write(result)

        except Exception:
            st.error(
                "Unable to generate AI summary. "
                "Please check the ILMU API configuration "
                "and try again."
            )