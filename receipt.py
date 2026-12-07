# OWNER: Person 3
# Makes a text receipt for one paid order.
# Y&Y Food sells Mon-Fri meal plans: single day, 1 week, or 1 month.
from datetime import date, timedelta

# ---- Prices (change them here, nowhere else) ----
BOX_MEAL_PRICE = 14.50        # RM per box meal (1 person). Used when unit_price is empty or 0.
POSTAGE_PER_BOX = 3.00        # RM per box if the customer is 5 km or more from the shop.
FREE_POSTAGE_FROM_BOXES = 5   # 5 boxes (per delivery day) or more = no postage.


def to_number(value):
    # Turns None / empty / NaN into 0 so the receipt never crashes.
    if value is None:
        return 0
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0
    if number != number:
        return 0
    return number


def to_date(value):
    # Turns "2026-12-08" into a date. Returns None if it is empty or wrong.
    if value is None:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def get_plan(order):
    plan = order.get("plan")
    if plan == "week" or plan == "month":
        return plan
    return "single"


def get_end_date(order):
    # The last day of the plan.
    # If end_date is empty: week = start + 6 days, month = start + 27 days.
    start = to_date(order.get("pickup_date"))
    if start is None:
        return None
    plan = get_plan(order)
    if plan == "single":
        return start
    end = to_date(order.get("end_date"))
    if end is not None and end >= start:
        return end
    if plan == "week":
        return start + timedelta(days=6)
    return start + timedelta(days=27)


def count_meal_days(order):
    # Counts Monday-Friday days from the start date to the end date.
    start = to_date(order.get("pickup_date"))
    end = get_end_date(order)
    if start is None or end is None:
        return 1
    if get_plan(order) == "single":
        return 1

    count = 0
    day = start
    while day <= end:
        if day.weekday() < 5:
            count = count + 1
        day = day + timedelta(days=1)

    if count == 0:
        count = 1
    return count


def get_unit_price(order):
    # Price of one box meal. Empty or 0 means the normal price.
    price = to_number(order.get("unit_price"))
    if price <= 0:
        return BOX_MEAL_PRICE
    return price


def get_postage(order):
    # Postage only if the customer is 5 km or more from the shop:
    # RM3 per box, but free when the order has 5 or more boxes per delivery day.
    if not order.get("far_area"):
        return 0
    per_day = int(to_number(order.get("quantity")))
    if per_day >= FREE_POSTAGE_FROM_BOXES:
        return 0
    return per_day * count_meal_days(order) * POSTAGE_PER_BOX


def get_totals(order):
    # Returns (boxes per day, meal days, total boxes, food price, postage, grand total).
    per_day = int(to_number(order.get("quantity")))
    days = count_meal_days(order)
    total_meals = per_day * days
    food_price = total_meals * get_unit_price(order)
    postage = get_postage(order)
    grand_total = food_price + postage
    return per_day, days, total_meals, food_price, postage, grand_total


def plan_label(order):
    plan = get_plan(order)
    if plan == "week":
        return "1 week (Mon-Fri)"
    if plan == "month":
        return "1 month (Mon-Fri)"
    return "Single day"


def make_receipt(order, shop_name):
    per_day, days, total_meals, food_price, postage, grand_total = get_totals(order)

    # Date issued: use created_at if the table has it, else today.
    issued = str(order.get("created_at") or "")[:10]
    if issued == "":
        issued = str(date.today())

    start = to_date(order.get("pickup_date"))
    end = get_end_date(order)

    lines = []
    lines.append("=" * 34)
    lines.append(shop_name)
    lines.append("RECEIPT")
    lines.append("=" * 34)
    lines.append("Receipt no: " + str(order.get("id")))
    lines.append("Date issued: " + issued)
    lines.append("Customer: " + str(order.get("customer_name")))
    lines.append("-" * 34)
    lines.append("Item: " + str(order.get("item")))
    remark = str(order.get("remark") or "").strip()
    if remark != "":
        lines.append("Remark: " + remark)
    lines.append("Plan: " + plan_label(order))
    if start is not None and get_plan(order) != "single":
        lines.append("From: " + str(start) + " to " + str(end))
    elif start is not None:
        lines.append("Date: " + str(start))
    lines.append("Boxes per day: " + str(per_day))
    lines.append("Meal days (Mon-Fri): " + str(days))
    lines.append("Total boxes: " + str(total_meals))
    lines.append("Price per box: RM " + format(get_unit_price(order), ".2f"))
    lines.append("Food: RM " + format(food_price, ".2f"))
    if order.get("far_area"):
        if postage == 0:
            lines.append("Postage: FREE (5 or more boxes)")
        else:
            lines.append("Postage (RM3 per box): RM " + format(postage, ".2f"))
    lines.append("-" * 34)
    lines.append("TOTAL: RM " + format(grand_total, ".2f"))
    lines.append("Status: PAID")
    lines.append("=" * 34)
    lines.append("Thank you!")

    return "\n".join(lines)