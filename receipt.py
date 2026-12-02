# OWNER: Person 2
# Makes a text receipt for one paid order.
from datetime import date


def make_receipt(order, shop_name):
    total = order["quantity"] * order["unit_price"]

    lines = []
    lines.append("=" * 32)
    lines.append(shop_name)
    lines.append("RECEIPT")
    lines.append("=" * 32)
    lines.append("Receipt no: " + str(order["id"]))
    lines.append("Date: " + str(date.today()))
    lines.append("Customer: " + str(order["customer_name"]))
    lines.append("-" * 32)
    lines.append(str(order["item"]) + " x " + str(order["quantity"]))
    lines.append("Unit price: RM " + format(order["unit_price"], ".2f"))
    lines.append("-" * 32)
    lines.append("TOTAL: RM " + format(total, ".2f"))
    lines.append("Status: PAID")
    lines.append("=" * 32)
    lines.append("Thank you!")

    return "\n".join(lines)
