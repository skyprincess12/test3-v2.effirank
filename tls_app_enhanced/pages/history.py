# pages/history.py
"""History Page"""

import streamlit as st
import pandas as pd
from datetime import datetime

def history_page(db_manager, history_passcode):
    """Display history page"""
    st.markdown('<div class="main-header"><h1>📚 History</h1><p>View saved snapshots</p></div>', unsafe_allow_html=True)
    
    if 'history_snapshots' not in st.session_state:
        st.session_state.history_snapshots = []
    
    snapshots = st.session_state.history_snapshots
    
    if not snapshots:
        st.info("No history snapshots saved yet.")
        return
    
    for i, snap in enumerate(reversed(snapshots)):
        with st.expander(f"📸 Snapshot {len(snapshots)-i} - {snap['timestamp']}"):
            st.write(f"**Date:** {snap['date']}")
            st.write(f"**Cost Weight:** {snap['cost_weight']}%")
            st.write(f"**LKGTC Weight:** {snap['lkg_weight']}%")
            st.write(f"**Top Location:** {snap['top_location']}")
            
            df = pd.DataFrame(snap['rankings_df'])
            st.dataframe(df, use_container_width=True)
    
    # Delete history
    st.markdown("---")
    st.markdown("### ⚠️ Danger Zone")
    with st.form("delete_history"):
        passcode = st.text_input("Enter passcode to clear history", type="password")
        if st.form_submit_button("🗑️ Delete All History"):
            if passcode == history_passcode:
                st.session_state.history_snapshots = []
                st.success("History cleared!")
                st.rerun()
            else:
                st.error("Incorrect passcode")
