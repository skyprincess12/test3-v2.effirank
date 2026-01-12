-- ============================================================================
-- SUPABASE SQL SCHEMA FOR TLS APPLICATION v3.0.0 (ENHANCED EDITION)
-- ============================================================================
-- This schema is compatible with the enhanced tls_app v3.0.0
-- Supports adjustable KPI weights and new snapshot structure
-- Auto-cleanup function included (manual trigger required)
-- Run this in your Supabase SQL Editor

-- ============================================================================
-- 1. CREATE MAIN HISTORY TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS history_snapshots (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    date DATE NOT NULL,
    cost_weight INTEGER NOT NULL DEFAULT 50,
    lkg_weight INTEGER NOT NULL DEFAULT 50,
    rankings_df JSONB NOT NULL,
    top_location TEXT,
    created_by TEXT DEFAULT 'system',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Add indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_history_timestamp ON history_snapshots(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_history_date ON history_snapshots(date DESC);
CREATE INDEX IF NOT EXISTS idx_history_created_at ON history_snapshots(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_history_cost_weight ON history_snapshots(cost_weight);
CREATE INDEX IF NOT EXISTS idx_history_lkg_weight ON history_snapshots(lkg_weight);

-- Add comments
COMMENT ON TABLE history_snapshots IS 'Stores historical snapshots of TLS rankings with KPI weights';
COMMENT ON COLUMN history_snapshots.timestamp IS 'Snapshot creation timestamp';
COMMENT ON COLUMN history_snapshots.date IS 'Date for which the ranking was calculated';
COMMENT ON COLUMN history_snapshots.cost_weight IS 'Cost weight percentage (0-100)';
COMMENT ON COLUMN history_snapshots.lkg_weight IS 'LKGTC weight percentage (0-100)';
COMMENT ON COLUMN history_snapshots.rankings_df IS 'Complete rankings DataFrame as JSON';
COMMENT ON COLUMN history_snapshots.top_location IS 'Name of top-performing location';

-- ============================================================================
-- 2. CREATE FUNCTION FOR AUTOMATIC CLEANUP (DELETE RECORDS OLDER THAN 1 YEAR)
-- ============================================================================

CREATE OR REPLACE FUNCTION cleanup_old_history()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    -- Delete records older than 1 year
    DELETE FROM history_snapshots
    WHERE created_at < NOW() - INTERVAL '1 year';
    
    -- Get count of deleted rows
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- Log the cleanup
    RAISE NOTICE 'Cleaned up % old history records', deleted_count;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION cleanup_old_history() IS 'Deletes history records older than 1 year';

-- ============================================================================
-- 3. CREATE FUNCTION TO MANUALLY TRIGGER CLEANUP
-- ============================================================================

CREATE OR REPLACE FUNCTION manual_cleanup_history(months_to_keep INTEGER DEFAULT 12)
RETURNS TABLE(deleted_count INTEGER, message TEXT) AS $$
DECLARE
    rows_deleted INTEGER;
BEGIN
    -- Delete records older than specified months
    DELETE FROM history_snapshots
    WHERE created_at < NOW() - MAKE_INTERVAL(months => months_to_keep);
    
    GET DIAGNOSTICS rows_deleted = ROW_COUNT;
    
    RETURN QUERY SELECT rows_deleted, 
        format('Deleted %s records older than %s months', rows_deleted, months_to_keep);
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION manual_cleanup_history(INTEGER) IS 'Manually cleanup history older than specified months';

-- Example usage:
-- SELECT * FROM manual_cleanup_history(12);  -- Delete records older than 12 months
-- SELECT * FROM manual_cleanup_history(6);   -- Delete records older than 6 months

-- ============================================================================
-- 4. CREATE VIEW FOR RECENT HISTORY (LAST 30 DAYS)
-- ============================================================================

CREATE OR REPLACE VIEW recent_history AS
SELECT 
    id,
    timestamp,
    date,
    cost_weight,
    lkg_weight,
    rankings_df,
    top_location,
    created_by,
    created_at
FROM history_snapshots
WHERE created_at >= NOW() - INTERVAL '30 days'
ORDER BY created_at DESC;

COMMENT ON VIEW recent_history IS 'Shows history from the last 30 days';

-- ============================================================================
-- 5. CREATE VIEW FOR SUMMARY STATISTICS
-- ============================================================================

CREATE OR REPLACE VIEW history_stats AS
SELECT 
    COUNT(*) as total_records,
    MIN(created_at) as oldest_record,
    MAX(created_at) as newest_record,
    COUNT(CASE WHEN created_at >= NOW() - INTERVAL '7 days' THEN 1 END) as last_7_days,
    COUNT(CASE WHEN created_at >= NOW() - INTERVAL '30 days' THEN 1 END) as last_30_days,
    COUNT(CASE WHEN created_at >= NOW() - INTERVAL '90 days' THEN 1 END) as last_90_days,
    COUNT(CASE WHEN created_at < NOW() - INTERVAL '1 year' THEN 1 END) as older_than_1_year,
    AVG(cost_weight)::INTEGER as avg_cost_weight,
    AVG(lkg_weight)::INTEGER as avg_lkg_weight
FROM history_snapshots;

COMMENT ON VIEW history_stats IS 'Summary statistics for history records including KPI weights';

-- ============================================================================
-- 6. CREATE VIEW FOR KPI WEIGHT DISTRIBUTION
-- ============================================================================

CREATE OR REPLACE VIEW kpi_weight_distribution AS
SELECT 
    cost_weight,
    lkg_weight,
    COUNT(*) as snapshot_count,
    ARRAY_AGG(DISTINCT top_location) as top_locations
FROM history_snapshots
GROUP BY cost_weight, lkg_weight
ORDER BY snapshot_count DESC;

COMMENT ON VIEW kpi_weight_distribution IS 'Distribution of snapshots by KPI weight configuration';

-- ============================================================================
-- 7. CREATE FUNCTION TO GET HISTORY WITH PAGINATION
-- ============================================================================

CREATE OR REPLACE FUNCTION get_history_paginated(
    page_number INTEGER DEFAULT 1,
    page_size INTEGER DEFAULT 10
)
RETURNS TABLE(
    id BIGINT,
    timestamp TIMESTAMPTZ,
    date DATE,
    cost_weight INTEGER,
    lkg_weight INTEGER,
    rankings_df JSONB,
    top_location TEXT,
    total_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        h.id,
        h.timestamp,
        h.date,
        h.cost_weight,
        h.lkg_weight,
        h.rankings_df,
        h.top_location,
        COUNT(*) OVER() as total_count
    FROM history_snapshots h
    ORDER BY h.created_at DESC
    LIMIT page_size
    OFFSET (page_number - 1) * page_size;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_history_paginated(INTEGER, INTEGER) IS 'Get paginated history results';

-- ============================================================================
-- 8. CREATE TRIGGER TO UPDATE 'updated_at' AUTOMATICALLY
-- ============================================================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_history_updated_at
    BEFORE UPDATE ON history_snapshots
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 9. CREATE FUNCTION TO ARCHIVE OLD DATA (OPTIONAL - BEFORE DELETION)
-- ============================================================================

CREATE TABLE IF NOT EXISTS history_archive (
    LIKE history_snapshots INCLUDING ALL
);

COMMENT ON TABLE history_archive IS 'Archive of old history records before deletion';

CREATE OR REPLACE FUNCTION archive_old_history()
RETURNS INTEGER AS $$
DECLARE
    archived_count INTEGER;
BEGIN
    -- Move records older than 1 year to archive
    INSERT INTO history_archive
    SELECT * FROM history_snapshots
    WHERE created_at < NOW() - INTERVAL '1 year'
    ON CONFLICT (id) DO NOTHING;
    
    GET DIAGNOSTICS archived_count = ROW_COUNT;
    
    -- Delete from main table
    DELETE FROM history_snapshots
    WHERE created_at < NOW() - INTERVAL '1 year';
    
    RETURN archived_count;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION archive_old_history() IS 'Archives old records to history_archive before deletion';

-- ============================================================================
-- 10. ENABLE ROW LEVEL SECURITY (RLS)
-- ============================================================================

-- Enable RLS
ALTER TABLE history_snapshots ENABLE ROW LEVEL SECURITY;

-- Create policy for authenticated users to read all
CREATE POLICY "Users can read all history"
    ON history_snapshots FOR SELECT
    TO authenticated
    USING (true);

-- Create policy for authenticated users to insert
CREATE POLICY "Users can insert history"
    ON history_snapshots FOR INSERT
    TO authenticated
    WITH CHECK (true);

-- Create policy for authenticated users to delete
CREATE POLICY "Users can delete history"
    ON history_snapshots FOR DELETE
    TO authenticated
    USING (true);

-- ============================================================================
-- 11. GRANT PERMISSIONS
-- ============================================================================

-- Grant necessary permissions to authenticated users
GRANT SELECT, INSERT ON history_snapshots TO authenticated;
GRANT USAGE, SELECT ON SEQUENCE history_snapshots_id_seq TO authenticated;
GRANT DELETE ON history_snapshots TO authenticated;

-- Grant permissions on views
GRANT SELECT ON recent_history TO authenticated;
GRANT SELECT ON history_stats TO authenticated;
GRANT SELECT ON kpi_weight_distribution TO authenticated;

-- Grant permissions on archive table
GRANT SELECT ON history_archive TO authenticated;

-- ============================================================================
-- 12. VERIFICATION QUERIES
-- ============================================================================

-- Check table structure
SELECT 
    column_name, 
    data_type, 
    is_nullable,
    column_default
FROM information_schema.columns 
WHERE table_name = 'history_snapshots'
ORDER BY ordinal_position;

-- View current statistics
SELECT * FROM history_stats;

-- Test the connection
SELECT COUNT(*) as test_connection FROM history_snapshots;

-- ============================================================================
-- 13. USEFUL MAINTENANCE QUERIES
-- ============================================================================

-- Count records by month
SELECT 
    DATE_TRUNC('month', created_at) as month,
    COUNT(*) as record_count,
    AVG(cost_weight)::INTEGER as avg_cost_weight,
    AVG(lkg_weight)::INTEGER as avg_lkg_weight
FROM history_snapshots
GROUP BY month
ORDER BY month DESC;

-- Find most common KPI weight configurations
SELECT 
    cost_weight,
    lkg_weight,
    COUNT(*) as usage_count
FROM history_snapshots
GROUP BY cost_weight, lkg_weight
ORDER BY usage_count DESC
LIMIT 10;

-- Check storage size
SELECT 
    pg_size_pretty(pg_total_relation_size('history_snapshots')) as total_size,
    pg_size_pretty(pg_relation_size('history_snapshots')) as table_size,
    pg_size_pretty(pg_total_relation_size('history_snapshots') - pg_relation_size('history_snapshots')) as indexes_size;

-- Get recent activity
SELECT 
    date,
    cost_weight,
    lkg_weight,
    top_location,
    created_at
FROM history_snapshots
ORDER BY created_at DESC
LIMIT 10;

-- ============================================================================
-- SETUP COMPLETE! ✅
-- ============================================================================

-- Summary of what was created:
-- 1. ✅ Main table: history_snapshots (with KPI weight fields)
-- 2. ✅ Indexes for performance (including weight indexes)
-- 3. ✅ Cleanup function (call manually or schedule externally)
-- 4. ✅ Manual cleanup function with custom timeframe
-- 5. ✅ Recent history view (last 30 days)
-- 6. ✅ Statistics view (with KPI weight averages)
-- 7. ✅ KPI weight distribution view
-- 8. ✅ Pagination function
-- 9. ✅ Auto-update timestamp trigger
-- 10. ✅ Archive table and function
-- 11. ✅ Row level security policies
-- 12. ✅ Proper permissions

-- ============================================================================
-- MANUAL CLEANUP OPTIONS
-- ============================================================================

-- OPTION 1: Run cleanup manually in SQL Editor
-- Execute this periodically (e.g., monthly):
-- SELECT cleanup_old_history();

-- OPTION 2: Create a Supabase Edge Function
-- 1. Go to Supabase Dashboard > Edge Functions
-- 2. Create new function named 'cleanup-history'
-- 3. Add this code:
/*
import { serve } from 'https://deno.land/std@0.168.0/http/server.ts'
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2'

serve(async (req) => {
  const supabaseClient = createClient(
    Deno.env.get('SUPABASE_URL') ?? '',
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? ''
  )
  
  const { data, error } = await supabaseClient.rpc('cleanup_old_history')
  
  return new Response(
    JSON.stringify({ deleted: data, error: error }),
    { headers: { 'Content-Type': 'application/json' } }
  )
})
*/
-- 4. Deploy the function
-- 5. Schedule it using Supabase Cron (if available) or external scheduler

-- OPTION 3: Use GitHub Actions
-- Create .github/workflows/cleanup-supabase.yml in your repo:
/*
name: Cleanup Old Supabase History
on:
  schedule:
    - cron: '0 2 * * 0'  # Weekly on Sunday at 2 AM
  workflow_dispatch:  # Allow manual trigger

jobs:
  cleanup:
    runs-on: ubuntu-latest
    steps:
      - name: Cleanup old history
        run: |
          curl -X POST '${{ secrets.SUPABASE_URL }}/rest/v1/rpc/cleanup_old_history' \
            -H "apikey: ${{ secrets.SUPABASE_KEY }}" \
            -H "Authorization: Bearer ${{ secrets.SUPABASE_KEY }}" \
            -H "Content-Type: application/json"
*/

-- OPTION 4: Python script (run locally or on server)
/*
import os
from supabase import create_client

supabase = create_client(
    os.environ.get('SUPABASE_URL'),
    os.environ.get('SUPABASE_KEY')
)

result = supabase.rpc('cleanup_old_history').execute()
print(f"Deleted {result.data} old records")
*/

-- ============================================================================
-- COMPATIBILITY CHECK FOR v3.0.0
-- ============================================================================

-- ✅ Works with modules/database.py
-- ✅ Works with pages/ranking.py
-- ✅ Works with pages/history.py
-- ✅ Supports adjustable KPI weights (NEW)
-- ✅ All field names match
-- ✅ All data types compatible
-- ✅ All operations supported

-- Data structure saved by app:
-- {
--     'timestamp': '2026-01-12 10:30:45',
--     'date': '2026-01-12',
--     'cost_weight': 50,
--     'lkg_weight': 50,
--     'rankings_df': [{...}, {...}],
--     'top_location': 'DIRECT MILLSITE'
-- }

-- This matches the database table perfectly! ✅
