# pages/weather_dashboard.py
"""Weather Dashboard Page"""

import streamlit as st
from modules.weather_api import WeatherAPI
from datetime import datetime

def weather_dashboard_page(weather_api: WeatherAPI, weather_locations: list):
    """Display weather dashboard"""
    st.markdown('<div class="main-header"><h1>🌤️ Weather Dashboard</h1><p>Real-time weather data</p></div>', unsafe_allow_html=True)
    
    if not weather_api.has_api_key():
        st.warning("Weather API not configured. Please add OPENWEATHER_API_KEY to secrets.")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_location = st.selectbox("Select Location", [loc['name'] for loc in weather_locations])
    
    with col2:
        selected_date = st.date_input("Date", value=datetime.now())
    
    if selected_location:
        location_data = next((loc for loc in weather_locations if loc['name'] == selected_location), None)
        if location_data:
            weather = weather_api.get_current_weather(location_data['lat'], location_data['lon'])
            if weather:
                col1, col2, col3 = st.columns(3)
                col1.metric("🌡️ Temperature", f"{weather['temperature']:.1f}°C", f"Feels like {weather['feels_like']:.1f}°C")
                col2.metric("💧 Humidity", f"{weather['humidity']}%")
                col3.metric("💨 Wind Speed", f"{weather['wind_speed']:.1f} m/s")
                
                st.markdown(f"**Conditions:** {weather['description'].title()}")
                st.markdown(f"**Location:** {weather['location']}")
