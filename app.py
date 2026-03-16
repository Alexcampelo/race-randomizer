import os
from database import import_excel_to_sqlite

if not os.path.exists("racing.db"):
    import_excel_to_sqlite()

import streamlit as st
from randomizer import randomize_race, get_pp_options

st.set_page_config(page_title="Race Randomizer", page_icon="🏁", layout="centered")

st.markdown("""
<style>
.stButton > button {
    background-color: #E5041E;
    color: #FFFFFF;
    border: none;
    font-weight: bold;
    font-size: 18px;
    border-radius: 5px;
}
.stButton > button:hover {
    background-color: #0153C4;
    color: #FFFFFF;
}
.result-card {
    background-color: #1a1a1a;
    border-left: 4px solid #E5041E;
    padding: 10px 15px;
    margin: 5px 0;
    border-radius: 3px;
}
.card-label {
    color: #0153C4;
    font-size: 12px;
    font-weight: bold;
    text-transform: uppercase;
}
.card-value {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: bold;
}
.section-header {
    color: #E5041E;
    font-size: 14px;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 2px;
}
</style>
""", unsafe_allow_html=True)

def info_card(label, value):
    st.markdown(f"""
    <div class="result-card">
    <div class="card-label">{label}</div>
    <div class="card-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# --- Header ---
st.markdown("# 🏁 Race Randomizer")
st.markdown('<p class="section-header">Gran Turismo Race Generator</p>', unsafe_allow_html=True)
st.divider()

# --- Filters ---

st.markdown('<p class="section-header">⚙️ Filters</p>', unsafe_allow_html=True)

col_a, col_b = st.columns(2)

with col_a:
    pp_options = get_pp_options()
    selected_pp = st.multiselect("🚗 Car PP Range", pp_options, placeholder="All PP ranges")
    sophy_only = st.checkbox("🤖 Sophy Race Only")

weather_option = st.radio(
"🌦️ Weather Preference",
["Any Weather", "No Rain", "Force Rain"],
horizontal=True
)

no_rain = weather_option == "No Rain"
force_rain = weather_option == "Force Rain"

use_time_filter = st.checkbox("⏱️ Set Time Limits")

min_time = None
max_time = None

if use_time_filter:
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        min_time = st.number_input("Minimum time (minutes)", min_value=5, max_value=1440, value=5)
    with col_f2:
        max_time = st.number_input("Maximum time (minutes)", min_value=10, max_value=1441, value=120)

    st.divider()

if st.button("🎲 Randomize My Race!", use_container_width=True):
    result = randomize_race(
    min_time=min_time if use_time_filter else None,
    max_time=max_time if use_time_filter else None,
    allowed_pp=selected_pp if selected_pp else None,
    no_rain=no_rain,
    force_rain=force_rain,
    sophy_only=sophy_only,
)



    if result is None:
        st.error("⚠️ No valid race found with your filters! Try adjusting them.")
    else:
        st.divider()

        # --- Section: Race Location ---
        st.markdown('<p class="section-header">📍 Race Location</p>', unsafe_allow_html=True)
        r1col1, r1col2, r1col3 = st.columns(3)
        with r1col1:
            info_card("🌍 Region", result["track_region"])
        with r1col2:
            info_card("📍 Track", result["track"])
        with r1col3:
            info_card("🗺️ Layout", result["layout"])

        st.divider()

        # --- Section: Race ---
        st.markdown('<p class="section-header">🏆 Race Type</p>', unsafe_allow_html=True)
        r2col1, r2col2, r2col3 = st.columns(3)
        with r2col1:
            info_card("🏆 Race Type", result["race_type"])
        with r2col2:
            if result["race_type"] == "Endurance":
                info_card("⏱️ Race Length", f"{result['race_length']} minutes")
            else:
                info_card("🔄 Race Length", f"{result['race_length']} laps")
        with r2col3:
            if result["race_type"] == "Endurance":
                info_card("🔄 Avg Laps", f"~{result['avg_laps']} laps")
            else:
                info_card("⏱️ Avg Time", f"~{result['total_time']} minutes")

        st.divider()

        # --- Section: Car ---
        st.markdown('<p class="section-header">🚗 Car Type</p>', unsafe_allow_html=True)
        r3col1, r3col2, _ = st.columns(3)
        with r3col1:
            info_card("🚗 Car Region", result["car_region"])
        with r3col2:
            info_card("⚡ Car PP", result["car_pp"])

        st.divider()

        # --- Section: Conditions ---
        st.markdown('<p class="section-header">🌦️ Conditions</p>', unsafe_allow_html=True)
        r4col1, r4col2, _ = st.columns(3)
        with r4col1:
            info_card("🕐 Time of Day", result["time_of_day"])
        with r4col2:
            info_card("🌦️ Weather", result["weather"])

        st.divider()
        st.caption(f"⚡ Estimated lap time: {result['lap_time_min']} minutes")