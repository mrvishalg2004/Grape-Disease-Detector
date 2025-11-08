-- ============================================
-- Setup Storage Bucket for Images
-- ============================================
-- Run this SQL in your Supabase SQL Editor after creating the table

-- 1. Create storage bucket (if you want to store images separately)
INSERT INTO storage.buckets (id, name, public)
VALUES ('road2tech', 'road2tech', true)
ON CONFLICT (id) DO NOTHING;

-- 2. Drop existing policies if any (to avoid conflicts)
DROP POLICY IF EXISTS "Allow public uploads to road2tech bucket" ON storage.objects;
DROP POLICY IF EXISTS "Allow public downloads from road2tech bucket" ON storage.objects;
DROP POLICY IF EXISTS "Allow public deletes from road2tech bucket" ON storage.objects;

-- 3. Create policy to allow public uploads
CREATE POLICY "Allow public uploads to road2tech bucket"
ON storage.objects
FOR INSERT
TO public
WITH CHECK (bucket_id = 'road2tech');

-- 4. Create policy to allow public downloads
CREATE POLICY "Allow public downloads from road2tech bucket"
ON storage.objects
FOR SELECT
TO public
USING (bucket_id = 'road2tech');

-- 5. Optional: Create policy to allow public deletes (be careful with this)
-- CREATE POLICY "Allow public deletes from road2tech bucket"
-- ON storage.objects
-- FOR DELETE
-- TO public
-- USING (bucket_id = 'road2tech');

-- ============================================
-- Verification
-- ============================================

-- Check if bucket exists
SELECT * FROM storage.buckets WHERE id = 'road2tech';

-- Check bucket policies
SELECT *
FROM pg_policies
WHERE tablename = 'objects'
AND schemaname = 'storage';
