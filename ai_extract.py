# OWNER: Person 1
# Talks to the ILMU model. Two functions live here:
#   call_ilmu(prompt)      -> sends text to the model, returns the reply text
#   extract_orders(text)   -> turns pasted WhatsApp messages into a list of orders
#
# Set ILMU_API_KEY (and optionally ILMU_MODEL) in .env or Streamlit secrets.
#
# Every order is a dictionary with exactly these keys:
#   customer_name (text), item (text), quantity (boxes per delivery day),
#   plan ("single"/"week"/"month"), pickup_date ("2026-12-07"),
#   end_date ("2026-12-11", last day of the plan), unit_price (number),
#   far_area (True/False), remark (text: allergy, halal/non-halal, notes),
#   paid (True/False), done (False),
#   needs_check (True when the seller should look at the row)


import json
import os
import re
from datetime import date, datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

from menu import MENU, menu_as_text
from receipt import get_end_date

load_dotenv()

ILMU_API_URL = "https://api.ilmu.ai/v1/chat/completions"

# Phone numbers / bank account numbers: an optional leading +, then a run of
# 8 or more digits with spaces or dashes allowed between them.
NUMBER_PATTERN = re.compile(r"\+?(?:[\d][\d\s\-]{6,}[\d])")


# Dates like "2026-12-07" or "07/12/2026" must NOT be redacted.
DATE_PATTERN = re.compile(
    r"\b(?:\d{4}[ -/]\d{1,2}[ -/]\d{1,2}|\d{1,2}[ -/]\d{1,2}[ -/]\d{2,4})\b")


def redact_numbers(text):
    """Remove phone numbers and bank account numbers (any run of 8+ digits,
    allowing spaces, dashes and a leading +) so they are not sent to the AI.
    Date-like text ("2026-12-07", "07/12/2026") is left untouched. Each
    other match is replaced with "[nombor dibuang]"."""

    def redact(match):
        if DATE_PATTERN.search(match.group(0)):
            return match.group(0)
        return "[nombor dibuang]"

    return NUMBER_PATTERN.sub(redact, text)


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


def extract_orders(text, today=None):
    """Turn pasted WhatsApp messages into a list of cleaned order dicts.
    Pass `today` (a date or "YYYY-MM-DD" string) to fix the current date for
    testing; defaults to today in Malaysia time (UTC+8)."""
    malaysia_now = datetime.now(timezone(timedelta(hours=8)))
    if today is None:
        today = malaysia_now.date()
    elif isinstance(today, str):
        today = datetime.strptime(today, "%Y-%m-%d").date()
    elif isinstance(today, datetime):
        today = today.date()

    weekday_names = {
        0: "Monday (Isnin)",
        1: "Tuesday (Selasa)",
        2: "Wednesday (Rabu)",
        3: "Thursday (Khamis)",
        4: "Friday (Jumaat)",
        5: "Saturday (Sabtu)",
        6: "Sunday (Ahad)",
    }
    today_line = f"Today is {today.isoformat()} ({weekday_names[today.weekday()]}), Malaysia time (UTC+8)."

    # Redact numbers only from the customer messages, never from the prompt
    # template (the date examples below must survive intact).
    safe_messages = redact_numbers(text)

    prompt = f"""You read WhatsApp food-order messages written in Malay, English, Manglish,
Chinese, or a mix of those, for Y&Y Food. Y&Y sells Mon-Fri box meal plans:
"single" (one day), "week" (Mon-Fri) or "month".

{today_line}

This is the seller's menu with prices in RM:
{menu_as_text(MENU)}

Extract every order from the messages below. Reply with ONLY JSON, no other text:
{{"orders": [...]}}
Each order must have exactly these fields: customer_name, item, quantity, plan,
pickup_when, far_area, paid, remark.

Rules:
- One entry per item ordered.
- Copy the item name EXACTLY as it appears in the menu above, including anything in
  brackets (e.g. write "Box meal (1 person)").
- quantity means boxes per delivery day (not the total for the whole plan). Chinese
  numbers count too: 两盒 = 2, 一份 = 1, 三盒 = 3.
- plan: "single", "week" or "month". Judge from the customer's words:
  "hari ni je", "satu hari", "just one day", "今天而已", "一天" -> single;
  "seminggu", "1 week", "for a week", "一个星期", "一周" -> week;
  "sebulan", "1 month", "monthly", "一个月", "包月" -> month.
  Default to "single" if they don't say.
- pickup_when: copy the EXACT words the customer used for the FIRST delivery day, e.g.
  "Sabtu", "esok", "lusa", "tomorrow", "Saturday", "hari ni", "minggu depan Isnin",
  "12 Dec", "明天", "后天", "下周一", "星期三". If the customer did not say any day,
  use null. Do NOT convert it to a date yourself.
- far_area: true ONLY if the customer says they are far away, e.g. "jauh", "5km",
  "5 km or more", "luar kawasan", "outside the area", "I'm in Shah Alam" (a town far
  away), "很远", "5公里以上". Otherwise false.
- paid is true only if the message clearly says payment was made (e.g. "dah transfer",
  "dah bayar", "already paid", "已转账", "已付款", "转了"); otherwise false.
- remark: any special request or health/diet note for this order, short and in the
  customer's own words, e.g. "allergic to prawn", "alah udang", "halal", "tak halal
  tak apa", "non-halal", "no spicy", "tak nak pedas", "对虾过敏", "不要辣", "清真".
  Always keep allergy and halal / non-halal information. If there is none, use "".
  Do not put the date, quantity or payment in remark.
- If the customer orders something that is NOT on the menu, still return it: write the
  item exactly as the customer said it (e.g. "brownies"). Never drop an order just
  because the item is not on the menu.
- Ignore messages that are not orders.
- If a customer changes or updates an order, keep only the final version.

Messages:
{safe_messages}"""

    reply = call_ilmu(prompt)
    orders = _parse_orders_json(reply)
    return [_clean_order(order, today) for order in orders]


def _parse_orders_json(reply):
    """Strip code fences, find the {"orders": ...} JSON, and return [] if broken."""
    cleaned = re.sub(r"```(?:json)?|```", "", reply).strip()
    match = re.search(r'\{.*"orders".*\}', cleaned, re.DOTALL)
    if not match:
        return []
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    orders = data.get("orders")
    return orders if isinstance(orders, list) else []


def _normalise_item_name(name):
    """Lowercase and ignore spaces and dashes, so "seri muka" == "serimuka"
    and "onde onde" == "onde-onde"."""
    return re.sub(r"[\s\-]+", "", name.lower())


def _match_menu_item(item):
    """Find the menu entry for an item name. Exact match first, then case-
    insensitive, then ignoring brackets ("Kuih Lapis" matches
    "Kuih Lapis (1 kotak)"). Returns (menu_name, price) or (None, 0)."""
    if item in MENU:
        return item, float(MENU[item])
    target = _normalise_item_name(item)
    if not target:
        return None, 0
    for name, price in MENU.items():
        if _normalise_item_name(name) == target:
            return name, float(price)
    for name, price in MENU.items():
        bare = re.sub(r"\s*\(.*?\)\s*", "", name)  # drop the "(...)" part
        if _normalise_item_name(bare) == target:
            return name, float(price)
    return None, 0


def resolve_pickup_date(words, today):
    """Convert the customer's own words for the pickup day into a real date.
    Day words may sit inside longer phrases ("明天开始", "esok pagi",
    "从下周一开始"), so filler words are ignored and matching is done on
    keywords found anywhere in the text. Returns (date, needs_check).
    Unknown words or None -> today + needs_check."""
    if isinstance(today, str):
        today = datetime.strptime(today, "%Y-%m-%d").date()
    if not words or not str(words).strip():
        return today, True
    text = str(words).strip().lower()
    # Normalise spacing/dashes and drop filler words around the day words.
    text = re.sub(r"[\s\-,]+", " ", text).strip()
    # "8th dec", "1st Dec", "2nd", "3rd", "8hb Dis" -> drop the ordinal ending
    text = re.sub(r"(\d)\s*(?:st|nd|rd|th|hb)\b", r"\1", text)
    # Chinese dates: "12月8日", "12月8号" -> "8 12"; "8号" / "8日" -> "8"
    text = re.sub(r"(\d{1,2})\s*月\s*(\d{1,2})\s*[日号號]?", r"\2 \1", text)
    text = re.sub(r"(\d{1,2})\s*[号號]", r"\1", text)
    text = re.sub(
        r"\b(mula|mula dari|start|starting|begin|from|pada|pagi|morning|"
        r"petang|evening|afternoon|malam|night|je|saja|untuk|for|tolong|"
        r"please|ye)\b|开始|起|从",
        " ", text).strip()

    if re.search(r"hari ni|harini|today|petang ni|petang ini|今天|今日", text):
        return today, False
    if text == "ni":  # "petang ni" after filler-word stripping
        return today, False

    # Relative days. Longer phrases must be checked before shorter ones.
    if re.search(r"lusa|day after tomorrow|后天|后日", text):
        return today + timedelta(days=2), False
    if re.search(r"esok|besok|tomorrow|tmr|tmrw|明日|明天", text):
        return today + timedelta(days=1), False

    # "minggu depan" / "next week" / "下周" + optional weekday
    # Checked BEFORE the weekday list so "next week sat" is next week's Sat.
    next_week = bool(re.search(r"minggu depan|next week|下周|下个星期", text))
    chinese_weekday = re.search(r"周([一二三四五六日天])|星期([一二三四五六日天])|礼拜([一二三四五六日天])", text)
    english_weekday = re.search(
        r"\b(isnin|monday|selasa|tuesday|rabu|wednesday|khamis|thursday|"
        r"jumaat|friday|sabtu|saturday|ahad|sunday|mon|tue|tues|wed|thu|"
        r"thur|thurs|fri|sat|sun)\b", text)
    if next_week:
        # Next week's Monday = today + (7 - today.weekday()) days; weekday N
        # of next week = that Monday + N days.
        next_monday = today + timedelta(days=7 - today.weekday())
        if chinese_weekday:
            n = "一二三四五六日天".index(
                next(g for g in chinese_weekday.groups() if g))
            return next_monday + timedelta(days=n), False
        if english_weekday:
            n = english_weekday.group(1)
            weekday_number = {
                "isnin": 0, "monday": 0, "mon": 0,
                "selasa": 1, "tuesday": 1, "tue": 1, "tues": 1,
                "rabu": 2, "wednesday": 2, "wed": 2,
                "khamis": 3, "thursday": 3, "thu": 3, "thur": 3, "thurs": 3,
                "jumaat": 4, "friday": 4, "fri": 4,
                "sabtu": 5, "saturday": 5, "sat": 5,
                "ahad": 6, "sunday": 6, "sun": 6,
            }[n]
            return next_monday + timedelta(days=weekday_number), False
        # "next week" with no day named: next week's Monday
        return next_monday, False

    if chinese_weekday:
        n = "一二三四五六日天".index(next(g for g in chinese_weekday.groups() if g))
        days_ahead = (n - today.weekday()) % 7
        return today + timedelta(days=days_ahead), False

    weekdays = [
        # Longer names first so "monday" wins over "mon".
        ("isnin", 0), ("monday", 0), ("selasa", 1), ("tuesday", 1),
        ("rabu", 2), ("wednesday", 2), ("khamis", 3), ("thursday", 3),
        ("jumaat", 4), ("friday", 4), ("sabtu", 5), ("saturday", 5),
        ("ahad", 6), ("sunday", 6),
    ]
    for name, weekday in weekdays:
        if re.search(rf"\b{name}\b", text):
            # the next time that weekday comes, today if it is today
            days_ahead = (weekday - today.weekday()) % 7
            return today + timedelta(days=days_ahead), False
    # Short English forms only as whole words ("satu" must not match "sat").
    for name, weekday in [("mon", 0), ("tues", 1), ("tue", 1), ("wed", 2),
                          ("thur", 3), ("thurs", 3), ("thu", 3), ("fri", 4),
                          ("sat", 5), ("sun", 6)]:
        if re.search(rf"\b{name}\b", text):
            days_ahead = (weekday - today.weekday()) % 7
            return today + timedelta(days=days_ahead), False

    # Explicit dates: "2026-12-12", "12/12", "12 Dec", "Dec 12", "12 December"
    match = re.search(r"(\d{4})[ /](\d{1,2})[ /](\d{1,2})", text)
    if match:
        return _date_from_parts(int(match.group(3)), int(match.group(2)),
                                int(match.group(1)), today)
    month_map = {
        "jan": 1, "januari": 1, "january": 1,
        "feb": 2, "februari": 2, "february": 2,
        "mac": 3, "mar": 3, "march": 3,
        "apr": 4, "april": 4,
        "mei": 5, "may": 5,
        "jun": 6, "june": 6,
        "jul": 7, "julai": 7, "july": 7,
        "ogos": 8, "ogogos": 8, "aug": 8, "august": 8,
        "sep": 9, "september": 9,
        "okt": 10, "oktober": 10, "oct": 10, "october": 10,
        "nov": 11, "november": 11,
        "dis": 12, "disember": 12, "dec": 12, "december": 12,
    }
    match = re.search(r"(\d{1,2})\s*(?:of\s+)?(" + "|".join(month_map) + r")(\s+(\d{2,4}))?", text)
    if match:
        return _date_from_parts(int(match.group(1)), month_map[match.group(2)],
                                int(match.group(4)) if match.group(4) else None, today)
    match = re.search(r"(" + "|".join(month_map) + r")\s*(\d{1,2})(\s+(\d{2,4}))?", text)
    if match:
        return _date_from_parts(int(match.group(2)), month_map[match.group(1)],
                                int(match.group(4)) if match.group(4) else None, today)

    # Numbers only, checked last so "8 2026" after a month name is not read as 8/20
    match = re.search(r"(\d{1,2})[ /](\d{1,2})(?:[ /](\d{2,4}))?", text)
    if match:  # Malaysia: day/month order
        return _date_from_parts(int(match.group(1)), int(match.group(2)),
                                int(match.group(3)) if match.group(3) else None, today)

    return today, True


def _date_from_parts(day, month, year, today):
    """Build a date from day/month/year parts (day/month order for Malaysia).
    Bad dates fall back to today with needs_check=True."""
    if year is None:
        year = today.year
    if year < 100:
        year += 2000
    try:
        return date(year, month, day), False
    except ValueError:
        return today, True


def _clean_order(order, today):
    """Force every order into the required shape with safe defaults, and flag
    needs_check when the date was missing or the item is not on the menu."""
    if isinstance(today, str):
        today = datetime.strptime(today, "%Y-%m-%d").date()
    if not isinstance(order, dict):
        order = {}
    needs_check = False

    customer_name = str(order.get("customer_name") or "Unknown").strip()
    item = str(order.get("item") or "").strip()
    if not item:
        item = "Unknown item"
        needs_check = True

    try:
        quantity = int(float(order.get("quantity", 1)))
    except (TypeError, ValueError):
        needs_check = True
        quantity = 1
    quantity = max(1, quantity)

    pickup_date, date_needs_check = resolve_pickup_date(order.get("pickup_when"), today)
    if date_needs_check:
        needs_check = True
    # Delivery must be Mon-Fri for Y&Y box meal plans.
    if pickup_date.weekday() >= 5:
        needs_check = True
    # Sanity: reject dates in the past or more than 60 days ahead.
    if pickup_date < today or pickup_date > today + timedelta(days=60):
        needs_check = True

    plan = str(order.get("plan") or "single").strip().lower()
    if plan not in ("single", "week", "month"):
        plan = "single"
        needs_check = True

    # end_date comes from receipt.py's logic (single = pickup day; week/month
    # = last Mon-Fri day of the plan).
    end_date = get_end_date({"plan": plan, "pickup_date": pickup_date.isoformat()})
    if end_date is not None:
        end_date = end_date.isoformat()

    far_area = bool(order.get("far_area"))

    remark = str(order.get("remark") or "").strip()
    if remark.lower() in ("none", "null", "n/a", "-", "no"):
        remark = ""

    paid = bool(order.get("paid"))

    matched_item, unit_price = _match_menu_item(item)
    if matched_item is not None:
        item = matched_item
    else:
        unit_price = 0.0
        needs_check = True

    return {
        "customer_name": customer_name,
        "item": item,
        "quantity": quantity,
        "plan": plan,
        "pickup_date": pickup_date.isoformat(),
        "end_date": end_date,
        "unit_price": unit_price,
        "far_area": far_area,
        "remark": remark,
        "paid": paid,
        "done": False,
        "needs_check": needs_check,
    }
