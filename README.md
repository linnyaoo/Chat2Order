# Ctrl Z Please - Order Assistant (ILMUcode: Jom Bina)

**Who it's for:** TODO - one line about your real seller.
**Problem:** Orders get lost in WhatsApp chats and the seller guesses what to prepare.

## What it does

- Paste WhatsApp messages and the AI turns them into orders
- Edit mistakes, mark orders paid or done
- Auto-generated receipt for every paid order
- Dashboard: meal plan breakdown, daily delivery schedule, preparation list, received and outstanding payments.
- AI summary: generates business insights and practical suggestions using the ILMU model.
- Secure login and database access through Supabase Authentication and RLS.

## Live link

TODO - paste the Streamlit link here.

## Results (fill in during the week)

- Time the seller spent organizing orders before: TODO
- Time with the app: TODO
- AI accuracy: TODO (for example 41 of 46 orders correct)
- Real orders entered by the seller: TODO

## Run it yourself (in VS Code)

1. Open this folder in VS Code and open the terminal.
2. Install libraries: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your keys.
4. For a new Supabase project:
   - Run `supabase_setup.sql`.
   - Run `supabase_update_plans.sql`.
   - Create authorised users in Supabase Authentication.
   - Replace the example UIDs in `supabase_policies.sql` and run it.
5. Run: `streamlit run app.py`
6. Log in using an authorised email and password.

## Files

- `app.py` - starts the web page and joins the three tabs together
- `tab_add.py` - Tab 1: paste chats, AI extracts orders, check and save
- `tab_orders.py` - Tab 2: order list, paid/done, receipts
- `dashboard.py` - meal plan analytics, payment tracking and preparation schedules.
- `ai_extract.py` - talks to the ILMU model (`call_ilmu`, `extract_orders`)
- `summary.py` - AI-generated business summary.
- `db.py` - database connection, authentication and CRUD operations.
- `receipt.py` - receipt generator
- `supabase_setup.sql` - creates the orders table.
- `supabase_policies.sql` - configures database access permissions.

## Team

Ctrl Z Please - TODO: add each member's name and part.

**Person 2 — Database & Data Analytics**

- Supabase database setup, authentication and RLS.
- CRUD operations and database testing.
- Business dashboard and meal plan analytics.
- AI Business Summary integration and testing.
