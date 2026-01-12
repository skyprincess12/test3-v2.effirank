# pages/ranking.py
"""
Efficiency Ranking Page
Enhanced with adjustable KPI weight sliders and weather integration
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from modules.weather_api import WeatherAPI
from modules.database import DatabaseManager
from utils.kpi_calculator import KPICalculator
from utils.date_helpers import DateHelpers
from config import KPI_SLIDER_OPTIONS, logger

def ranking_page(weather_api: WeatherAPI, weather_locations: list, db_manager: DatabaseManager):
    """Display efficiency ranking page with adjustable KPI weights"""
    
    st.markdown('<div class="date-header"><h1>📊 Efficiency Rankings</h1><p>Compare location performance with customizable KPI weights</p></div>', unsafe_allow_html=True)
    
    # Date selector
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_date = st.date_input(
            "Select Date for Analysis",
            value=datetime.now(),
            help="Choose the date for which you want to view rankings"
        )
    
    with col2:
        if st.button("📅 Use Today's Date", use_container_width=True):
            selected_date = datetime.now().date()
            st.rerun()
    
    date_str = selected_date.strftime("%Y-%m-%d")
    
    # Weather Integration (Optional)
    st.markdown("### 🌤️ Weather Context (Optional)")
    with st.expander("View Weather Data", expanded=False):
        if weather_api.has_api_key():
            col1, col2 = st.columns(2)
            with col1:
                selected_location = st.selectbox(
                    "Select Location",
                    options=[loc['name'] for loc in weather_locations],
                    help="Choose location for weather data"
                )
            
            if selected_location:
                location_data = next((loc for loc in weather_locations if loc['name'] == selected_location), None)
                if location_data:
                    weather = weather_api.get_current_weather(location_data['lat'], location_data['lon'])
                    if weather:
                        st.markdown(f'''
                        <div class="weather-card">
                            <h4>🌡️ {weather['location']}</h4>
                            <p><strong>Temperature:</strong> {weather['temperature']:.1f}°C</p>
                            <p><strong>Conditions:</strong> {weather['description'].title()}</p>
                            <p><strong>Humidity:</strong> {weather['humidity']}%</p>
                        </div>
                        ''', unsafe_allow_html=True)
        else:
            st.info("Weather API not configured. Enable it in settings to view weather data.")
    
    st.markdown("---")
    
    # KPI Weight Sliders
    st.markdown("### ⚙️ KPI Scoring Weights")
    st.markdown('<div class="kpi-slider-container">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 💰 Cost Weight")
        cost_weight = st.select_slider(
            "Importance of Cost Efficiency",
            options=KPI_SLIDER_OPTIONS,
            value=st.session_state.get('cost_weight', 50),
            format_func=lambda x: f"{x}%",
            help="Higher values prioritize lower costs",
            label_visibility="collapsed"
        )
        st.session_state.cost_weight = cost_weight
        st.metric("Cost Weight", f"{cost_weight}%")
    
    with col2:
        st.markdown("#### 📦 LKGTC Weight")
        lkg_weight = st.select_slider(
            "Importance of LKGTC Efficiency",
            options=KPI_SLIDER_OPTIONS,
            value=st.session_state.get('lkg_weight', 50),
            format_func=lambda x: f"{x}%",
            help="Higher values prioritize higher LKGTC per PHP",
            label_visibility="collapsed"
        )
        st.session_state.lkg_weight = lkg_weight
        st.metric("LKGTC Weight", f"{lkg_weight}%")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Warning if both weights are 0
    if cost_weight == 0 and lkg_weight == 0:
        st.warning("⚠️ Both weights are set to 0%. Using equal weights (50%-50%) for calculation.")
    
    # Calculate Rankings
    if st.button("🔄 Recalculate Rankings", type="primary", use_container_width=True):
        st.session_state.force_recalc = True
    
    # Get locations data
    locations_data = st.session_state.get('locations_data', {})
    
    if not locations_data or all(
        all(v == 0 for k, v in loc.items() if k != 'region')
        for loc in locations_data.values()
    ):
        st.info("📝 No location data available. Please enter cost data in the 'Cost Input' page first.")
        return
    
    # Calculate rankings with custom weights
    rankings_df = KPICalculator.calculate_rankings(
        locations_data,
        selected_date=date_str,
        cost_weight=cost_weight,
        lkg_weight=lkg_weight
    )
    
    if rankings_df.empty:
        st.warning("No valid data to display rankings.")
        return
    
    # Display rankings table
    st.markdown("### 🏆 Location Rankings")
    
    # Format the dataframe for display
    display_df = rankings_df.copy()
    display_df['Total Cost'] = display_df['Total Cost'].apply(lambda x: f"₱{x:,.2f}")
    display_df['LKGTC'] = display_df['LKGTC'].apply(lambda x: f"{x:,.3f}")
    display_df['Cost per LKG'] = display_df['Cost per LKG'].apply(lambda x: f"₱{x:.4f}")
    display_df['LKG per PHP'] = display_df['LKG per PHP'].apply(lambda x: f"{x:.5f}")
    display_df['Fuel Cost'] = display_df['Fuel Cost'].apply(lambda x: f"₱{x:.2f}")
    display_df['Cost Score'] = display_df['Cost Score'].apply(lambda x: f"{x:.1f}")
    display_df['LKG Score'] = display_df['LKG Score'].apply(lambda x: f"{x:.1f}")
    display_df['KPI Score'] = display_df['KPI Score'].apply(lambda x: f"{x:.1f}")
    
    st.dataframe(display_df, use_container_width=True, height=400)
    
    # Visualizations
    st.markdown("### 📈 Performance Visualizations")
    
    tab1, tab2, tab3 = st.tabs(["KPI Scores", "Cost vs LKGTC", "Regional Comparison"])
    
    with tab1:
        fig = px.bar(
            rankings_df,
            x='Location',
            y='KPI Score',
            color='KPI Score',
            title=f"KPI Scores by Location (Cost: {cost_weight}%, LKGTC: {lkg_weight}%)",
            color_continuous_scale='RdYlGn'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        fig = px.scatter(
            rankings_df,
            x='Cost per LKG',
            y='LKG per PHP',
            size='LKGTC',
            color='KPI Score',
            hover_data=['Location', 'Region'],
            title="Cost Efficiency vs LKGTC Efficiency",
            color_continuous_scale='RdYlGn'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        region_avg = rankings_df.groupby('Region')['KPI Score'].mean().reset_index()
        fig = px.bar(
            region_avg,
            x='Region',
            y='KPI Score',
            title="Average KPI Score by Region",
            color='KPI Score',
            color_continuous_scale='RdYlGn'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Top performer
    st.markdown("### 🥇 Top Performer")
    top_location = rankings_df.iloc[0]
    efficiency_class, css_class = KPICalculator.get_efficiency_class(top_location['KPI Score'])
    
    st.markdown(f'''
    <div class="{css_class}">
        <h3>{top_location['Location']} ({top_location['Region']})</h3>
        <p><strong>KPI Score:</strong> {top_location['KPI Score']:.1f} - {efficiency_class}</p>
        <p><strong>Cost per LKG:</strong> ₱{top_location['Cost per LKG']:.4f}</p>
        <p><strong>LKG per PHP:</strong> {top_location['LKG per PHP']:.5f}</p>
    </div>
    ''', unsafe_allow_html=True)
    
    # Save snapshot
    if st.button("💾 Save Snapshot to History", type="secondary", use_container_width=True):
        snapshot = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'date': date_str,
            'cost_weight': cost_weight,
            'lkg_weight': lkg_weight,
            'rankings_df': rankings_df.to_dict('records'),
            'top_location': top_location['Location']
        }
        
        if 'history_snapshots' not in st.session_state:
            st.session_state.history_snapshots = []
        st.session_state.history_snapshots.append(snapshot)
        
        # Save to database if available
        if db_manager.is_connected():
            try:
                db_manager.save_snapshot(snapshot)
                st.success("✅ Snapshot saved to database and local storage!")
            except Exception as e:
                st.warning(f"Saved locally but couldn't save to database: {e}")
        else:
            st.success("✅ Snapshot saved locally!")
        
        logger.info(f"Snapshot saved for date: {date_str}")
