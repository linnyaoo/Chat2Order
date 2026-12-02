# OWNER: Person 2
# Saves and reads orders from Supabase.
import os
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


def get_client():
    # Local: reads .env. Streamlit Cloud: reads Secrets.
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


def save_order(order):
    get_client().table("orders").insert(order).execute()


def get_orders():
    result = get_client().table("orders").select("*").order("pickup_date").execute()
    return result.data


def update_order(order_id, changes):
    get_client().table("orders").update(changes).eq("id", order_id).execute()
