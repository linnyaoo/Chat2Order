# OWNER: Person 2
# Database connection, authentication and order management.

import os
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


# 1. Database Connection
def get_client():
    if "supabase_client" not in st.session_state:

        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            url = st.secrets["SUPABASE_URL"]
            key = st.secrets["SUPABASE_KEY"]

        st.session_state["supabase_client"] = create_client(url, key)

    return st.session_state["supabase_client"]


# 2. User Login
def login(email, password):
    client = get_client()

    response = client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password
    })

    return response.session is not None


# 3. User Logout
def logout():
    client = get_client()
    client.auth.sign_out()

    st.session_state.pop("supabase_client", None)


# 4. Check Login Status
def is_logged_in():
    client = get_client()
    return client.auth.get_session() is not None


# 5. Save Order
def save_order(order):
    return get_client().table("orders").insert(order).execute().data


# 6. Get All Orders
def get_orders():
    result = (
        get_client()
        .table("orders")
        .select("*")
        .order("pickup_date")
        .execute()
    )

    return result.data


# 7. Update Order
def update_order(order_id, changes):
    return (
        get_client()
        .table("orders")
        .update(changes)
        .eq("id", order_id)
        .execute()
        .data
    )

# 8. Delete Order
def delete_order(order_id):
    return (
        get_client()
        .table("orders")
        .delete()
        .eq("id", order_id)
        .eq("paid", False)
        .eq("done", False)
        .execute()
        .data
    )