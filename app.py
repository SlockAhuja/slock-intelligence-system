import streamlit as st
import requests
import pandas as pd
import folium
from streamlit_folium import st_folium
from io import StringIO

st.set_page_config(page_title="Slock Intelligence System", layout="wide")

st.title("🧠 Slock Intelligence Dashboard")

# ---------------------------
# NEWS SECTION
# ---------------------------
st.header("🌍 Global News")

API_KEY = "4d64e1be11594145937686323ea19623"

news_list = []

try:
    url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={API_KEY}"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        articles = data["articles"]

        for article in articles[:10]:
            news_list.append({
                "title": article["title"],
                "source": article["source"]["name"]
            })

            st.subheader(article["title"])
            st.write(article["source"]["name"])
            st.write(article["url"])
            st.write("---")
    else:
        st.error("Failed to fetch news")

except:
    st.error("News API error")

# ---------------------------
# WEATHER SECTION
# ---------------------------
st.header("🌦️ Weather (Rajkot)")

weather_url = "https://api.open-meteo.com/v1/forecast?latitude=22.3&longitude=70.8&current_weather=true"

weather_data = requests.get(weather_url).json()

if "current_weather" in weather_data:
    temp = weather_data["current_weather"]["temperature"]
    wind = weather_data["current_weather"]["windspeed"]

    st.write(f"🌡️ Temperature: {temp}°C")
    st.write(f"💨 Wind Speed: {wind} km/h")

# ---------------------------
# SAMPLE DATA
# ---------------------------
st.header("📊 Sample Data View")

sample_df = pd.DataFrame({
    "Event": ["Fire Alert", "Flight Delay", "Stock Drop"],
    "Severity": ["High", "Medium", "High"]
})

st.dataframe(sample_df)

# ---------------------------
# MAP SECTION
# ---------------------------
st.header("🌍 Global Intelligence Map")

m = folium.Map(location=[22.3, 70.8], zoom_start=3)

# ---------------------------
# NASA FIRE DATA
# ---------------------------
st.header("🔥 Live Fire Detection (NASA)")

nasa_url = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/1e8c0b7e1c1f8e6a0d2e8a4f3b6f2c9d/VIIRS_SNPP_NRT/world/1"

df = pd.DataFrame()

try:
    fire_data = requests.get(nasa_url).text
    df = pd.read_csv(StringIO(fire_data))

    st.dataframe(df.head(10))

    # Filter strong fires only (optimization)
    df_filtered = df[df["bright_ti4"] > 330]

    for _, row in df_filtered.head(20).iterrows():
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=5,
            popup=f"Brightness: {row['bright_ti4']}",
        ).add_to(m)

    st.success("🔥 Fire data loaded successfully!")

except:
    st.error("Failed to load NASA data")

# Show map AFTER adding markers
st_folium(m, width=700, height=500)

# ---------------------------
# ALERT SYSTEM
# ---------------------------
st.header("🚨 Intelligence Alerts")

if not df.empty:
    high_fire_count = len(df[df["bright_ti4"] > 330])

    if high_fire_count > 20:
        st.error(f"🚨 HIGH ALERT: {high_fire_count} intense fire events detected!")
    elif high_fire_count > 5:
        st.warning(f"⚠️ Moderate Alert: {high_fire_count} fire events detected")
    else:
        st.success("✅ Situation Normal")

# ---------------------------
# REGIONAL ANALYSIS
# ---------------------------
st.subheader("🌍 Regional Analysis")

if not df.empty:
    asia_fires = df[
        (df["latitude"] > 5) & (df["latitude"] < 50) &
        (df["longitude"] > 60) & (df["longitude"] < 150)
    ]

    if len(asia_fires) > 10:
        st.warning("🔥 High fire activity detected in Asia region")

# ---------------------------
# AI SUMMARY
# ---------------------------
st.subheader("🤖 AI Summary")

if not df.empty:
    if high_fire_count > 20:
        st.write("AI Insight: Unusual spike in global fire activity.")
    elif high_fire_count > 5:
        st.write("AI Insight: Moderate fire activity detected.")
    else:
        st.write("AI Insight: No major anomalies detected.")

# ---------------------------
# NEWS CORRELATION
# ---------------------------
st.header("🧠 Intelligence Correlation")

keywords = ["fire", "wildfire", "explosion", "heat"]

matched_news = []

for news in news_list:
    for word in keywords:
        if word.lower() in news["title"].lower():
            matched_news.append(news)
            break

if matched_news:
    st.warning("🚨 Related News Detected:")
    for item in matched_news:
        st.write(f"- {item['title']} ({item['source']})")
else:
    st.success("✅ No related threat news found")

# ---------------------------
# FINAL INTELLIGENCE REPORT
# ---------------------------
st.subheader("🤖 Final Intelligence Report")

if matched_news and not df.empty and high_fire_count > 10:
    st.error("🚨 CRITICAL: Fire events + related news detected.")
elif matched_news:
    st.warning("⚠️ News matches detected events.")
else:
    st.success("✅ No major correlations detected.")