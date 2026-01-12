# Changelog - TLS System

## Version 3.0.0 (2026-01-12) - Enhanced Edition

### 🎉 Major Features

#### 1. Persistent Cookie-Based Login
- **Remember Me Checkbox**: Users can opt to stay logged in for 30 days
- **Auto-Login**: Automatic authentication on app restart if cookie is valid
- **Secure Storage**: Encrypted cookie storage with HMAC verification
- **Cookie Management**: Automatic expiration and cleanup
- **Files**: 
  - `modules/auth.py` - Enhanced authentication module
  - `config.py` - Cookie configuration

#### 2. Multi-User Support (2 Accounts)
- **User Roles**: Admin and User roles with different permissions
- **Flexible Configuration**: Easy to add more users via secrets.toml
- **Default Accounts**:
  - Admin: `admin` / `admin123`
  - User: `user` / `user123`
- **Role Display**: User role shown in sidebar
- **Files**:
  - `modules/secrets_loader.py` - Multi-user configuration
  - `pages/login.py` - Enhanced login page
  - `pages/account.py` - Account management

#### 3. Adjustable KPI Scoring Sliders
- **Weight Options**: 0%, 25%, 50%, 75%, 100% for both Cost and LKGTC
- **Real-Time Calculation**: Rankings update immediately when sliders change
- **Flexible Prioritization**:
  - Cost-focused: Prioritize minimizing costs
  - LKGTC-focused: Prioritize maximizing LKGTC per PHP
  - Balanced: Equal importance to both metrics
- **Visual Feedback**: Slider shows current percentage selection
- **Saved State**: Weights persist during session
- **Files**:
  - `utils/kpi_calculator.py` - Enhanced calculator with weight support
  - `pages/ranking.py` - Ranking page with sliders
  - `config.py` - KPI slider configuration

#### 4. Responsive Weather Integration
- **Location Selection**: Dropdown to choose weather location
- **Date Picker**: Select specific date for weather data
- **Real-Time Data**: Current temperature, humidity, wind speed, conditions
- **Multiple Locations**: Support for multiple pre-configured locations
- **Optional Feature**: Works with or without API key
- **Files**:
  - `modules/weather_api.py` - Weather API integration
  - `pages/cost_input.py` - Weather in cost input
  - `pages/ranking.py` - Weather in rankings
  - `pages/weather_dashboard.py` - Dedicated weather page

#### 5. Enhanced Modular Architecture
- **Clear Separation**: Each feature in its own module
- **Easy Troubleshooting**: Find and fix issues quickly
- **Reusable Components**: Shared utilities across pages
- **Organized Structure**:
  - `modules/` - Core functionality
  - `pages/` - UI pages
  - `utils/` - Helper functions
  - `config.py` - Centralized configuration

### 🔧 Technical Improvements

#### Code Organization
- **Modular Design**: Clean separation of concerns
- **Error Boundaries**: Graceful error handling per page
- **Logging**: Comprehensive logging throughout
- **Caching**: Resource caching for performance
- **Type Hints**: Better code documentation

#### User Experience
- **Responsive UI**: Works on different screen sizes
- **Visual Feedback**: Clear success/error messages
- **Loading States**: User knows when operations are in progress
- **Help Text**: Tooltips and hints throughout
- **Professional Design**: Clean, modern interface

#### Data Management
- **Local Persistence**: JSON file storage
- **Optional Database**: Supabase integration
- **Data Validation**: Input validation and error checking
- **Backup**: Automatic data persistence

### 📁 New Files

```
tls_app_enhanced/
├── app.py                          # ✨ Enhanced main app
├── config.py                       # ✨ Enhanced configuration
├── README.md                       # ✨ Comprehensive documentation
├── QUICKSTART.md                   # ✨ Quick start guide
├── CHANGELOG.md                    # ✨ This file
├── requirements.txt                # Updated dependencies
│
├── .streamlit/
│   └── secrets.toml.example        # ✨ Configuration template
│
├── modules/
│   ├── auth.py                     # ✨ Cookie-based auth
│   ├── secrets_loader.py           # ✨ Multi-user support
│   ├── database.py                 # Database manager
│   └── weather_api.py              # Weather API
│
├── pages/
│   ├── login.py                    # ✨ Enhanced login
│   ├── ranking.py                  # ✨ KPI sliders
│   ├── cost_input.py               # ✨ Weather integration
│   ├── account.py                  # ✨ Account page
│   ├── cost_analysis.py            # Cost analysis
│   ├── weather_dashboard.py        # Weather dashboard
│   └── history.py                  # History viewer
│
└── utils/
    ├── kpi_calculator.py           # ✨ Adjustable weights
    ├── session_manager.py          # Session management
    ├── data_persistence.py         # Data storage
    └── date_helpers.py             # Date utilities
```

### 🐛 Bug Fixes
- Fixed session state initialization issues
- Improved error handling in all modules
- Fixed ranking calculation edge cases
- Corrected date handling across timezones
- Fixed cookie expiration logic

### 📈 Performance Improvements
- Resource caching for managers
- Optimized ranking calculations
- Reduced redundant API calls
- Faster page load times

### 🔒 Security Enhancements
- Secure cookie storage with HMAC
- Password protection for sensitive operations
- Role-based access control
- Input validation and sanitization

### 📝 Documentation
- Comprehensive README.md
- Quick start guide (QUICKSTART.md)
- Inline code documentation
- Example secrets.toml template
- This detailed changelog

### 🎨 UI/UX Improvements
- Modern, professional design
- Clear visual hierarchy
- Consistent styling
- Responsive layouts
- Helpful tooltips and hints
- User role badge in sidebar
- Better error messages

## Migration from v2.1.0

### What's New
1. Login now has "Remember me" checkbox
2. Rankings page has KPI weight sliders
3. Weather sections allow location and date selection
4. Support for 2 user accounts (was single user)
5. Better organized code structure

### Configuration Changes
```toml
# OLD (v2.1.0)
USERNAME = "admin"
PASSWORD = "admin123"

# NEW (v3.0.0)
[USERS.admin]
password = "admin123"
role = "admin"

[USERS.user]
password = "user123"
role = "user"
```

### Data Compatibility
- All existing location data is compatible
- History snapshots now include KPI weights
- Cookie file is new (won't affect existing data)

## Version 2.1.0 (Previous)
- Basic modular architecture
- Single user authentication
- Fixed KPI weights (50/50)
- Basic weather integration
- Supabase support
- History snapshots

## Future Enhancements (Roadmap)

### Planned Features
- [ ] Export rankings to Excel
- [ ] Bulk data import from CSV
- [ ] Advanced filtering options
- [ ] Custom date ranges for analysis
- [ ] Email notifications
- [ ] Mobile app version
- [ ] More granular role permissions
- [ ] Data backup/restore
- [ ] Audit log
- [ ] Custom KPI formulas

### Under Consideration
- [ ] Machine learning predictions
- [ ] Real-time collaboration
- [ ] API endpoints
- [ ] Dark mode theme
- [ ] Multi-language support

---

**Note**: This version focuses on enhancing the existing functionality with better user experience, more flexibility, and easier maintenance. All changes maintain backward compatibility with existing data.
