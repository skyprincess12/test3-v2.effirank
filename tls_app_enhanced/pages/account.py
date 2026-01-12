# pages/account.py
"""Account Page - User profile and logout"""

import streamlit as st
from modules.auth import PersistentAuth

def account_page(auth_manager: PersistentAuth):
    """Display account page"""
    st.markdown('<div class="main-header"><h1>👤 Account</h1><p>Manage your account</p></div>', unsafe_allow_html=True)
    
    username = st.session_state.get('username', 'Unknown')
    role = st.session_state.get('user_role', 'user')
    
    st.markdown(f'''
    <div class="user-badge">
        <h3>👤 {username}</h3>
        <p><strong>Role:</strong> {role.title()}</p>
    </div>
    ''', unsafe_allow_html=True)
    
    st.markdown("---")
    
    if st.button("🚪 Logout", type="primary", use_container_width=True):
        auth_manager.logout()
        st.session_state.authenticated = False
        st.session_state.username = None
        st.session_state.user_role = None
        st.success("Logged out successfully!")
        st.rerun()
