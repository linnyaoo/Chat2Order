# OWNER: Person 1
# Talks to the ILMU model. Two functions live here:
#   call_ilmu(prompt)      -> sends text to the model, returns the reply text
#   extract_orders(text)   -> turns pasted WhatsApp messages into a list of orders
#
# call_ilmu(prompt) makes a real call to the ILMU API (OpenAI-compatible).
# Set ILMU_API_KEY (and optionally ILMU_MODEL) in .env or Streamlit secrets.
#
# Every order must be a dictionary with exactly these keys:
#   customer_name (text), item (text), quantity (whole number),
#   pickup_date (text like "2026-12-06"), unit_price (number), paid (True/False), done (False)


import os
import re

import requests
from dotenv import load_dotenv

load_dotenv()

ILMU_API_URL = "https://api.ilmu.ai/v1/chat/completions"

# Phone numbers / bank account numbers: an optional leading +, then a run of
# 8 or more digits with spaces or dashes allowed between them.
NUMBER_PATTERN = re.compile(r"\+?(?:[\d][\d\s\-]{6,}[\d])")


def redact_numbers(text):
    """Remove phone numbers and bank account numbers (any run of 8+ digits,
    allowing spaces, dashes and a leading +) so they are not sent to the AI.
    Each match is replaced with "[nombor dibuang]"."""
    return NUMBER_PATTERN.sub("[nombor dibuang]", text)


def _get_secret(key, default=None):
    # .env first (local dev), then st.secrets (Streamlit Cloud)
    value = os.getenv(key)
    if value:
        return value
    try:
        import streamlit as st

        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return default


def call_ilmu(prompt):
    prompt = redact_numbers(prompt)
    api_key = _get_secret("ILMU_API_KEY")
    if not api_key:
        raise RuntimeError("ILMU_API_KEY is not set (add it to .env or st.secrets)")

    model = _get_secret("ILMU_MODEL", "ilmu-glm-5.3-flash")

    response = requests.post(
        ILMU_API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        },
        timeout=90,
    )
    response.raise_for_status()

    reply = response.json()["choices"][0]["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", reply, flags=re.DOTALL).strip()


def extract_orders(text):
    fake_order = {
        "customer_name": "Test Customer",
        "item": "Kuih lapis",
        "quantity": 2,
        "pickup_date": "2026-12-06",
        "unit_price": 0,
        "paid": False,
        "done": False,
    }
    return [fake_order]
