# TLS Cost Input & Ranking System v3.0.0

## 🚀 Enhanced Features

### New in Version 3.0.0

1. **Persistent Cookie-Based Login**
   - "Remember Me" checkbox for automatic login
   - Sessions persist for 30 days
   - Secure cookie-based authentication

2. **Multi-User Support**
   - 2 user accounts (Admin & User roles)
   - Role-based access control
   - Configurable user credentials

3. **Adjustable KPI Scoring Sliders**
   - Cost Weight: 0%, 25%, 50%, 75%, 100%
   - LKGTC Weight: 0%, 25%, 50%, 75%, 100%
   - Real-time ranking recalculation
   - Customizable scoring priorities

4. **Responsive Weather Integration**
   - Select location from dropdown
   - Choose date for weather data
   - Real-time weather updates
   - Temperature, humidity, and conditions display

5. **Modular Architecture**
   - Easy troubleshooting
   - Clean separation of concerns
   - Reusable components

## 📁 Project Structure

```
tls_app_enhanced/
├── app.py                          # Main application entry point
├── config.py                       # Configuration and constants
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── modules/                        # Core modules
│   ├── __init__.py
│   ├── auth.py                    # Authentication with cookies
│   ├── database.py                # Database manager
│   ├── secrets_loader.py          # Secrets management
│   └── weather_api.py             # Weather API integration
│
├── pages/                          # Application pages
│   ├── __init__.py
│   ├── login.py                   # Login page (with Remember Me)
│   ├── cost_input.py              # Cost input with weather
│   ├── ranking.py                 # Rankings with KPI sliders
│   ├── cost_analysis.py           # Cost analysis charts
│   ├── weather_dashboard.py       # Weather dashboard
│   ├── history.py                 # Snapshot history
│   └── account.py                 # User account management
│
└── utils/                          # Utility functions
    ├── __init__.py
    ├── data_persistence.py        # Data storage utilities
    ├── date_helpers.py            # Date handling utilities
    ├── kpi_calculator.py          # KPI calculations (with weights)
    └── session_manager.py         # Session state management
```

## 🔧 Installation

### Prerequisites
- Python 3.8+
- pip

### Setup Steps

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure secrets** (create `.streamlit/secrets.toml`)
```toml
# User Accounts
[USERS.admin]
password = "admin123"
role = "admin"

[USERS.user]
password = "user123"
role = "user"

# History Delete Passcode
HISTORY_DELETE_PASSCODE = "delete123"

# Supabase (Optional)
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-key"

# OpenWeather API (Optional)
OPENWEATHER_API_KEY = "your-openweather-api-key"

# Weather Locations (Optional)
[WEATHER_LOCATIONS.Bacolod]
lat = 10.6764
lon = 122.9503

[WEATHER_LOCATIONS.Silay]
lat = 10.7987
lon = 122.9750

# Cookie Secret (Optional)
COOKIE_SECRET = "your-secret-key"
```

3. **Run the application**
```bash
streamlit run app.py
```

## 🎯 Usage Guide

### Login
1. Enter username and password
2. Check "Remember me for 30 days" for persistent login
3. Click "Login"

**Default Credentials:**
- Admin: `admin` / `admin123`
- User: `user` / `user123`

### Cost Input
1. Select weather location (optional)
2. Choose date for weather data
3. Select a location from dropdown
4. Enter cost data (TLS Opn, Drivers, Fuel, etc.)
5. Click "Save Data"

### Efficiency Ranking
1. Select date for analysis
2. Adjust KPI weights using sliders:
   - **Cost Weight**: Importance of cost efficiency (0-100%)
   - **LKGTC Weight**: Importance of LKGTC per PHP (0-100%)
3. Click "Recalculate Rankings" to update
4. View rankings table and charts
5. Save snapshot to history

### KPI Weight Examples
- **Cost Priority**: Cost 75%, LKGTC 25% (focus on minimizing costs)
- **Balanced**: Cost 50%, LKGTC 50% (equal importance)
- **LKGTC Priority**: Cost 25%, LKGTC 75% (focus on maximizing LKGTC)
- **Cost Only**: Cost 100%, LKGTC 0%
- **LKGTC Only**: Cost 0%, LKGTC 100%

## 🔐 Security Features

- Secure password authentication
- Encrypted cookie storage
- Session expiration (30 days)
- Role-based access control
- Password-protected history deletion

## 📊 Data Persistence

### Local Storage
- Locations data: `~/.tls_app_data/locations_data.json`
- History: `~/.tls_app_data/history_snapshots.json`
- Cookies: `~/.tls_app_data/auth_cookies.json`
- Logs: `~/.tls_app_data/app.log`

### Database (Supabase - Optional)
- Configure `SUPABASE_URL` and `SUPABASE_KEY` in secrets
- Automatic sync with local storage

## 🌤️ Weather Integration

### Setup
1. Get API key from [OpenWeatherMap](https://openweathermap.org/api)
2. Add `OPENWEATHER_API_KEY` to secrets.toml
3. Configure locations with latitude/longitude

### Features
- Real-time weather data
- Location-based forecasts
- Date selection for historical data
- Temperature, humidity, wind speed, conditions

## 🐛 Troubleshooting

### Common Issues

**Login not persisting:**
- Check `~/.tls_app_data/auth_cookies.json` exists
- Verify cookie expiration date
- Clear cookies and login again

**Weather not loading:**
- Verify `OPENWEATHER_API_KEY` in secrets
- Check internet connection
- Ensure location coordinates are correct

**Rankings not updating:**
- Click "Recalculate Rankings" button
- Verify location data is entered
- Check KPI weight sliders

**Database connection issues:**
- Verify Supabase credentials
- App will use local storage as fallback
- Check internet connection

### Error Logs
Check `~/.tls_app_data/app.log` for detailed error messages

## 📈 Version History

### v3.0.0 (2026-01-12)
- ✨ Added persistent cookie-based login
- ✨ Added 2 user accounts (Admin/User)
- ✨ Added adjustable KPI weight sliders
- ✨ Enhanced weather integration with date selection
- ✨ Improved modular architecture
- 🐛 Various bug fixes and improvements

### v2.1.0
- Previous version from modular_app.zip

## 🤝 Contributing

This is a modular application designed for easy maintenance:

1. **Adding new pages**: Create file in `pages/` directory
2. **Adding new calculations**: Modify `utils/kpi_calculator.py`
3. **Adding new modules**: Create file in `modules/` directory
4. **Modifying UI**: Edit `config.py` CSS section

## 📝 License

Internal use only.

## 📧 Support

For issues or questions, check the error logs or contact the development team.
