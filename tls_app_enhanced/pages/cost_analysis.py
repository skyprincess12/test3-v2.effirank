# pages/cost_analysis.py
"""Cost Analysis Page"""

import streamlit as st
import plotly.express as px

def analysis_page():
    """Display cost analysis page"""
    st.markdown('<div class="main-header"><h1>📈 Cost Analysis</h1><p>Detailed cost breakdowns</p></div>', unsafe_allow_html=True)
    
    if 'locations_data' not in st.session_state:
        st.info("No data available. Please enter cost data first.")
        return
    
    locations_data = st.session_state.locations_data
    
    # Create analysis dataframe
    data = []
    for loc, values in locations_data.items():
        if values.get('lkgtc', 0) > 0:
            data.append({
                'Location': loc,
                'TLS Opn': values['tls_opn'],
                'Drivers': values['drivers_hauler'],
                'TA&Inc': values['ta_inc'],
                'Fuel': (values['fuel_cons'] * values['diesel_price']) / 32
            })
    
    if not data:
        st.info("No valid data to analyze.")
        return
    
    import pandas as pd
    df = pd.DataFrame(data)
    
    # Stacked bar chart
    fig = px.bar(df, x='Location', y=['TLS Opn', 'Drivers', 'TA&Inc', 'Fuel'],
                 title="Cost Breakdown by Location", barmode='stack')
    st.plotly_chart(fig, use_container_width=True)
