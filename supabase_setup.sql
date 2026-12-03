-- OWNER: Person 2
-- Run this file once when setting up a new Supabase project.

-- 1. Create orders table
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

-- 2. Enable Row Level Security
ALTER TABLE public.orders ENABLE ROW LEVEL SECURITY;

-- 3. Prevent unauthorised API access
REVOKE ALL ON TABLE public.orders FROM anon;

-- 4. Grant CRUD permissions to authenticated users
GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE public.orders TO authenticated;

-- 5. Configure RLS policies
-- Create authorised users in Supabase Authentication.
-- Then follow the instructions in supabase_policies.sql.