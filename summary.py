# OWNER: Person 2
# Generates a business summary using the ILMU AI model.

from ai_extract import call_ilmu


def write_summary(numbers):

    if not numbers:
        return "No orders available to summarise."

    prompt = (
        "You are a business assistant for Y&Y Food, "
        "a small Malaysian meal plan seller. "

        "Write a friendly business summary "
        "in 3 to 4 short sentences. "

        "Mention the most popular meal plan, "
        "the busiest delivery date and number of boxes, "
        "the money received, and outstanding payments. "

        "Provide one practical suggestion for the seller. "

        "Use Malaysian Ringgit (RM) for monetary values. "

        "Use only the supplied statistics. "
        "Do not invent numbers, customers or business facts. "

        "Describe scheduled deliveries as planned, not completed. "
        "Do not assume scheduled meals have already been delivered. "
        "Distinguish the number of unpaid orders from the number of customers. "

        "Do not assume the number of unique customers. "
        "Total orders does not mean total customers. "
        "Do not assume a reporting period such as this month or this week. "

        "Business statistics: "
        + str(numbers)
    )

    return call_ilmu(prompt)