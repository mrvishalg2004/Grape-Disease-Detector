-- ============================================
-- Supabase Table Setup for Grape Disease Detection
-- ============================================
-- Run this SQL in your Supabase SQL Editor
-- Dashboard → SQL Editor → New Query

-- 1. Drop table if exists (fresh start)
DROP TABLE IF EXISTS predictions CASCADE;

-- 2. Create the predictions table
CREATE TABLE predictions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    disease TEXT NOT NULL,
    confidence FLOAT NOT NULL,
    timestamp BIGINT NOT NULL,
    image_url TEXT,
    image_b64 TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Create indexes
CREATE INDEX idx_predictions_timestamp ON predictions(timestamp DESC);
CREATE INDEX idx_predictions_disease ON predictions(disease);

-- 4. Enable Row Level Security (RLS)
ALTER TABLE predictions ENABLE ROW LEVEL SECURITY;

-- 5. Create policies for public access
CREATE POLICY "Allow public read access" 
ON predictions 
FOR SELECT 
TO public
USING (true);

CREATE POLICY "Allow public insert access" 
ON predictions 
FOR INSERT 
TO public
WITH CHECK (true);
