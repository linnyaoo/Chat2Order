# OWNER: Person 1
# Talks to the ILMU model. Two functions live here:
#   call_ilmu(prompt)      -> sends text to the model, returns the reply text
#   extract_orders(text)   -> turns pasted WhatsApp messages into a list of orders
#
# RIGHT NOW both are FAKE so the rest of the app can be built.
# TODO (Person 1): ask ILMUcode to write the real call_ilmu (check the ILMU API details first,
# see README). Then make extract_orders use call_ilmu with a prompt that returns the order fields.
# Person 2's summary.py also uses call_ilmu, so tell Person 2 when it works.
#
# Every order must be a dictionary with exactly these keys:
#   customer_name (text), item (text), quantity (whole number),
#   pickup_date (text like "2026-12-06"), unit_price (number), paid (True/False), done (False)


def call_ilmu(prompt):
    return "(fake reply) Replace call_ilmu with a real ILMU model call."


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
