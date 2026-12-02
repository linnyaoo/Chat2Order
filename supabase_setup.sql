-- Run this once in Supabase: SQL Editor -> New query -> paste -> Run
create table orders (
  id bigint generated always as identity primary key,
  customer_name text,
  item text,
  quantity integer,
  pickup_date date,
  unit_price numeric default 0,
  paid boolean default false,
  done boolean default false
);
