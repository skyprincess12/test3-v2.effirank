# Quick Database Setup - TLS App v3.0.0

## ⚡ 3-Minute Setup

### Step 1: Run SQL Schema (2 minutes)

1. Go to your [Supabase Dashboard](https://supabase.com/dashboard)
2. Select your project
3. Click **SQL Editor** in the left sidebar
4. Click **New Query**
5. Copy **ALL** contents from `supabase_schema_v3_fixed.sql`
6. Paste into the editor
7. Click **Run** (or press `Ctrl/Cmd + Enter`)
8. Wait for "Success. No rows returned" message

### Step 2: Get Your Credentials (30 seconds)

1. In Supabase Dashboard, go to **Project Settings** (gear icon)
2. Click **API** in the left menu
3. Copy these two values:
   - **Project URL** (looks like: `https://xxxxx.supabase.co`)
   - **anon public** key (under "Project API keys")

### Step 3: Configure App (30 seconds)

1. Open `.streamlit/secrets.toml` in your TLS app folder
2. Add these lines (replace with your actual values):

```toml
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-anon-public-key-here"
```

3. Save the file

### Step 4: Test (1 minute)

1. Start your app: `streamlit run app.py`
2. Login with `admin` / `admin123`
3. Check sidebar - should say **"🟢 Database Connected"**
4. Go to **Efficiency Ranking** page
5. Click **"Save Snapshot to History"**
6. Should see: **"✅ Snapshot saved to database and local storage!"**

## ✅ Verification

Run this in Supabase SQL Editor to see your saved data:

```sql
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

## 🔧 Optional: Schedule Auto-Cleanup

Since Supabase free tier doesn't have pg_cron, you can:

### Option A: Manual Cleanup (easiest)

Run this in SQL Editor once per month:

```sql
SELECT cleanup_old_history();
```

### Option B: Supabase Edge Function

Create a scheduled function to run cleanup automatically. See `DATABASE_SETUP.md` for detailed instructions.

### Option C: GitHub Actions

Add a workflow file to run cleanup weekly. See the SQL file comments for example code.

## ❌ Troubleshooting

### "Database Connected" not showing?
- Double-check `SUPABASE_URL` and `SUPABASE_KEY` are correct
- Make sure there are no extra quotes or spaces
- Restart the app

### Can't save snapshots?
- Verify the SQL schema ran successfully
- Check Supabase logs: Dashboard > Logs > Database
- Make sure RLS policies are enabled

### Need to delete all data?
```sql
DELETE FROM history_snapshots;
```

## 📚 More Info

See `DATABASE_SETUP.md` for:
- Advanced analytics queries
- Custom views
- Archiving strategies
- Performance optimization

---

**That's it!** Your database is now connected and syncing automatically. 🎉
