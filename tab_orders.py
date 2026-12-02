# OWNER: Person 3
# Tab 2: order list, mark paid / done, receipts
import streamlit as st

from db import get_orders, update_order
from receipt import make_receipt


def show_orders_tab(shop_name):
    orders = get_orders()
    if len(orders) == 0:
        st.info("No orders yet.")

    for order in orders:
        order_id = str(order["id"])
        st.write(
            "**" + str(order["customer_name"]) + "** - "
            + str(order["item"]) + " x " + str(order["quantity"])
            + " (pickup " + str(order["pickup_date"]) + ")"
        )

        if not order["paid"]:
            if st.button("Mark paid", key="paid_" + order_id):
                update_order(order["id"], {"paid": True})
                st.rerun()
        else:
            st.write("Paid")
            receipt_text = make_receipt(order, shop_name)
            st.code(receipt_text)
            st.download_button(
                label="Download receipt for " + str(order["customer_name"]),
                data=receipt_text,
                file_name="receipt_" + order_id + ".txt",
                key="receipt_" + order_id,
            )

        if not order["done"]:
            if st.button("Mark done", key="done_" + order_id):
                update_order(order["id"], {"done": True})
                st.rerun()
        else:
            st.write("Done")

        st.divider()
