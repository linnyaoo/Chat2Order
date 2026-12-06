# OWNER: Person 1
# The seller's price list. Y&Y Food sells one item: Mon-Fri box meal plans.
# The price comes from receipt.py (BOX_MEAL_PRICE) so there is only one
# place to change it. Replace/extend MENU if Y&Y adds more items.

from receipt import BOX_MEAL_PRICE

MENU = {
    "Box meal (1 person)": BOX_MEAL_PRICE,
}


def menu_as_text(menu=None):
    """Turn the menu into text lines like "- Box meal (1 person): RM14.50",
    ready to paste into an AI prompt. Pass a dict to use a subset instead
    of the full MENU."""
    if menu is None:
        menu = MENU
    return "\n".join(f"- {name}: RM{price:.2f}" for name, price in menu.items())


if __name__ == "__main__":
    print(menu_as_text())
