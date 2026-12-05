-- Run this ONCE in Supabase: SQL Editor -> New query -> paste -> Run
-- Run it AFTER supabase_setup.sql. Safe to run twice.
-- Adds the week / month plan columns for Y&Y Food (Mon-Fri meals).

-- plan is one of: 'single', 'week', 'month'
alter table orders add column if not exists plan text default 'single';

-- last day of the plan (pickup_date is the first day). Can stay empty.
alter table orders add column if not exists end_date date;

-- true = customer is 5 km or more from the shop, so postage (RM3 per box) is added
alter table orders add column if not exists far_area boolean default false;

-- when the order was saved (used on the receipt)
alter table orders add column if not exists created_at timestamptz default now();
