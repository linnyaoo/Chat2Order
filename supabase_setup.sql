-- -- Run this once in Supabase: SQL Editor -> New query -> paste -> Run
-- create table orders (
--   id bigint generated always as identity primary key,
--   customer_name text,
--   item text,
--   quantity integer,
--   pickup_date date,
--   unit_price numeric default 0,
--   paid boolean default false,
--   done boolean default false
-- );

-- Create orders table
CREATE TABLE public.orders (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_name TEXT NOT NULL,
    item TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    pickup_date DATE NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL DEFAULT 0
        CHECK (unit_price >= 0),
    paid BOOLEAN NOT NULL DEFAULT FALSE,
    done BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Enable Row Level Security
ALTER TABLE public.orders ENABLE ROW LEVEL SECURITY;

-- Prevent unauthorised API access
REVOKE ALL ON TABLE public.orders FROM anon;

-- Grant permissions to authenticated users
GRANT SELECT, INSERT, UPDATE
ON TABLE public.orders TO authenticated;