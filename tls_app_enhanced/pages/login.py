# pages/login.py
"""
Login Page
Enhanced with persistent cookie-based authentication
"""

import streamlit as st
from modules.auth import PersistentAuth
from typing import Dict
from config import logger

def login_page(auth_manager: PersistentAuth, users: Dict):
    """
    Display login page with persistent authentication
    
    Args:
        auth_manager: PersistentAuth instance
        users: Dictionary of valid users
    """
    st.markdown('''
    <div class="login-container">
        <h1 style="text-align:center; color:#1e40af;">🚛 TLS System</h1>
        <p style="text-align:center; color:#6b7280;">Cost Input & Ranking</p>
    </div>
    ''', unsafe_allow_html=True)
    
    # Try auto-login first
    success, username, role = auth_manager.auto_login(users)
    if success:
        st.session_state.authenticated = True
        st.session_state.username = username
        st.session_state.user_role = role
        st.success(f"Welcome back, {username}!")
        st.rerun()
        return
    
    # Manual login form
    st.markdown("### 🔐 Login")
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        remember_me = st.checkbox("Remember me for 30 days", value=True)
        
        col1, col2 = st.columns([1, 1])
        with col1:
            submit = st.form_submit_button("Login", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("Cancel", use_container_width=True):
                st.session_state.authenticated = False
        
        if submit:
            if not username or not password:
                st.error("Please enter both username and password")
            elif auth_manager.authenticate(username, password, users, remember_me):
                st.session_state.authenticated = True
                st.session_state.username = username
                st.session_state.user_role = users[username]['role']
                st.success(f"Login successful! Welcome, {username}")
                logger.info(f"User logged in: {username}")
                st.rerun()
            else:
                st.error("Invalid username or password")
                logger.warning(f"Failed login attempt for: {username}")
    
    # Help section (credentials removed for security)
    st.markdown("---")
    with st.expander("ℹ️ Need Help?"):
        st.markdown("""
        **Forgot your credentials?**
        - Contact your system administrator
        - Check the `.streamlit/secrets.toml` file (if you have access)
        
        **First time setup?**
        - Ensure your `.streamlit/secrets.toml` file is properly configured
        - Restart the application after making changes to secrets
        
        **Troubleshooting:**
        - Clear browser cookies if auto-login isn't working
        - Make sure the application has read permissions on the secrets file
        """)
