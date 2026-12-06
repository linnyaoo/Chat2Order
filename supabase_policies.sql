-- OWNER: Person 2
-- Row Level Security policies for Chat2Order.
--
-- SETUP INSTRUCTIONS:
-- 1. Run supabase_setup.sql first.
-- 2. Create users in Supabase Authentication.
-- 3. Replace the example UUIDs below with authorised user UIDs.
-- 4. Run this file in the Supabase SQL Editor.
-- 5. Do not publish real user UIDs in the public repository.

BEGIN;

-- 1. SELECT: Read orders
CREATE POLICY "Allow authorised user to read orders"
ON public.orders
FOR SELECT
TO authenticated
USING (
    auth.uid() IN (
        '00000000-0000-0000-0000-000000000001',
        '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000003'
    )
);

-- 2. INSERT: Save orders
CREATE POLICY "Allow authorised user to insert orders"
ON public.orders
FOR INSERT
TO authenticated
WITH CHECK (
    auth.uid() IN (
        '00000000-0000-0000-0000-000000000001',
        '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000003'
    )
);

-- 3. UPDATE: Edit orders, mark paid and mark done
CREATE POLICY "Allow authorised user to update orders"
ON public.orders
FOR UPDATE
TO authenticated
USING (
    auth.uid() IN (
        '00000000-0000-0000-0000-000000000001',
        '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000003'
    )
)
WITH CHECK (
    auth.uid() IN (
        '00000000-0000-0000-0000-000000000001',
        '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000003'
    )
);

-- 4. DELETE: Only unpaid and incomplete orders
CREATE POLICY "Allow authorised user to delete orders"
ON public.orders
FOR DELETE
TO authenticated
USING (
    auth.uid() IN (
        '00000000-0000-0000-0000-000000000001',
        '00000000-0000-0000-0000-000000000002',
        '00000000-0000-0000-0000-000000000003'
    )
    AND paid = FALSE
    AND done = FALSE
);

COMMIT;