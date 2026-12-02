# OWNER: Person 2
# Asks the AI to write a short plain-language summary of the orders.
from ai_extract import call_ilmu


def write_summary(numbers):
    # numbers is a small dictionary from get_summary_numbers (names are first names only)
    prompt = (
        "Write a friendly summary in 3 short sentences for a small shop owner. "
        "Mention the best seller, the busiest pickup day, and who has not paid yet. "
        "Here are the numbers: " + str(numbers)
    )
    return call_ilmu(prompt)
