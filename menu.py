# OWNER: Person 1
# The seller's price list. Replace these 5 example kuih with the real items.
# Format: item name -> price in RM (plain float, e.g. 15.00).

MENU = {
    "Kuih Lapis (1 kotak)": 15.00,
    "Kuih Bakar (1 kotak)": 12.00,
    "Onde-Onde (10 biji)": 8.00,
    "Kuih Talam (5 keping)": 10.00,
    "Serimuka (1 kotak)": 13.00,
}


def menu_as_text(menu=None):
    """Turn the menu into text lines like "- Kuih Lapis (1 kotak): RM15.00",
    ready to paste into an AI prompt. Pass a dict to use a subset instead
    of the full MENU."""
    if menu is None:
        menu = MENU
    return "\n".join(f"- {name}: RM{price:.2f}" for name, price in menu.items())


if __name__ == "__main__":
    print(menu_as_text())
