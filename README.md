# Ctrl Z Please - Order Assistant (ILMUcode: Jom Bina)

**Who it's for:** TODO - one line about your real seller.
**Problem:** Orders get lost in WhatsApp chats and the seller guesses what to prepare.

## What it does
- Paste WhatsApp messages and the AI turns them into orders
- Edit mistakes, mark orders paid or done
- Auto-generated receipt for every paid order
- Dashboard: best sellers, orders per day, what to prepare, who hasn't paid
- AI summary: a short plain-language summary of the orders

## Live link
TODO - paste the Streamlit link here.

## Results (fill in during the week)
- Time the seller spent organizing orders before: TODO
- Time with the app: TODO
- AI accuracy: 29 of 29 test messages correct (100%), covering Malay, English, Chinese and mixed-language orders, changed orders, far-area customers and non-order messages. Run `python accuracy_test.py` to check.
- Real orders entered by the seller: TODO

## Run it yourself (in VS Code)
1. Open this folder in VS Code and open the terminal (Ctrl + `).
2. Install libraries: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your keys.
4. In Supabase, run `supabase_setup.sql` once in the SQL Editor.
5. Run: `streamlit run app.py`

## Files
- `app.py` - starts the web page and joins the three tabs together
- `tab_add.py` - Tab 1: paste chats, AI extracts orders, check and save
- `tab_orders.py` - Tab 2: order list, paid/done, receipts
- `dashboard.py` - Tab 3: charts, numbers, AI summary button
- `ai_extract.py` - talks to the ILMU model (`call_ilmu`, `extract_orders`)
- `summary.py` - AI summary of the orders
- `db.py` - saves and reads orders (Supabase)
- `receipt.py` - receipt generator
- `supabase_setup.sql` - creates the orders table

## Team
Ctrl Z Please - TODO: add each member's name and part.
