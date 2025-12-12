import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import subprocess
import socket
import time
import os
from pathlib import Path
import subprocess
import socket
import threading
import time
import os
from pathlib import Path


# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="FarmAI Dashboard",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Theme toggle
# -----------------------------
def toggle_theme():
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    
    if st.button("🌙" if not st.session_state.dark_mode else "☀️"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Apply theme
if 'dark_mode' in st.session_state and st.session_state.dark_mode:
    st.markdown("""
        <style>
        .stApp {
            background-color: #0a0e1a;
            color: #e8f4fd;
        }
        .stSidebar {
            background-color: #1a1f2e;
        }
        .stMetric {
            background-color: #1a1f2e;
            border: 1px solid #2d3748;
        }
        .stButton > button {
            background-color: #4c78a8;
            color: white;
            border: none;
        }
        .stButton > button:hover {
            background-color: #3d5a80;
        }
        .stSelectbox > div > div {
            background-color: #1a1f2e;
            color: #e8f4fd;
        }
        .stMarkdown {
            color: #e8f4fd;
        }
        .stHeader {
            color: #ffffff;
        }
        .stSubheader {
            color: #ffffff;
        }
        .stTitle {
            color: #ffffff;
        }
        .stSuccess {
            color: #4ade80;
        }
        .stInfo {
            color: #60a5fa;
        }
        .stWarning {
            color: #fbbf24;
        }
        .stError {
            color: #f87171;
        }
        </style>
        """, unsafe_allow_html=True)
else:
    # Light theme with greenish tint
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #f0f9ff 0%, #ecfdf5 50%, #f0fdf4 100%);
            color: #1e293b;
        }
        .stSidebar {
            background: linear-gradient(180deg, #f0fdf4 0%, #dcfce7 100%);
            border-right: 2px solid #bbf7d0;
        }
        .stMetric {
            background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
            border: 2px solid #bbf7d0;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        }
        .stButton > button {
            background: linear-gradient(135deg, #059669 0%, #10b981 100%);
            color: white;
            border: none;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        .stButton > button:hover {
            background: linear-gradient(135deg, #047857 0%, #059669 100%);
            transform: translateY(-1px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
        }
        .stSelectbox > div > div {
            background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
            color: #1e293b;
            border: 2px solid #bbf7d0;
            border-radius: 8px;
        }
        .stMarkdown {
            color: #1e293b;
        }
        .stHeader {
            color: #065f46;
            text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
        }
        .stSubheader {
            color: #047857;
        }
        .stTitle {
            color: #064e3b;
            text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
        }
        .metric-card {
            background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
            border: 2px solid #bbf7d0;
            border-radius: 16px;
            padding: 20px;
            margin: 10px 0;
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.08);
            transition: all 0.3s ease;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.12);
        }
        .weather-dashboard {
            background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
            border: 2px solid #bbf7d0;
            border-radius: 20px;
            padding: 25px;
            margin: 20px 0;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
        }
        .soil-analysis {
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            border: 2px solid #f59e0b;
            border-radius: 20px;
            padding: 25px;
            margin: 20px 0;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
        }
        .crop-recommendations {
            background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
            border: 2px solid #3b82f6;
            border-radius: 20px;
            padding: 25px;
            margin: 20px 0;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
        }
        .alert-section {
            background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
            border: 2px solid #ef4444;
            border-radius: 20px;
            padding: 25px;
            margin: 20px 0;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
        }
        .chart-container {
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border: 2px solid #e2e8f0;
            border-radius: 16px;
            padding: 20px;
            margin: 15px 0;
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.08);
        }
        </style>
        """, unsafe_allow_html=True)


# -----------------------------
# Indian states and cities
# -----------------------------
INDIAN_STATES_CITIES = {
    "Select State": [],
    "Andhra Pradesh": [
        "Visakhapatnam",
        "Vijayawada",
        "Guntur",
        "Nellore",
        "Kurnool",
        "Kadapa",
        "Anantapur",
        "Tirupati",
        "Rajahmundry",
        "Kakinada",
    ],
    "Arunachal Pradesh": [
        "Itanagar",
        "Naharlagun",
        "Pasighat",
        "Bomdila",
        "Tawang",
        "Ziro",
        "Along",
        "Tezu",
        "Roing",
        "Daporijo",
    ],
    "Assam": [
        "Guwahati",
        "Silchar",
        "Dibrugarh",
        "Jorhat",
        "Tinsukia",
        "Tezpur",
        "Nagaon",
        "Sivasagar",
        "Barpeta",
        "Goalpara",
    ],
    "Bihar": [
        "Patna",
        "Gaya",
        "Bhagalpur",
        "Muzaffarpur",
        "Purnia",
        "Darbhanga",
        "Arrah",
        "Begusarai",
        "Katihar",
        "Munger",
    ],
    "Chhattisgarh": [
        "Raipur",
        "Bhilai",
        "Durg",
        "Bilaspur",
        "Korba",
        "Rajnandgaon",
        "Jagdalpur",
        "Ambikapur",
        "Chirmiri",
        "Dhamtari",
    ],
    "Goa": [
        "Panaji",
        "Margao",
        "Vasco da Gama",
        "Mapusa",
        "Ponda",
        "Mormugao",
        "Sanquelim",
        "Bicholim",
        "Valpoi",
        "Curchorem",
    ],
    "Gujarat": [
        "Ahmedabad",
        "Surat",
        "Vadodara",
        "Rajkot",
        "Bhavnagar",
        "Jamnagar",
        "Anand",
        "Bharuch",
        "Gandhinagar",
        "Junagadh",
    ],
    "Haryana": [
        "Gurgaon",
        "Faridabad",
        "Panipat",
        "Ambala",
        "Yamunanagar",
        "Rohtak",
        "Hisar",
        "Karnal",
        "Sonipat",
        "Panchkula",
    ],
    "Himachal Pradesh": [
        "Shimla",
        "Manali",
        "Dharamshala",
        "Kullu",
        "Solan",
        "Mandi",
        "Palampur",
        "Chamba",
        "Kangra",
        "Una",
    ],
    "Jharkhand": [
        "Ranchi",
        "Jamshedpur",
        "Dhanbad",
        "Bokaro",
        "Deoghar",
        "Hazaribagh",
        "Giridih",
        "Ramgarh",
        "Medininagar",
        "Chatra",
    ],
    "Karnataka": [
        "Bangalore",
        "Mysore",
        "Hubli",
        "Mangalore",
        "Belgaum",
        "Gulbarga",
        "Davangere",
        "Bellary",
        "Bijapur",
        "Shimoga",
        "Tumkur",
    ],
    "Kerala": [
        "Kochi",
        "Thiruvananthapuram",
        "Kozhikode",
        "Thrissur",
        "Kollam",
        "Palakkad",
        "Kannur",
        "Kottayam",
        "Alappuzha",
        "Pathanamthitta",
    ],
    "Madhya Pradesh": [
        "Bhopal",
        "Indore",
        "Gwalior",
        "Jabalpur",
        "Ujjain",
        "Sagar",
        "Rewa",
        "Satna",
        "Ratlam",
        "Dewas",
    ],
    "Maharashtra": [
        "Mumbai",
        "Pune",
        "Nagpur",
        "Nashik",
        "Aurangabad",
        "Solapur",
        "Kolhapur",
        "Amravati",
        "Nanded",
        "Latur",
    ],
    "Manipur": [
        "Imphal",
        "Thoubal",
        "Bishnupur",
        "Churachandpur",
        "Ukhrul",
        "Senapati",
        "Tamenglong",
        "Chandel",
        "Jiribam",
        "Moreh",
    ],
    "Meghalaya": [
        "Shillong",
        "Tura",
        "Jowai",
        "Nongstoin",
        "Williamnagar",
        "Baghmara",
        "Resubelpara",
        "Mairang",
        "Mawkyrwat",
        "Nongpoh",
    ],
    "Mizoram": [
        "Aizawl",
        "Lunglei",
        "Saiha",
        "Champhai",
        "Kolasib",
        "Serchhip",
        "Lawngtlai",
        "Mamit",
        "Saitual",
        "Khawzawl",
    ],
    "Nagaland": [
        "Kohima",
        "Dimapur",
        "Mokokchung",
        "Tuensang",
        "Wokha",
        "Mon",
        "Phek",
        "Zunheboto",
        "Longleng",
        "Kiphire",
    ],
    "Odisha": [
        "Bhubaneswar",
        "Cuttack",
        "Rourkela",
        "Berhampur",
        "Sambalpur",
        "Puri",
        "Balasore",
        "Bhadrak",
        "Baripada",
        "Jharsuguda",
    ],
    "Punjab": [
        "Chandigarh",
        "Ludhiana",
        "Amritsar",
        "Jalandhar",
        "Patiala",
        "Bathinda",
        "Pathankot",
        "Moga",
        "Firozpur",
        "Hoshiarpur",
    ],
    "Rajasthan": [
        "Jaipur",
        "Jodhpur",
        "Udaipur",
        "Kota",
        "Bikaner",
        "Ajmer",
        "Alwar",
        "Sikar",
        "Sri Ganganagar",
        "Hanumangarh",
    ],
    "Sikkim": [
        "Gangtok",
        "Namchi",
        "Geyzing",
        "Mangan",
        "Ravangla",
        "Lachung",
        "Lachen",
        "Pelling",
        "Jorethang",
        "Singtam",
    ],
    "Tamil Nadu": [
        "Chennai",
        "Coimbatore",
        "Madurai",
        "Salem",
        "Tiruchirappalli",
        "Tirunelveli",
        "Vellore",
        "Erode",
        "Thoothukkudi",
        "Dindigul",
    ],
    "Telangana": [
        "Hyderabad",
        "Warangal",
        "Nizamabad",
        "Khammam",
        "Karimnagar",
        "Adilabad",
        "Medak",
        "Nalgonda",
        "Mahbubnagar",
        "Rangareddy",
    ],
    "Tripura": [
        "Agartala",
        "Udaipur",
        "Dharmanagar",
        "Kailasahar",
        "Belonia",
        "Khowai",
        "Teliamura",
        "Amarpur",
        "Sabroom",
        "Kamalpur",
    ],
    "Uttar Pradesh": [
        "Lucknow",
        "Kanpur",
        "Agra",
        "Varanasi",
        "Meerut",
        "Allahabad",
        "Bareilly",
        "Aligarh",
        "Moradabad",
        "Saharanpur",
    ],
    "Uttarakhand": [
        "Dehradun",
        "Haridwar",
        "Rishikesh",
        "Nainital",
        "Mussoorie",
        "Almora",
        "Pithoragarh",
        "Haldwani",
        "Roorkee",
        "Kotdwar",
    ],
    "West Bengal": [
        "Kolkata",
        "Howrah",
        "Durgapur",
        "Asansol",
        "Siliguri",
        "Malda",
        "Bardhaman",
        "Baharampur",
        "Kharagpur",
        "Cooch Behar",
    ],
}


# -----------------------------
# Static soil and crop data helpers
# -----------------------------
def get_soil_data(state: str) -> dict | None:
    soil_data = {
        "Andhra Pradesh": {"ph": 7.2, "type": "Red Soil", "fertility": "High", "nitrogen": "Medium", "phosphorus": "High", "potassium": "Medium"},
        "Arunachal Pradesh": {"ph": 5.8, "type": "Forest Soil", "fertility": "Medium", "nitrogen": "High", "phosphorus": "Low", "potassium": "Medium"},
        "Assam": {"ph": 6.0, "type": "Alluvial Soil", "fertility": "High", "nitrogen": "High", "phosphorus": "Medium", "potassium": "High"},
        "Bihar": {"ph": 7.0, "type": "Alluvial Soil", "fertility": "Very High", "nitrogen": "High", "phosphorus": "High", "potassium": "High"},
        "Chhattisgarh": {"ph": 6.5, "type": "Red Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "Medium", "potassium": "High"},
        "Goa": {"ph": 6.8, "type": "Laterite Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "High", "potassium": "Low"},
        "Gujarat": {"ph": 7.8, "type": "Black Soil", "fertility": "High", "nitrogen": "Medium", "phosphorus": "High", "potassium": "Medium"},
        "Haryana": {"ph": 7.5, "type": "Alluvial Soil", "fertility": "High", "nitrogen": "Medium", "phosphorus": "High", "potassium": "High"},
        "Himachal Pradesh": {"ph": 6.2, "type": "Mountain Soil", "fertility": "Medium", "nitrogen": "Medium", "phosphorus": "Low", "potassium": "Medium"},
        "Jharkhand": {"ph": 6.0, "type": "Red Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "Medium", "potassium": "High"},
        "Karnataka": {"ph": 6.2, "type": "Red Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "Medium", "potassium": "High"},
        "Kerala": {"ph": 5.5, "type": "Laterite Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "High", "potassium": "Low"},
        "Madhya Pradesh": {"ph": 7.0, "type": "Black Soil", "fertility": "High", "nitrogen": "Medium", "phosphorus": "High", "potassium": "Medium"},
        "Maharashtra": {"ph": 6.8, "type": "Black Soil", "fertility": "High", "nitrogen": "Medium", "phosphorus": "High", "potassium": "Medium"},
        "Manipur": {"ph": 6.0, "type": "Forest Soil", "fertility": "Medium", "nitrogen": "High", "phosphorus": "Low", "potassium": "Medium"},
        "Meghalaya": {"ph": 5.8, "type": "Forest Soil", "fertility": "Medium", "nitrogen": "High", "phosphorus": "Low", "potassium": "Medium"},
        "Mizoram": {"ph": 5.5, "type": "Forest Soil", "fertility": "Medium", "nitrogen": "High", "phosphorus": "Low", "potassium": "Medium"},
        "Nagaland": {"ph": 5.8, "type": "Forest Soil", "fertility": "Medium", "nitrogen": "High", "phosphorus": "Low", "potassium": "Medium"},
        "Odisha": {"ph": 6.5, "type": "Red Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "Medium", "potassium": "High"},
        "Punjab": {"ph": 7.5, "type": "Alluvial Soil", "fertility": "Very High", "nitrogen": "High", "phosphorus": "High", "potassium": "High"},
        "Rajasthan": {"ph": 8.2, "type": "Desert Soil", "fertility": "Low", "nitrogen": "Low", "phosphorus": "Low", "potassium": "Medium"},
        "Sikkim": {"ph": 6.0, "type": "Mountain Soil", "fertility": "Medium", "nitrogen": "Medium", "phosphorus": "Low", "potassium": "Medium"},
        "Tamil Nadu": {"ph": 7.1, "type": "Alluvial Soil", "fertility": "Very High", "nitrogen": "High", "phosphorus": "High", "potassium": "High"},
        "Telangana": {"ph": 6.8, "type": "Red Soil", "fertility": "Medium", "nitrogen": "Low", "phosphorus": "Medium", "potassium": "High"},
        "Tripura": {"ph": 6.0, "type": "Forest Soil", "fertility": "Medium", "nitrogen": "High", "phosphorus": "Low", "potassium": "Medium"},
        "Uttar Pradesh": {"ph": 7.2, "type": "Alluvial Soil", "fertility": "Very High", "nitrogen": "High", "phosphorus": "High", "potassium": "High"},
        "Uttarakhand": {"ph": 6.5, "type": "Mountain Soil", "fertility": "Medium", "nitrogen": "Medium", "phosphorus": "Low", "potassium": "Medium"},
        "West Bengal": {"ph": 6.5, "type": "Alluvial Soil", "fertility": "High", "nitrogen": "High", "phosphorus": "Medium", "potassium": "High"},
    }
    return soil_data.get(state)


def get_crop_recommendations(state: str, city: str, weather: dict) -> dict | None:
    if not weather:
        return None

    month = datetime.now().month
    if month in [6, 7, 8, 9]:
        season = "Kharif"
    elif month in [10, 11, 12, 1, 2]:
        season = "Rabi"
    else:
        season = "Summer"

    recs = {
        "Maharashtra": {
            "Kharif": ["Cotton", "Soybean", "Tur", "Groundnut", "Maize"],
            "Rabi": ["Wheat", "Chickpea", "Lentil", "Mustard"],
            "Summer": ["Bajra", "Jowar", "Vegetables"],
        },
        "Karnataka": {
            "Kharif": ["Rice", "Maize", "Ragi", "Groundnut", "Cotton"],
            "Rabi": ["Wheat", "Chickpea", "Sunflower", "Mustard"],
            "Summer": ["Vegetables", "Pulses"],
        },
        "Tamil Nadu": {
            "Kharif": ["Rice", "Maize", "Cotton", "Groundnut", "Sugarcane"],
            "Rabi": ["Wheat", "Chickpea", "Mustard", "Sunflower"],
            "Summer": ["Vegetables", "Pulses", "Fruits"],
        },
        "Punjab": {
            "Kharif": ["Rice", "Cotton", "Maize", "Sugarcane"],
            "Rabi": ["Wheat", "Mustard", "Chickpea", "Barley"],
            "Summer": ["Vegetables", "Fodder"],
        },
        "Gujarat": {
            "Kharif": ["Cotton", "Groundnut", "Maize", "Soybean", "Rice"],
            "Rabi": ["Wheat", "Chickpea", "Mustard", "Cumin"],
            "Summer": ["Vegetables", "Pulses"],
        },
    }

    state_recs = recs.get(state, recs.get("Maharashtra"))
    recommended = state_recs.get(season, ["Rice", "Wheat", "Vegetables"])

    temp = weather.get("temperature")
    humidity = weather.get("humidity")
    note = []
    if temp is not None:
        if temp > 35:
            note.append("High temperature - choose heat-tolerant varieties")
        elif temp < 15:
            note.append("Low temperature - protect from frost")
    if humidity is not None:
        if humidity > 80:
            note.append("High humidity - monitor for diseases")
        elif humidity < 30:
            note.append("Low humidity - increase irrigation")

    return {
        "season": season,
        "recommended": recommended[:3],
        "alternatives": recommended[3:6] if len(recommended) > 3 else [],
        "note": "; ".join(note) if note else "Conditions look normal",
        "planting_time": "June-July" if season == "Kharif" else ("Oct-Nov" if season == "Rabi" else "Mar-Apr"),
    }


# -----------------------------
# Weather API helpers (no mock)
# -----------------------------
def get_api_key() -> str | None:
    key = st.secrets.get("OPENWEATHER_API_KEY")
    return key if key and key != "YOUR_API_KEY_HERE" else None


def get_real_weather_data(city: str, state: str) -> dict | None:
    api_key = get_api_key()
    if not api_key:
        st.error("❌ OpenWeatherMap API key not found. Add it to .streamlit/secrets.toml and restart.")
        return None

    try:
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {"q": f"{city},{state},IN", "appid": api_key, "units": "metric"}
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "temperature": round(data["main"]["temp"]),
                "feels_like": round(data["main"]["feels_like"]),
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "wind": round(data["wind"]["speed"] * 3.6),
                "condition": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "visibility": round(data.get("visibility", 10000) / 1000),
                "rainfall": data.get("rain", {}).get("1h", 0) if "rain" in data else 0,
                "timestamp": datetime.fromtimestamp(data["dt"]),
                "sunrise": datetime.fromtimestamp(data["sys"]["sunrise"]),
                "sunset": datetime.fromtimestamp(data["sys"]["sunset"]),
            }
        elif resp.status_code == 401:
            st.error("❌ Invalid API key. Check your OpenWeatherMap key.")
        elif resp.status_code == 429:
            st.error("❌ API rate limit exceeded.")
        else:
            st.error(f"❌ Weather API error: {resp.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Network error: {e}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")
    return None


def get_weather_forecast(city: str, state: str) -> list | None:
    api_key = get_api_key()
    if not api_key:
        return None
    try:
        url = "http://api.openweathermap.org/data/2.5/forecast"
        params = {"q": f"{city},{state},IN", "appid": api_key, "units": "metric"}
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return None
        data = resp.json()
        daily = []
        seen = set()
        for item in data.get("list", []):
            d = datetime.fromtimestamp(item["dt"]).date()
            if d in seen:
                continue
            seen.add(d)
            daily.append(
                {
                    "date": d,
                    "temp": round(item["main"]["temp"]),
                    "humidity": item["main"]["humidity"],
                    "condition": item["weather"][0]["main"],
                    "description": item["weather"][0]["description"],
                    "wind": round(item["wind"]["speed"] * 3.6),
                }
            )
            if len(daily) >= 5:
                break
        return daily
    except Exception:
        return None


# -----------------------------
# Chart helpers
# -----------------------------
def create_weather_charts(city: str, forecast: list) -> tuple[go.Figure | None, go.Figure | None]:
    if not forecast:
        return None, None
    dates = [x["date"].strftime("%b %d") for x in forecast]
    temps = [x["temp"] for x in forecast]
    hums = [x["humidity"] for x in forecast]

    temp_fig = px.line(x=dates, y=temps, title=f"5-Day Temperature Forecast - {city}", labels={"x": "Date", "y": "°C"})
    temp_fig.update_traces(line_color="red", line_width=3, mode="lines+markers")
    temp_fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

    hum_fig = px.bar(x=dates, y=hums, title=f"5-Day Humidity Forecast - {city}", labels={"x": "Date", "y": "%"})
    hum_fig.update_traces(marker_color="blue", opacity=0.8)
    hum_fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

    return temp_fig, hum_fig


def create_soil_gauge(soil: dict) -> go.Figure | None:
    if not soil:
        return None
    ph = soil.get("ph", 6.8)
    if 6.0 <= ph <= 7.5:
        score = 85
    elif 5.5 <= ph <= 8.0:
        score = 70
    else:
        score = 50
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": "Soil Health"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "darkblue"},
                "steps": [
                    {"range": [0, 50], "color": "#fee2e2"},
                    {"range": [50, 80], "color": "#fef3c7"},
                    {"range": [80, 100], "color": "#dcfce7"},
                ],
            },
        )
    )
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


# -----------------------------
# Main app
# -----------------------------
def main() -> None:
    st.title("🌾 FarmAI - Real-Time Agricultural Dashboard")
    st.markdown("---")

    with st.sidebar:
        # Theme toggle at the top
        col1, col2 = st.columns([1, 1])
        with col1:
            toggle_theme()
        with col2:
            st.markdown("---")
        
        # Ask FarmAI section
        st.header("🤖 AI Assistant")
        st.markdown("Get personalized farming advice and insights from our AI-powered agricultural expert.")
        
        # Function to check if Chainlit is running
        def is_chainlit_running():
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(('localhost', 8000))
                sock.close()
                return result == 0
            except:
                return False
        
        # Function to start Chainlit in background
        def start_chainlit():
            try:
                venv_python = Path("venv/Scripts/python.exe")
                if not venv_python.exists():
                    venv_python = Path("venv/bin/python")
                
                if venv_python.exists():
                    # Start Chainlit in background
                    if os.name == 'nt':  # Windows
                        subprocess.Popen(
                            [str(venv_python), "-m", "chainlit", "run", "app_fixed.py", "--port", "8000"],
                            creationflags=subprocess.CREATE_NEW_CONSOLE,
                            cwd=os.getcwd()
                        )
                    else:  # Linux/Mac
                        subprocess.Popen(
                            [str(venv_python), "-m", "chainlit", "run", "app_fixed.py", "--port", "8000"],
                            cwd=os.getcwd()
                        )
                    return True
            except Exception as e:
                st.error(f"Error starting Chainlit: {str(e)}")
                return False
            return False
        
        # Check if Chainlit is running
        chainlit_running = is_chainlit_running()
        
        if st.button("💬 Ask FarmAI", type="primary", use_container_width=True, help="Open AI chatbot for farming advice"):
            # If Chainlit is not running, start it
            if not chainlit_running:
                with st.spinner("🚀 Starting Chainlit AI Assistant..."):
                    if start_chainlit():
                        # Wait a bit for Chainlit to start
                        time.sleep(3)
                        st.success("✅ Chainlit started! Opening in new tab...")
                        # Auto-open in new tab using JavaScript
                        st.markdown(
                            f'''
                            <script>
                                setTimeout(function() {{
                                    window.open("http://localhost:8000", "_blank");
                                }}, 1000);
                            </script>
                            ''',
                            unsafe_allow_html=True
                        )
                    else:
                        st.error("❌ Failed to start Chainlit. Please start it manually.")
                        st.info("💡 Run: `chainlit run app_fixed.py` in a terminal")
            else:
                # Chainlit is already running, just open it
                st.markdown(
                    f'''
                    <script>
                        window.open("http://localhost:8000", "_blank");
                    </script>
                    ''',
                    unsafe_allow_html=True
                )
            
            # Create a clickable link that opens in new tab
            st.markdown(
                f'''
                <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%); border: 2px solid #059669; border-radius: 16px; margin: 10px 0;">
                    <h3 style="color: #047857; margin: 0;">🤖 FarmAI Assistant Ready!</h3>
                    <p style="color: #1e293b; margin: 10px 0;">Click the button below to open the AI chatbot in a new tab:</p>
                    <a href="http://localhost:8000" target="_blank" style="display: inline-block; background: linear-gradient(135deg, #059669 0%, #10b981 100%); color: white; padding: 12px 24px; text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 1.1em; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); transition: all 0.3s ease;">🌐 Open FarmAI Assistant</a>
                </div>
                ''',
                unsafe_allow_html=True
            )
        
        # Show Chainlit status
        if chainlit_running:
            st.success("✅ Chainlit AI Assistant is running on port 8000")
        else:
            st.info("ℹ️ Chainlit will start automatically when you click 'Ask FarmAI'")
        
        st.markdown("---")
        
        st.header("📍 Location Settings")
        state = st.selectbox("Select State", list(INDIAN_STATES_CITIES.keys()), index=0)
        if state and state != "Select State":
            city = st.selectbox("Select City", ["Select City"] + INDIAN_STATES_CITIES[state], index=0)
        else:
            city = "Select City"

    if state == "Select State" or city == "Select City":
        st.info("Select your state and city from the sidebar to view real-time data.")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.success("🌤️ Live Weather")
        with col2:
            st.success("🌱 Soil Insights")
        with col3:
            st.success("🌾 Crop Recommendations")
        return

    st.markdown("---")

    st.success(f"📍 Showing data for: {city}, {state}")

    weather = get_real_weather_data(city, state)
    if not weather:
        st.error("Weather data unavailable. Please verify your API key and network, then try again.")
        return

    soil = get_soil_data(state)
    crops = get_crop_recommendations(state, city, weather)
    forecast = get_weather_forecast(city, state)

    # Current weather metrics with beautiful styling
    st.markdown('<div class="weather-dashboard">', unsafe_allow_html=True)
    st.header("🌤️ Real-Time Weather Dashboard")
    
    # Main weather metrics in beautiful cards
    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="color: #dc2626; margin: 0; font-size: 1.5em;">🌡️ Temperature</h3>
            <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{weather['temperature']}°C</p>
            <p style="color: #6b7280; margin: 0;">Feels like {weather['feels_like']}°C</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with mc2:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="color: #2563eb; margin: 0; font-size: 1.5em;">💧 Humidity</h3>
            <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{weather['humidity']}%</p>
            <p style="color: #6b7280; margin: 0;">Relative humidity</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with mc3:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="color: #7c3aed; margin: 0; font-size: 1.5em;">💨 Wind</h3>
            <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{weather['wind']} km/h</p>
            <p style="color: #6b7280; margin: 0;">Wind speed</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with mc4:
        st.markdown(f'''
        <div class="metric-card">
            <h3 style="color: #059669; margin: 0; font-size: 1.5em;">🌧️ Rainfall</h3>
            <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{weather['rainfall']} mm</p>
            <p style="color: #6b7280; margin: 0;">Last hour</p>
        </div>
        ''', unsafe_allow_html=True)

    # Secondary weather metrics
    dc1, dc2, dc3 = st.columns(3)
    with dc1:
        st.markdown(f'''
        <div class="metric-card">
            <h4 style="color: #7c2d12; margin: 0;">🌪️ Pressure</h4>
            <p style="font-size: 1.8em; font-weight: bold; margin: 5px 0; color: #1e293b;">{weather.get('pressure', 'N/A')} hPa</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with dc2:
        st.markdown(f'''
        <div class="metric-card">
            <h4 style="color: #1e40af; margin: 0;">👁️ Visibility</h4>
            <p style="font-size: 1.8em; font-weight: bold; margin: 5px 0; color: #1e293b;">{weather.get('visibility', 'N/A')} km</p>
        </div>
        ''', unsafe_allow_html=True)
    
    with dc3:
        st.markdown(f'''
        <div class="metric-card">
            <h4 style="color: #059669; margin: 0;">🕐 Updated</h4>
            <p style="font-size: 1.8em; font-weight: bold; margin: 5px 0; color: #1e293b;">{weather.get("timestamp", datetime.now()).strftime("%H:%M")}</p>
        </div>
        ''', unsafe_allow_html=True)

    # Weather condition with beautiful styling
    st.markdown(f'''
    <div style="background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%); 
                border: 2px solid #3b82f6; 
                border-radius: 16px; 
                padding: 20px; 
                margin: 20px 0; 
                text-align: center;
                box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);">
        <h3 style="color: #1e40af; margin: 0;">Current Weather Condition</h3>
        <p style="font-size: 1.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">
            {weather['condition']} - {weather['description'].title()}
        </p>
    </div>
    ''', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Forecast / Soil charts with beautiful styling
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("📊 Weather Forecast & Analysis")
    
    c1, c2 = st.columns(2)
    with c1:
        tfig, hfig = create_weather_charts(city, forecast)
        if tfig:
            st.markdown(f'''
            <div style="background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); 
                        border: 2px solid #0ea5e9; 
                        border-radius: 16px; 
                        padding: 20px; 
                        margin: 15px 0;">
                <h4 style="color: #0369a1; margin: 0 0 15px 0; text-align: center;">🌡️ Temperature Forecast</h4>
            </div>
            ''', unsafe_allow_html=True)
            st.plotly_chart(tfig, use_container_width=True)
    
    with c2:
        if hfig:
            st.markdown(f'''
            <div style="background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); 
                        border: 2px solid #10b981; 
                        border-radius: 16px; 
                        padding: 20px; 
                        margin: 15px 0;">
                <h4 style="color: #047857; margin: 0 0 15px 0; text-align: center;">💧 Humidity Forecast</h4>
            </div>
            ''', unsafe_allow_html=True)
            st.plotly_chart(hfig, use_container_width=True)
        else:
            sfig = create_soil_gauge(soil)
            if sfig:
                st.markdown(f'''
                <div style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); 
                            border: 2px solid #f59e0b; 
                            border-radius: 16px; 
                            padding: 20px; 
                            margin: 15px 0;">
                    <h4 style="color: #d97706; margin: 0 0 15px 0; text-align: center;">🌱 Soil Health Gauge</h4>
                </div>
                ''', unsafe_allow_html=True)
                st.plotly_chart(sfig, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Soil analysis with beautiful styling
    if soil:
        st.markdown('<div class="soil-analysis">', unsafe_allow_html=True)
        st.header("🌱 Soil Analysis & Health Assessment")
        
        sc1, sc2, sc3, sc4 = st.columns(4)
        with sc1:
            st.markdown(f'''
            <div class="metric-card">
                <h3 style="color: #dc2626; margin: 0; font-size: 1.5em;">⚗️ pH Level</h3>
                <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{soil.get("ph")}</p>
                <p style="color: #6b7280; margin: 0;">Soil acidity</p>
            </div>
            ''', unsafe_allow_html=True)
        
        with sc2:
            st.markdown(f'''
            <div class="metric-card">
                <h3 style="color: #059669; margin: 0; font-size: 1.5em;">🏗️ Soil Type</h3>
                <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{soil.get("type", "-")}</p>
                <p style="color: #6b7280; margin: 0;">Texture</p>
            </div>
            ''', unsafe_allow_html=True)
        
        with sc3:
            st.markdown(f'''
            <div class="metric-card">
                <h3 style="color: #7c3aed; margin: 0; font-size: 1.5em;">🌿 Fertility</h3>
                <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{soil.get("fertility", "-")}</p>
                <p style="color: #6b7280; margin: 0;">Nutrient content</p>
            </div>
            ''', unsafe_allow_html=True)
        
        with sc4:
            st.markdown(f'''
            <div class="metric-card">
                <h3 style="color: #2563eb; margin: 0; font-size: 1.5em;">🌱 Nitrogen</h3>
                <p style="font-size: 2.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{soil.get("nitrogen", "-")}</p>
                <p style="color: #6b7280; margin: 0;">N content</p>
            </div>
            ''', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

    # Crop recommendations with beautiful styling
    if crops:
        st.markdown('<div class="crop-recommendations">', unsafe_allow_html=True)
        st.header("🌾 Smart Crop Recommendations")
        
        rc1, rc2 = st.columns(2)
        with rc1:
            # Build the HTML content dynamically
            alternatives_html = ""
            if crops["alternatives"]:
                alternatives_html = f'''
                <h4 style="color: #047857; margin: 20px 0 10px 0;">Alternative Options</h4>
                <div style="background: rgba(255,255,255,0.7); padding: 15px; border-radius: 12px;">
                    {''.join([f'<p style="margin: 8px 0; font-size: 1.2em; color: #1e293b;">🌱 {c}</p>' for c in crops["alternatives"]])}
                </div>
                '''
            
            # Create the main content
            main_content = f'''
            <div style="background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%); 
                        border: 2px solid #059669; 
                        border-radius: 16px; 
                        padding: 20px; 
                        margin: 10px 0;">
                <h3 style="color: #047857; margin: 0;">🌱 Current Season</h3>
                <p style="font-size: 2em; font-weight: bold; margin: 10px 0; color: #1e293b;">{crops['season']}</p>
                
                <h4 style="color: #047857; margin: 20px 0 10px 0;">📅 Best Planting Time</h4>
                <p style="font-size: 1.5em; font-weight: bold; margin: 10px 0; color: #1e293b;">{crops['planting_time']}</p>
                
                <h4 style="color: #047857; margin: 20px 0 10px 0;">⭐ Top Recommendations</h4>
                <div style="background: rgba(255,255,255,0.7); padding: 15px; border-radius: 12px;">
                    {''.join([f'<p style="margin: 8px 0; font-size: 1.2em; color: #1e293b;">🌾 {c}</p>' for c in crops["recommended"]])}
                </div>
                
                {alternatives_html}
            </div>
            '''
            
            st.components.v1.html(main_content, height=450, scrolling=True)
        
        with rc2:
            # Create the weather advisory content
            advisory_content = f'''
            <div style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); 
                        border: 2px solid #f59e0b; 
                        border-radius: 16px; 
                        padding: 20px; 
                        margin: 10px 0;">
                <h3 style="color: #d97706; margin: 0;">⚠️ Weather Advisory</h3>
                <div style="background: rgba(255,255,255,0.8); padding: 20px; border-radius: 12px; margin: 15px 0;">
                    <p style="font-size: 1.3em; color: #1e293b; line-height: 1.6;">{crops["note"]}</p>
                </div>
                
                <h4 style="color: #d97706; margin: 20px 0 10px 0;">💡 Pro Tips</h4>
                <div style="background: rgba(255,255,255,0.7); padding: 15px; border-radius: 12px;">
                    <p style="margin: 8px 0; color: #1e293b;">🌱 Monitor soil moisture regularly</p>
                    <p style="margin: 8px 0; color: #1e293b;">🌤️ Check weather forecasts daily</p>
                    <p style="margin: 8px 0; color: #1e293b;">🌿 Use appropriate fertilizers</p>
                    <p style="margin: 8px 0; color: #1e293b;">🛡️ Implement pest control measures</p>
                </div>
            </div>
            '''
            
            st.components.v1.html(advisory_content, height=400, scrolling=True)
        
        st.markdown('</div>', unsafe_allow_html=True)


    # Beautiful footer
    st.markdown("---")
    st.markdown("""
    <div style="background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); 
                border: 2px solid #0ea5e9; 
                border-radius: 20px; 
                padding: 30px; 
                margin: 30px 0; 
                text-align: center;
                box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);">
        <h3 style="color: #0369a1; margin: 0 0 15px 0;">🌾 FarmAI - Your Agricultural Intelligence Partner</h3>
        <p style="color: #1e293b; font-size: 1.1em; margin: 10px 0;">Empowering farmers with real-time data, AI insights, and smart recommendations</p>
        <div style="margin: 20px 0;">
            <span style="background: #0ea5e9; color: white; padding: 8px 16px; border-radius: 20px; margin: 0 10px; display: inline-block;">🌤️ Live Weather</span>
            <span style="background: #10b981; color: white; padding: 8px 16px; border-radius: 20px; margin: 0 10px; display: inline-block;">🌱 Soil Analysis</span>
            <span style="background: #f59e0b; color: white; padding: 8px 16px; border-radius: 20px; margin: 0 10px; display: inline-block;">🌾 Crop Insights</span>
            <span style="background: #8b5cf6; color: white; padding: 8px 16px; border-radius: 20px; margin: 0 10px; display: inline-block;">🤖 AI Assistant</span>
        </div>
        <p style="color: #64748b; margin: 15px 0 0 0;">For technical support: <strong>support@farmai.com</strong></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

