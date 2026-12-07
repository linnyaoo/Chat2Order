# Chat2Order - WhatsApp Order Assistant for Y&Y Food

**Team Ctrl Z Please (UCSI) - ILMUcode: Jom Bina hackathon**

> Paste WhatsApp order chats (Malay, English, Chinese or mixed). The ILMU AI turns them into clean orders. The seller tracks who paid, prints receipts and sees what to cook.

## Who it's for
**Y&Y Food**, a small home-based catering business in Malaysia. It sells box meals (3 dishes + 1 rice) for Monday to Friday delivery, as a single day, 1 week or 1 month plan.

## The problem
Orders arrive as WhatsApp messages in different languages. They are copied into a notebook by hand, so the seller loses track of who ordered what, how many boxes to cook each day, and who has not paid.

## What it does
| Step | What happens |
|---|---|
| 1. Paste chats | The seller pastes WhatsApp messages (Malay, English, Chinese, Manglish). Phone numbers are removed before anything goes to the AI. |
| 2. AI extracts orders | The ILMU model reads each message and returns the customer, boxes per day, plan (single / week / month), start date, remark and whether they already paid. Dates like "Sabtu", "esok", "8th Dec", "下周一" become real dates, and allergy or halal requests are saved as a remark. |
| 3. Check and fix | Every order appears in an editable table. Rows the AI is unsure about are flagged before saving. |
| 4. Order list | Mark each order **paid** and **done**, tick **far area** if the customer is 5 km or more away, see allergy / halal **remarks** on each order, delete unpaid orders, and download a **receipt**. |
| 5. Dashboard | Total order value, money received and outstanding, meal plan breakdown, daily delivery schedule, preparation list, and an AI business summary. |
| 6. Login | Only authorised users can read or change orders. |

## Y&Y pricing rules (built in)
- RM14.50 per box meal.
- Mon-Fri only: a 1 week plan is 5 meal days, a 1 month plan is about 20.
- Customers 5 km or more from the shop pay RM3 postage per box.
- Postage is free when the order has 5 or more boxes per delivery day.
- To change a price, edit the constants at the top of `receipt.py`.

## Tech
- **Python + Streamlit** for the web app
- **ILMU model** (`ilmu-glm-5.3-flash` by default) for reading chats and writing the summary
- **Supabase** for the database, login and row-level security
- **pandas** for the dashboard numbers
- **Streamlit Community Cloud** for the live link
- **ILMUcode** (Malaysia's AI coding platform) to write, test and debug the code during build week. 

## Privacy and security
- Phone numbers and long number strings are removed from chats before they reach the AI.
- The AI summary only receives totals, no customer names.
- Orders are stored in Supabase with row-level security: only logged-in, authorised users can read or write.
- Keys live in `.env` or Streamlit Secrets and are never committed to GitHub.

## Live link
🔗https://chat2order-dmricbtbwazytwwmpscszj.streamlit.app/
- For Login Page:
- Email: judge@chat2order.example
- Password: whoismyjudge123

## Demo Video
https://youtu.be/ovvZNHcarMQ

## Results

**AI accuracy test:** 29 test WhatsApp messages (Malay, English, Chinese and mixed) were run through the ILMU model. 29 out of 29 were extracted correctly (item, quantity, plan, delivery date, far area, paid). The tests cover changed orders, far-area customers and non-order messages. They were written by our team. Run `python accuracy_test.py` to repeat the test.

**Order summary for Y&Y Food (as of 7 Dec 2026, 18 orders):**

| Measure | Result |
|---|---|
| Orders | 18 |
| Meals ordered | 162 |
| Total order value | RM 2,589.00 |
| Payment received | RM 246.50 (9.5%) |
| Outstanding (9 unpaid orders) | RM 2,342.50 |
| Average order value | RM 143.83 |
| Orders finished | 4 |

| Plan | Orders | Meals | Value (RM) |
|---|---|---|---|
| Single day | 13 | 22 | 319.00 |
| 1 week | 2 | 20 | 290.00 |
| 1 month | 3 | 120 | 1,980.00 |

**What it found:** single-day orders are the most common, but the 3 monthly plans bring in about 76% of the order value. Only 9.5% of the value had been collected, and the biggest unpaid amounts are monthly plans. The app's summary suggests payment reminders or deposits before confirming deliveries.

**Special requests:** the Remark field recorded "Allergic with egg" and "Cannot eat dairy products", so the kitchen sees them on the order card and receipt.

**Proof of use:** add yt unlisted link here

## Files
| File | What it does |
|---|---|
| `app.py` | Login page, then joins the three tabs |
| `tab_add.py` | Tab 1: paste chats, AI extracts, check and save |
| `tab_orders.py` | Tab 2: order list, paid / done / far area, receipts |
| `dashboard.py` | Tab 3: meal plan totals (with postage), delivery schedule, preparation list, payments and the AI summary button |
| `ai_extract.py` | Calls the ILMU model, removes phone numbers, turns the AI's answer into clean orders |
| `menu.py` | The Y&Y menu (one item: box meal) |
| `summary.py` | AI summary of the orders |
| `receipt.py` | Prices, postage rules, Mon-Fri day counting and the receipt text |
| `db.py` | Supabase connection, login, save, read, update and delete |
| `debug_login.py` | Small script to test a login from the terminal |
| `accuracy_test.py` | Runs the AI on `sample_data/accuracy_cases.json` and reports the score |
| `sample_data/` | Fake test chats and expected answers (no real customer data) |
| `supabase_setup.sql` | Creates the orders table with row-level security |
| `supabase_update_plans.sql` | Adds the plan, end date, far-area and created-at columns |
| `supabase_policies.sql` | Row-level security policies for authorised users |

## Known limits
- The AI can misread unusual wording, so every order is checked by the seller before saving.
- Whether a customer is 5 km or more away is set by the seller (or when the chat says so), not measured on a map.
- Receipts are plain text files, not PDFs.

## Team
| Member | Part |
|---|---|
| Lee Lin Yao | AI: ILMU extraction, date and Chinese handling, accuracy tests |
| Lim Swee En | Data: database, login and security, dashboard |
| Chew Hui En | App and user: login page, order list, receipts, pricing rules, deployment, working with the seller |
