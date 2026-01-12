# modules/secrets_loader.py

"""
Secrets Loader Module
Handles loading of secrets from Streamlit secrets.toml
Aligned with standardized secrets.toml structure
"""

import streamlit as st
from typing import Dict, Tuple, Optional, List
from config import logger


class SecretsLoader:
    """Load and manage application secrets"""

    # =========================================================================
    # USERS
    # =========================================================================
    @staticmethod
    def get_users() -> Dict[str, Dict[str, str]]:
        """
        Load user credentials from:
        [users.admin]
        [users.manager]
        """
        users = {}

        try:
            if "users" in st.secrets:
                for username, data in st.secrets["users"].items():
                    users[username] = {
                        "password": data.get("password", ""),
                        "role": data.get("role", "")
                    }

                logger.info(f"Loaded {len(users)} users from secrets.toml")
                return users

            logger.error("No [users] section found in secrets.toml")
            return {}

        except Exception as e:
            logger.exception("Failed to load users")
            return {}

    # =========================================================================
    # SYSTEM SECURITY
    # =========================================================================
    @staticmethod
    def get_history_passcode() -> Optional[str]:
        """Get history delete passcode"""
        try:
            return st.secrets.get("HISTORY_DELETE_PASSCODE")
        except Exception:
            logger.exception("HISTORY_DELETE_PASSCODE missing")
            return None

    @staticmethod
    def get_cookie_secret() -> str:
        """Get cookie secret key for authentication"""
        try:
            return st.secrets.get("COOKIE_SECRET", "tls_app_cookie_secret_key_2026")
        except Exception:
            logger.warning("COOKIE_SECRET not found, using default")
            return "tls_app_cookie_secret_key_2026"

    # =========================================================================
    # SUPABASE
    # =========================================================================
    @staticmethod
    def get_supabase_credentials() -> Tuple[Optional[str], Optional[str]]:
        """Get Supabase URL and Key"""
        try:
            url = st.secrets.get("SUPABASE_URL")
            key = st.secrets.get("SUPABASE_KEY")

            if not url or not key:
                logger.warning("Supabase credentials not fully configured")

            return url, key

        except Exception:
            logger.exception("Failed to load Supabase credentials")
            return None, None

    # =========================================================================
    # OPENWEATHER
    # =========================================================================
    @staticmethod
    def get_openweather_api_key() -> Optional[str]:
        """Get OpenWeather API key from [openweather]"""
        try:
            return st.secrets["openweather"].get("api_key")
        except Exception:
            logger.exception("OpenWeather API key missing")
            return None

    # =========================================================================
    # WEATHER LOCATIONS
    # =========================================================================
    @staticmethod
    def get_weather_locations() -> List[Dict[str, float]]:
        """
        Load weather locations from:
        [[weather_locations]]
        """
        try:
            locations = []

            if "weather_locations" not in st.secrets:
                logger.warning("No weather locations configured")
                return locations

            for loc in st.secrets["weather_locations"]:
                locations.append({
                    "name": loc.get("name", ""),
                    "latitude": float(loc.get("latitude", 0)),
                    "longitude": float(loc.get("longitude", 0)),
                })

            logger.info(f"Loaded {len(locations)} weather locations")
            return locations

        except Exception:
            logger.exception("Failed to load weather locations")
            return []


# Singleton
secrets_loader = SecretsLoader()
