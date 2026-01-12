# modules/auth.py
"""
Authentication Module
Handles user authentication with persistent cookie-based login
Enhanced with multi-user support and secure cookie storage
"""

import streamlit as st
import json
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from pathlib import Path
from config import COOKIES_FILE, COOKIE_EXPIRY_DAYS, logger

class PersistentAuth:
    """Handle persistent authentication with cookies"""
    
    def __init__(self, cookie_secret: str = "tls_app_cookie_secret_key_2026"):
        self.cookie_secret = cookie_secret
        self.cookies_file = COOKIES_FILE
    
    def _generate_token(self, username: str, password: str) -> str:
        """Generate secure authentication token"""
        data = f"{username}:{password}:{self.cookie_secret}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def _verify_token(self, username: str, password: str, token: str) -> bool:
        """Verify authentication token"""
        expected_token = self._generate_token(username, password)
        return hmac.compare_digest(token, expected_token)
    
    def save_cookie(self, username: str, password: str) -> None:
        """Save authentication cookie to file"""
        try:
            token = self._generate_token(username, password)
            expiry = (datetime.now() + timedelta(days=COOKIE_EXPIRY_DAYS)).isoformat()
            
            cookie_data = {
                'username': username,
                'token': token,
                'expiry': expiry,
                'created_at': datetime.now().isoformat()
            }
            
            with open(self.cookies_file, 'w') as f:
                json.dump(cookie_data, f)
            
            logger.info(f"Cookie saved for user: {username}")
        
        except Exception as e:
            logger.error(f"Error saving cookie: {e}")
    
    def load_cookie(self) -> Optional[Dict]:
        """Load authentication cookie from file"""
        try:
            if not Path(self.cookies_file).exists():
                return None
            
            with open(self.cookies_file, 'r') as f:
                cookie_data = json.load(f)
            
            # Check if cookie is expired
            expiry = datetime.fromisoformat(cookie_data['expiry'])
            if datetime.now() > expiry:
                logger.info("Cookie expired")
                self.clear_cookie()
                return None
            
            logger.info(f"Cookie loaded for user: {cookie_data['username']}")
            return cookie_data
        
        except Exception as e:
            logger.error(f"Error loading cookie: {e}")
            return None
    
    def clear_cookie(self) -> None:
        """Clear authentication cookie"""
        try:
            if Path(self.cookies_file).exists():
                Path(self.cookies_file).unlink()
                logger.info("Cookie cleared")
        except Exception as e:
            logger.error(f"Error clearing cookie: {e}")
    
    def authenticate(self, username: str, password: str, users: Dict, remember_me: bool = False) -> bool:
        """
        Authenticate user credentials
        
        Args:
            username: Username to authenticate
            password: Password to verify
            users: Dictionary of valid users
            remember_me: Whether to save persistent cookie
        
        Returns:
            True if authentication successful
        """
        try:
            if username in users and users[username]['password'] == password:
                if remember_me:
                    self.save_cookie(username, password)
                logger.info(f"User authenticated: {username}")
                return True
            
            logger.warning(f"Authentication failed for user: {username}")
            return False
        
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def auto_login(self, users: Dict) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Attempt automatic login using saved cookie
        
        Args:
            users: Dictionary of valid users
        
        Returns:
            Tuple of (success, username, role)
        """
        try:
            cookie = self.load_cookie()
            if not cookie:
                return False, None, None
            
            username = cookie['username']
            token = cookie['token']
            
            # Verify user still exists
            if username not in users:
                logger.warning(f"User {username} no longer exists")
                self.clear_cookie()
                return False, None, None
            
            # Verify token
            password = users[username]['password']
            if self._verify_token(username, password, token):
                role = users[username]['role']
                logger.info(f"Auto-login successful for user: {username}")
                return True, username, role
            else:
                logger.warning(f"Invalid token for user: {username}")
                self.clear_cookie()
                return False, None, None
        
        except Exception as e:
            logger.error(f"Auto-login error: {e}")
            return False, None, None
    
    def logout(self) -> None:
        """Logout user and clear cookie"""
        self.clear_cookie()
        logger.info("User logged out")
