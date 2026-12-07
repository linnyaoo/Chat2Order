# OWNER: Person 3
# Tab 2: order list, mark paid / done, receipts
import streamlit as st

from db import delete_order, get_orders, update_order
from receipt import get_end_date, get_totals, make_receipt, plan_label, to_date


def show_one_order(order, shop_name):
    order_id = str(order.get("id"))
    per_day, days, total_meals, food_price, postage, grand_total = get_totals(order)

    with st.container(border=True):
        st.markdown(
            "**" + str(order.get("customer_name")) + "** - "
            + str(order.get("item")) + " x " + str(per_day) + " per day"
        )

        start = to_date(order.get("pickup_date"))
        end = get_end_date(order)
        if order.get("plan") in ("week", "month") and start is not None:
            period = plan_label(order) + ": " + str(start) + " to " + str(end)
            st.write(period)
            st.write(str(days) + " meal days, " + str(total_meals) + " meals in total")
        else:
            st.write("Pickup: " + str(order.get("pickup_date")))

        remark = str(order.get("remark") or "").strip()
        if remark != "":
            st.warning("Remark: " + remark)

        # Customers 5 km or more from the shop pay RM3 postage per box
        # (free if 5 or more boxes per delivery day).
        far_now = bool(order.get("far_area"))
        far_new = st.checkbox(
            "5 km or more from shop (postage RM3 per box)",
            value=far_now,
            key="far_" + order_id,
        )
        if far_new != far_now:
            update_order(order["id"], {"far_area": far_new})
            st.rerun()

        total_text = "Total: RM " + format(grand_total, ".2f")
        if postage > 0:
            total_text = (
                total_text + " (food RM " + format(food_price, ".2f")
                + " + postage RM " + format(postage, ".2f") + ")"
            )
        st.write(total_text)

        status = "Paid" if order.get("paid") else "NOT paid"
        status = status + "  |  " + ("Done" if order.get("done") else "Not done")
        st.write(status)

        col1, col2 = st.columns(2)

        with col1:
            if not order.get("paid"):
                if st.button("Mark paid", key="paid_" + order_id):
                    update_order(order["id"], {"paid": True})
                    st.rerun()

        with col2:
            if not order.get("done"):
                if st.button("Mark done", key="done_" + order_id):
                    update_order(order["id"], {"done": True})
                    st.rerun()

        # Only orders that are NOT paid and NOT done can be deleted
        # (the database allows nothing else). Two steps, so no accidents.
        if not order.get("paid") and not order.get("done"):
            confirm_key = "confirm_delete_" + order_id
            if st.session_state.get(confirm_key):
                st.warning("Delete this order? This cannot be undone.")
                yes_col, no_col = st.columns(2)
                with yes_col:
                    if st.button("Yes, delete", key="yes_delete_" + order_id):
                        st.session_state[confirm_key] = False
                        deleted = []
                        try:
                            deleted = delete_order(order["id"])
                        except Exception:
                            deleted = []
                        if deleted:
                            st.rerun()
                        else:
                            st.error("Could not delete this order.")
                with no_col:
                    if st.button("Cancel", key="no_delete_" + order_id):
                        st.session_state[confirm_key] = False
                        st.rerun()
            else:
                if st.button("Delete order", key="delete_" + order_id):
                    st.session_state[confirm_key] = True
                    st.rerun()

        if order.get("paid"):
            with st.expander("Receipt"):
                receipt_text = make_receipt(order, shop_name)
                st.code(receipt_text)
                st.download_button(
                    label="Download receipt",
                    data=receipt_text,
                    file_name="receipt_" + order_id + ".txt",
                    key="receipt_" + order_id,
                )


def show_orders_tab(shop_name):
    orders = get_orders()
    if len(orders) == 0:
        st.info("No orders yet.")
        return

    show = st.radio("Show", ["To do", "All orders"], horizontal=True)

    # Orders that are not finished come first.
    todo = []
    finished = []
    for order in orders:
        if order.get("paid") and order.get("done"):
            finished.append(order)
        else:
            todo.append(order)

    if show == "To do":
        shown = todo
    else:
        shown = todo + finished

    st.caption(str(len(todo)) + " orders still to do, " + str(len(finished)) + " finished")

    if len(shown) == 0:
        st.success("All orders are paid and done.")

    for order in shown:
        show_one_order(order, shop_name)
