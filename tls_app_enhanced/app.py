# app.py - Main Application Entry Point
"""
TLS Cost Input & Ranking System
Version 3.0.0 - Enhanced Edition

Features:
- Persistent cookie-based login (Remember Me)
- 2 user accounts (admin/user)
- Adjustable KPI scoring sliders (0%, 25%, 50%, 75%, 100%)
- Responsive weather integration
- Modular architecture for easy troubleshooting
"""

import streamlit as st
import sys
import traceback
from datetime import datetime

# Configuration and Constants
from config import PAGE_CONFIG, APP_CSS, APP_VERSION, logger

# Core Modules
from modules.secrets_loader import secrets_loader
from modules.auth import PersistentAuth
from modules.database import DatabaseManager
from modules.weather_api import WeatherAPI

# Utilities
from utils.session_manager import SessionManager
from utils.data_persistence import DataPersistence

# Pages
try:
    from pages.login import login_page
    from pages.cost_input import cost_input_page
    from pages.ranking import ranking_page
    from pages.cost_analysis import analysis_page
    from pages.weather_dashboard import weather_dashboard_page
    from pages.history import history_page
    from pages.account import account_page
except ImportError as e:
    logger.error(f"Failed to import pages: {e}")
    st.error(f"⚠️ Application Error: Missing page modules.")
    st.stop()

# =============================================================================
# INITIALIZE APP CONFIGURATION
# =============================================================================

try:
    st.set_page_config(**PAGE_CONFIG)
    st.markdown(APP_CSS, unsafe_allow_html=True)
    logger.info(f"Application started - Version {APP_VERSION}")
except Exception as e:
    logger.error(f"Failed to configure app: {e}")
    st.error("Failed to initialize application. Please refresh.")
    st.stop()

# =============================================================================
# LOAD SECRETS AND INITIALIZE MANAGERS
# =============================================================================

@st.cache_resource
def initialize_managers():
    """Initialize all application managers with caching"""
    try:
        users = secrets_loader.get_users()
        history_delete_passcode = secrets_loader.get_history_passcode()
        openweather_api_key = secrets_loader.get_openweather_api_key()
        weather_locations = secrets_loader.get_weather_locations()
        cookie_secret = secrets_loader.get_cookie_secret()
        
        auth_mgr = PersistentAuth(cookie_secret)
        
        supabase_url, supabase_key = secrets_loader.get_supabase_credentials()
        db_mgr = DatabaseManager(supabase_url, supabase_key)
        
        weather_mgr = WeatherAPI(openweather_api_key)
        
        logger.info("All managers initialized successfully")
        
        return {
            'users': users,
            'history_passcode': history_delete_passcode,
            'openweather_key': openweather_api_key,
            'weather_locations': weather_locations,
            'auth_manager': auth_mgr,
            'db_manager': db_mgr,
            'weather_api': weather_mgr
        }
    
    except Exception as e:
        logger.error(f"Manager initialization failed: {e}")
        st.warning("⚠️ Using fallback configuration.")
        
        return {
            'users': {'admin': {'password': 'admin123', 'role': 'admin'}, 'user': {'password': 'user123', 'role': 'user'}},
            'history_passcode': 'delete123',
            'openweather_key': None,
            'weather_locations': [],
            'auth_manager': PersistentAuth(),
            'db_manager': DatabaseManager(None, None),
            'weather_api': WeatherAPI(None)
        }

# Initialize managers (cached)
managers = initialize_managers()

USERS = managers['users']
HISTORY_DELETE_PASSCODE = managers['history_passcode']
OPENWEATHER_API_KEY = managers['openweather_key']
WEATHER_LOCATIONS = managers['weather_locations']
auth_manager = managers['auth_manager']
db_manager = managers['db_manager']
weather_api = managers['weather_api']

# =============================================================================
# INITIALIZE SESSION STATE
# =============================================================================

try:
    SessionManager.initialize_session(auth_manager, USERS, db_manager)
except Exception as e:
    logger.error(f"Session initialization error: {e}")
    st.warning("⚠️ Session initialization had issues.")

# =============================================================================
# ERROR BOUNDARY WRAPPER
# =============================================================================

def error_boundary(page_function, *args, **kwargs):
    """Wraps page functions with error handling"""
    try:
        return page_function(*args, **kwargs)
    except Exception as e:
        logger.error(f"Page error in {page_function.__name__}: {e}\n{traceback.format_exc()}")
        st.error("⚠️ An error occurred on this page")
        with st.expander("Error Details"):
            st.code(f"{type(e).__name__}: {str(e)}")
        if st.button("🔄 Refresh Page"):
            st.rerun()

# =============================================================================
# MAIN APPLICATION
# =============================================================================

def main():
    """Main application logic"""
    
    try:
        # Check authentication
        if not st.session_state.get('authenticated', False):
            error_boundary(login_page, auth_manager, USERS)
            return
        
        # Sidebar navigation
        st.sidebar.title("🧭 Navigation")
        st.sidebar.markdown("---")
        
        page = st.sidebar.radio(
            "Go to",
            [
                "Cost Input",
                "Efficiency Ranking",
                "Cost Analysis",
                "Weather Dashboard",
                "History",
                "Account"
            ]
        )
        
        # System status
        st.sidebar.markdown("---")
        st.sidebar.markdown("**System Status:**")
        
        if db_manager.is_connected():
            st.sidebar.success("🟢 Database Connected")
        else:
            st.sidebar.warning("🟡 Local Storage Only")
        
        if weather_api.has_api_key():
            st.sidebar.success("🟢 Weather API Active")
        else:
            st.sidebar.warning("🟡 Weather API Inactive")
        
        # User info
        st.sidebar.markdown("---")
        user_info = SessionManager.get_current_user_info()
        st.sidebar.markdown(f'<div class="user-badge">👤 {user_info["username"]}<br>Role: {user_info["role"].title()}</div>', unsafe_allow_html=True)
        
        # Version
        st.sidebar.markdown("---")
        st.sidebar.markdown(f'<div class="version-info">Version: {APP_VERSION}</div>', unsafe_allow_html=True)
        
        # Route to pages
        if page == "Cost Input":
            error_boundary(cost_input_page, weather_api, WEATHER_LOCATIONS)
        elif page == "Efficiency Ranking":
            error_boundary(ranking_page, weather_api, WEATHER_LOCATIONS, db_manager)
        elif page == "Cost Analysis":
            error_boundary(analysis_page)
        elif page == "Weather Dashboard":
            error_boundary(weather_dashboard_page, weather_api, WEATHER_LOCATIONS)
        elif page == "History":
            error_boundary(history_page, db_manager, HISTORY_DELETE_PASSCODE)
        elif page == "Account":
            error_boundary(account_page, auth_manager)
    
    except Exception as e:
        logger.error(f"Critical error: {e}\n{traceback.format_exc()}")
        st.error("⚠️ Critical Application Error")
        with st.expander("Error Details"):
            st.code(traceback.format_exc())
        if st.button("🔄 Restart"):
            st.rerun()

# =============================================================================
# RUN APPLICATION
# =============================================================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Application interrupted")
        st.stop()
    except Exception as e:
        logger.critical(f"Application crashed: {e}")
        st.error("⚠️ Application crashed. Please restart.")
