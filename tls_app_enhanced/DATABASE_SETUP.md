# Supabase Database Setup Guide - TLS App v3.0.0

## 🎯 Overview

This guide will help you set up Supabase database integration for the TLS Cost Input & Ranking System v3.0.0 Enhanced Edition.

## 📋 Prerequisites

- Supabase account (free tier works fine)
- Basic understanding of SQL
- Enhanced TLS App v3.0.0 installed

## 🚀 Quick Setup (5 Minutes)

### Step 1: Create Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Click "Start your project"
3. Create a new organization (if needed)
4. Create a new project
5. **Note down** your project URL and API key

### Step 2: Run SQL Schema

1. In Supabase dashboard, go to **SQL Editor**
2. Click **New Query**
3. Copy the entire contents of `supabase_schema_v3.sql`
4. Paste into the SQL editor
5. Click **Run** or press `Ctrl+Enter`
6. Wait for confirmation message

### Step 3: Configure App

1. Open `.streamlit/secrets.toml` in your TLS app
2. Add your Supabase credentials:

```toml
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-anon-public-key"
```

3. Save the file

### Step 4: Verify Connection

1. Start your TLS app: `streamlit run app.py`
2. Login to the app
3. Check sidebar - should show "🟢 Database Connected"
4. If you see "🟡 Local Storage Only", check your credentials

## ✅ Verification

### Test Database Connection

Run this in Supabase SQL Editor:

```sql
-- Should return 0 (no records yet)
SELECT COUNT(*) FROM history_snapshots;

-- Should show table structure
SELECT 
    column_name, 
    data_type 
FROM information_schema.columns 
WHERE table_name = 'history_snapshots'
ORDER BY ordinal_position;
```

### Test from App

1. Go to "Efficiency Ranking" page
2. Enter some location data (if not already done)
3. Adjust KPI weights
4. Click "Save Snapshot to History"
5. Should see: "✅ Snapshot saved to database and local storage!"

### Verify Data Saved

In Supabase SQL Editor:

```sql
-- Should show your saved snapshot
SELECT 
    id,
    date,
    cost_weight,
    lkg_weight,
    top_location,
    created_at
FROM history_snapshots
ORDER BY created_at DESC
LIMIT 5;
```

## 📊 Schema Details

### Main Table: `history_snapshots`

| Column | Type | Description |
|--------|------|-------------|
| id | BIGSERIAL | Primary key |
| timestamp | TIMESTAMPTZ | Snapshot creation time |
| date | DATE | Analysis date |
| cost_weight | INTEGER | Cost KPI weight (0-100) |
| lkg_weight | INTEGER | LKGTC KPI weight (0-100) |
| rankings_df | JSONB | Complete rankings data |
| top_location | TEXT | Best performing location |
| created_at | TIMESTAMPTZ | Record creation time |
| updated_at | TIMESTAMPTZ | Record update time |

### What Gets Saved

When you click "Save Snapshot" in the app, it saves:

```json
{
  "timestamp": "2026-01-12 10:30:45",
  "date": "2026-01-12",
  "cost_weight": 50,
  "lkg_weight": 50,
  "rankings_df": [
    {
      "Rank": 1,
      "Location": "DIRECT MILLSITE",
      "Region": "NORTH",
      "Total Cost": 15000.50,
      "LKGTC": 245.678,
      "Cost per LKG": 61.0234,
      "LKG per PHP": 0.01639,
      "KPI Score": 87.5
    },
    // ... more locations
  ],
  "top_location": "DIRECT MILLSITE"
}
```

## 🔧 Features

### 1. Auto-Cleanup (Optional)

Records older than 1 year are automatically deleted (if pg_cron is available).

**Check if auto-cleanup is scheduled:**
```sql
SELECT * FROM cron.job WHERE jobname = 'cleanup-old-tls-history';
```

**Manually run cleanup:**
```sql
SELECT cleanup_old_history();
```

### 2. Manual Cleanup

Delete records older than specific months:

```sql
-- Delete records older than 12 months
SELECT * FROM manual_cleanup_history(12);

-- Delete records older than 6 months
SELECT * FROM manual_cleanup_history(6);
```

### 3. Views for Analytics

**Recent history (last 30 days):**
```sql
SELECT * FROM recent_history;
```

**Statistics:**
```sql
SELECT * FROM history_stats;
```

**KPI weight distribution:**
```sql
SELECT * FROM kpi_weight_distribution;
```

### 4. Pagination

Get paginated results:

```sql
-- Page 1, 10 records per page
SELECT * FROM get_history_paginated(1, 10);

-- Page 2
SELECT * FROM get_history_paginated(2, 10);
```

## 📈 Analytics Queries

### Find Most Common KPI Configurations

```sql
SELECT 
    cost_weight,
    lkg_weight,
    COUNT(*) as usage_count
FROM history_snapshots
GROUP BY cost_weight, lkg_weight
ORDER BY usage_count DESC
LIMIT 10;
```

### Find Which Weights Work Best for a Location

```sql
SELECT 
    cost_weight,
    lkg_weight,
    COUNT(*) as times_on_top
FROM history_snapshots
WHERE top_location = 'DIRECT MILLSITE'
GROUP BY cost_weight, lkg_weight
ORDER BY times_on_top DESC;
```

### Monthly Snapshot Trends

```sql
SELECT 
    DATE_TRUNC('month', created_at) as month,
    COUNT(*) as snapshot_count,
    AVG(cost_weight)::INTEGER as avg_cost_weight,
    AVG(lkg_weight)::INTEGER as avg_lkg_weight
FROM history_snapshots
GROUP BY month
ORDER BY month DESC;
```

## 🔒 Security

### Row Level Security (RLS)

RLS is enabled to ensure:
- ✅ Authenticated users can read all history
- ✅ Authenticated users can insert snapshots
- ✅ Authenticated users can delete history
- ❌ Unauthenticated users have no access

### Permissions

Proper permissions are automatically granted to authenticated users.

## 🐛 Troubleshooting

### Issue: "Database Connected" not showing

**Solution:**
1. Verify `SUPABASE_URL` and `SUPABASE_KEY` in secrets.toml
2. Check internet connection
3. Verify Supabase project is active
4. Check app logs: `~/.tls_app_data/app.log`

### Issue: Can't save snapshots to database

**Solution:**
1. Check if table exists:
   ```sql
   SELECT EXISTS (
       SELECT FROM information_schema.tables 
       WHERE table_name = 'history_snapshots'
   );
   ```
2. Verify RLS policies are created
3. Check API key has proper permissions
4. Look for errors in Supabase logs

### Issue: pg_cron not available

**Solution:**
This is normal on Supabase free tier. Options:
1. Run `SELECT cleanup_old_history();` manually
2. Use Supabase Edge Functions
3. Set up GitHub Actions (see schema file)

### Issue: Slow queries

**Solution:**
1. Check indexes are created:
   ```sql
   SELECT indexname, indexdef 
   FROM pg_indexes 
   WHERE tablename = 'history_snapshots';
   ```
2. Run VACUUM ANALYZE:
   ```sql
   VACUUM ANALYZE history_snapshots;
   ```

## 💾 Data Management

### Backup Data

```sql
-- Export to JSON
SELECT jsonb_agg(row_to_json(h.*))
FROM history_snapshots h;
```

### Restore Data

```sql
-- Import from JSON array
INSERT INTO history_snapshots (timestamp, date, cost_weight, lkg_weight, rankings_df, top_location)
SELECT 
    (data->>'timestamp')::TIMESTAMPTZ,
    (data->>'date')::DATE,
    (data->>'cost_weight')::INTEGER,
    (data->>'lkg_weight')::INTEGER,
    data->'rankings_df',
    data->>'top_location'
FROM jsonb_array_elements('[...]'::JSONB) AS data;
```

### Archive Old Data

```sql
-- Archive records older than 1 year
SELECT archive_old_history();

-- View archived data
SELECT * FROM history_archive ORDER BY created_at DESC LIMIT 10;
```

## 📱 Integration with App

### DatabaseManager Methods

The app uses these methods:

```python
# Check connection
db_manager.is_connected()  # Returns True/False

# Save snapshot
db_manager.save_snapshot(snapshot_data)  # Returns True/False

# Get all history
history = db_manager.get_all_history()  # Returns list

# Delete all history
db_manager.delete_all_history()  # Returns True/False

# Get count
count = db_manager.get_history_count()  # Returns integer
```

### Local + Database Sync

The app uses a hybrid approach:
1. **Local storage**: Fast access, works offline
2. **Database**: Backup, sync across devices
3. **Both updated**: When database is available

## 🎓 Best Practices

1. **Regular Backups**: Export data monthly
2. **Monitor Size**: Check storage usage in Supabase dashboard
3. **Clean Old Data**: Run cleanup quarterly
4. **Test Queries**: Verify in SQL editor before production
5. **Use Views**: Leverage pre-built views for common queries

## 📞 Support

### Common Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Supabase SQL Editor](https://supabase.com/docs/guides/database)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

### App Logs

Check logs for detailed errors:
```bash
cat ~/.tls_app_data/app.log
```

## ✨ Advanced Features

### Custom Analytics

Create your own views:

```sql
CREATE VIEW my_custom_analytics AS
SELECT 
    date,
    cost_weight,
    lkg_weight,
    top_location,
    (rankings_df->0->>'KPI Score')::NUMERIC as top_kpi_score
FROM history_snapshots
WHERE date >= NOW() - INTERVAL '90 days';
```

### Triggers

Add custom triggers for notifications:

```sql
CREATE OR REPLACE FUNCTION notify_new_snapshot()
RETURNS TRIGGER AS $$
BEGIN
    -- Add your notification logic here
    RAISE NOTICE 'New snapshot saved for date %', NEW.date;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER snapshot_notification
    AFTER INSERT ON history_snapshots
    FOR EACH ROW
    EXECUTE FUNCTION notify_new_snapshot();
```

## 🎉 Summary

✅ Schema compatible with TLS App v3.0.0
✅ Supports adjustable KPI weights
✅ Auto-cleanup included
✅ Analytics views ready
✅ RLS enabled for security
✅ Pagination supported
✅ Archive functionality included

You're all set! The database is now fully integrated with your enhanced TLS application.
