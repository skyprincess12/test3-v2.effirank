# 🚀 Quick Start Guide - TLS System v3.0.0

## ⚡ Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Secrets
Create `.streamlit/secrets.toml`:
```toml
[USERS.admin]
password = "admin123"
role = "admin"

[USERS.user]
password = "user123"
role = "user"

HISTORY_DELETE_PASSCODE = "delete123"

# Optional: Add weather API key
OPENWEATHER_API_KEY = "your-key-here"
```

### Step 3: Run Application
```bash
streamlit run app.py
```

### Step 4: Login
- Username: `admin`
- Password: `admin123`
- Check "Remember me" to stay logged in

## 🎯 Key Features to Try

### 1. Enter Cost Data
- Go to "Cost Input" page
- Select a location
- Enter TLS Opn, Drivers, Fuel data
- Click "Save Data"

### 2. Adjust KPI Weights
- Go to "Efficiency Ranking" page
- Use sliders to set:
  - Cost Weight (0-100%)
  - LKGTC Weight (0-100%)
- Click "Recalculate Rankings"

### 3. View Weather (if configured)
- Select location from dropdown
- Choose date
- View real-time weather data

### 4. Save Snapshots
- After viewing rankings
- Click "Save Snapshot to History"
- View in "History" page

## 🔧 Common Configurations

### Cost-Focused Ranking
- Cost: 75%
- LKGTC: 25%

### Balanced Ranking
- Cost: 50%
- LKGTC: 50%

### LKGTC-Focused Ranking
- Cost: 25%
- LKGTC: 75%

## 📱 Navigation

- **Cost Input**: Enter location cost data
- **Efficiency Ranking**: View rankings with adjustable weights
- **Cost Analysis**: Detailed cost breakdowns
- **Weather Dashboard**: Real-time weather
- **History**: View saved snapshots
- **Account**: Logout and manage profile

## 🔐 Default Accounts

| Username | Password  | Role  |
|----------|-----------|-------|
| admin    | admin123  | Admin |
| user     | user123   | User  |

## 💡 Tips

1. **Persistent Login**: Check "Remember me" to stay logged in for 30 days
2. **Real-time Updates**: Rankings update immediately when weights change
3. **Weather Integration**: Optional but enhances decision-making
4. **History**: Save important snapshots for comparison
5. **Modular**: Easy to troubleshoot - each feature is in its own file

## ⚠️ Troubleshooting

### Can't Login?
- Check username/password spelling
- Try clearing browser cache
- Check `~/.tls_app_data/auth_cookies.json`

### Rankings Not Showing?
- Enter cost data first in "Cost Input"
- Ensure at least one location has data
- Click "Recalculate Rankings"

### Weather Not Working?
- Add `OPENWEATHER_API_KEY` to secrets
- Check internet connection
- Verify API key is valid

## 📁 File Locations

- **Data**: `~/.tls_app_data/locations_data.json`
- **History**: `~/.tls_app_data/history_snapshots.json`
- **Cookies**: `~/.tls_app_data/auth_cookies.json`
- **Logs**: `~/.tls_app_data/app.log`

## 🎉 Ready to Go!

You're all set! Start by:
1. Logging in
2. Entering some location data
3. Adjusting KPI weights
4. Viewing your custom rankings

Enjoy using the TLS System! 🚛
