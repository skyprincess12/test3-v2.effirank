# pages/cost_input.py
"""Cost Input Page - Enhanced with weather integration"""

import streamlit as st
from datetime import datetime
from modules.weather_api import WeatherAPI
from utils.kpi_calculator import KPICalculator
from utils.data_persistence import DataPersistence
from config import logger, DEFAULT_LOCATIONS

def cost_input_page(weather_api: WeatherAPI, weather_locations: list):
    """Display cost input page with weather integration"""
    
    st.markdown('<div class="main-header"><h1>📝 Cost Input</h1><p>Enter location cost data</p></div>', unsafe_allow_html=True)
    
    # Weather Section
    st.markdown("### 🌤️ Weather Information")
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        if weather_api.has_api_key() and weather_locations:
            selected_location = st.selectbox(
                "Select Location", 
                options=[loc['name'] for loc in weather_locations]
            )
        else:
            st.info("Weather API not configured")
            selected_location = None
    
    with col2:
        weather_date = st.date_input("Select Date", value=datetime.now())
    
    with col3:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Display weather
    if selected_location and weather_api.has_api_key():
        location_data = next((loc for loc in weather_locations if loc['name'] == selected_location), None)
        if location_data:
            weather = weather_api.get_current_weather(location_data['lat'], location_data['lon'])
            if weather:
                st.markdown(f'''
                <div class="weather-card">
                    <h4>🌡️ {weather['location']}</h4>
                    <p><strong>Temperature:</strong> {weather['temperature']:.1f}°C | <strong>Humidity:</strong> {weather['humidity']}%</p>
                    <p><strong>Conditions:</strong> {weather['description'].title()}</p>
                </div>
                ''', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Location Data Input
    st.markdown("### 📊 Location Cost Data")
    
    if 'locations_data' not in st.session_state:
        st.session_state.locations_data = DEFAULT_LOCATIONS.copy()
    
    locations = list(st.session_state.locations_data.keys())
    selected_loc = st.selectbox("Select Location", locations)
    
    if selected_loc:
        loc_data = st.session_state.locations_data[selected_loc]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 💰 Costs")
            tls_opn = st.number_input("TLS Opn (₱)", value=float(loc_data['tls_opn']), step=100.0)
            drivers_hauler = st.number_input("Drivers/Hauler (₱)", value=float(loc_data['drivers_hauler']), step=100.0)
            ta_inc = st.number_input("T.A.&Inc (₱)", value=float(loc_data['ta_inc']), step=100.0)
        
        with col2:
            st.markdown("#### 🚛 Fuel & Capacity")
            fuel_cons = st.number_input("Fuel Consumption (L)", value=float(loc_data['fuel_cons']), step=1.0)
            diesel_price = st.number_input("Diesel Price (₱/L)", value=float(loc_data['diesel_price']), step=1.0)
            lkgtc = st.number_input("LKGTC", value=float(loc_data['lkgtc']), step=0.001, format="%.3f")
        
        if st.button("💾 Save Data", type="primary", use_container_width=True):
            st.session_state.locations_data[selected_loc].update({
                'tls_opn': tls_opn,
                'drivers_hauler': drivers_hauler,
                'ta_inc': ta_inc,
                'fuel_cons': fuel_cons,
                'diesel_price': diesel_price,
                'lkgtc': lkgtc
            })
            DataPersistence.save_locations_data()
            st.success(f"✅ Data saved for {selected_loc}")
            logger.info(f"Data saved for location: {selected_loc}")
        
        # Show calculations
        st.markdown("### 🧮 Calculated Metrics")
        metrics = KPICalculator.calculate_metrics(st.session_state.locations_data[selected_loc])
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Fuel Cost", f"₱{metrics['fuel_cost']:.2f}")
        col2.metric("Total Cost", f"₱{metrics['total_cost']:.2f}")
        col3.metric("Cost per LKG", f"₱{metrics['cost_per_lkg']:.4f}")
        col4.metric("LKG per PHP", f"{metrics['lkg_per_php']:.5f}")
