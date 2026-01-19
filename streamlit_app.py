import json
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from astro_engine import (
    HouseSystem,
    aspects_table,
    get_astro_analytics,
    get_chart,
    get_house_analytics,
    get_IANA_tz,
    get_place_coordinates,
    houses_table,
    planets_table,
    render_astrological_chart,
)

# 1. Page Configuration
st.set_page_config(page_title="DataVirgo", layout="wide")
st.title("🌌 DataVirgo")

# 1. Initialize Session State
if "data" not in st.session_state:
    st.session_state.data = None

try:
    with open("astro_engine/astro_scores.json", "r") as f:
        st.session_state.astro_scores = json.load(f)
except FileNotFoundError:
    st.error("No astro_scores file found")

# 2. Sidebar or Main Inputs? Let's keep inputs visible for "Birth Details"
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📍 1. Birth Details",
        "🔮 2. Chart",
        "🪐 3. Placements",
        "⚖️ 4. Planetary Scores",
        "♍ 5. Astro-analytics",
    ]
)

with tab1:
    st.header("Enter Birth Information")

    place = st.text_input("Place", "Gdynia, Poland")
    # Using native date/time pickers for a better UI
    date_obj = st.date_input(
        "Date",
        value=date(2025, 12, 28),
        min_value=date(1900, 1, 1),
        max_value=date(2100, 12, 31),
    )

    st.write("**Time of Birth**")
    time_col_h, time_col_min = st.columns(2)

    with time_col_h:
        # Hours 0-23
        hour = st.selectbox("Hour", options=range(24), index=12)

    with time_col_min:
        # Minutes 0-59
        minute = st.selectbox("Minute", options=range(60), index=30)

    # Combine them into a string or time object for your engine
    # :02d ensures that 9 minutes becomes "09"
    time_str = f"{hour:02d}:{minute:02d}"

    # If your engine needs a datetime.time object:
    from datetime import time

    time_obj = time(hour, minute)

    HOUSE_LABELS = {
        HouseSystem.PLACIDUS: "Placidus",
        HouseSystem.REGIOMONTANUS: "Regiomontanus",
        HouseSystem.EQUAL_HOUSES: "Equal Houses",
        HouseSystem.WHOLE_SIGN: "Whole Sign",
        HouseSystem.TOPOCENTRIC: "Topocentric",
        HouseSystem.MORINUS: "Morinus",
    }

    house_system = st.selectbox(
        "House system",
        options=list(HOUSE_LABELS.keys()),
        format_func=lambda hs: HOUSE_LABELS[hs],
        index=list(HOUSE_LABELS.keys()).index(HouseSystem.PLACIDUS),
    )

    if st.button("Calculate Chart", type="primary"):
        with st.spinner("Calculating..."):

            try:
                # Data Retrieval
                coords = get_place_coordinates(place)
                tz_id = get_IANA_tz(
                    latitude=coords.latitude, longitude=coords.longitude
                )

                # Convert date/time objects back to strings if your engine requires strings
                date_str = date_obj.strftime("%Y-%m-%d")
                time_str = time_obj.strftime("%H:%M")

                data = get_chart(
                    date=date_str,
                    time=time_str,
                    latitude=coords.latitude,
                    longitude=coords.longitude,
                    house_system=house_system,
                    timezone_IANA_id=tz_id,
                )

                # Store in session state
                st.session_state.data = data
                st.session_state.tz_id = tz_id

                planetary_score_factors = []

                for planet in data.planets.bodies.keys():
                    planetary_score_factors.append({"planet": planet, "factor": 1})  # type: ignore

                st.session_state.score_factors = [
                    {"planet": planet, "factor": 1}
                    for planet in data.planets.bodies.keys()
                ]

            except Exception as e:
                st.error(f"Error: {str(e)}")


if st.session_state.data:
    astrological_data = st.session_state.data
    timezone_id = st.session_state.tz_id

    with tab2:
        st.success(f"Successfully calculated for Timezone: {timezone_id}")

        st.subheader("Birth Chart")

        # Create 3 columns. The chart goes in the middle.
        # [1, 2, 1] means the chart takes up 50% of the width and is centered.
        # Adjust to [1, 1, 1] to make it even smaller (33% width).
        col_left, col_chart, col_right = st.columns([1, 2, 1])

        with col_chart:
            fig = render_astrological_chart(astrological_data)
            st.pyplot(fig, clear_figure=True)

        with st.expander("View Raw JSON Data"):
            st.json(astrological_data.model_dump(), expanded=False)

    with tab3:

        # Secondary Tables
        col_a, col_b, col_c = st.columns([2, 1, 1])
        with col_a:
            st.subheader("Planetary Positions")
            st.dataframe(planets_table(astrological_data), width="content")
        with col_b:
            st.subheader("House Cusps")
            st.dataframe(houses_table(astrological_data), width="content")
        with col_c:
            st.subheader("Aspects")
            st.dataframe(aspects_table(astrological_data), width="content")
else:
    with tab2:
        st.info("Please enter details in the 'Birth Details' tab and click Calculate.")
    with tab3:
        st.info("Please enter details in the 'Birth Details' tab and click Calculate.")

with tab4:
    st.header("Planet Scores")
    st.info("Planetary Score factors")

    # We use a form to prevent the app from rerunning on every single number change
    with st.form("score_factors_form"):
        # This dictionary will capture the user's choices upon submission
        user_updated_scores = {}

        # Header Row
        head_col1, head_col2 = st.columns([2, 1])
        head_col1.write("**Celestial Body**")
        head_col2.write("**Weight (0-5)**")
        st.divider()

        # Loop through your JSON data
        for body, default_weight in st.session_state.astro_scores.items():
            col1, col2 = st.columns([2, 1])

            with col1:
                # Using markdown for a clean, aligned label
                st.markdown(f"**{body}**")

            with col2:
                # The 'value' is pulled directly from your JSON
                user_updated_scores[body] = st.number_input(
                    label=f"Weight for {body}",
                    min_value=0,
                    max_value=5,
                    step=1,
                    value=int(default_weight),
                    key=f"weight_{body}",
                    label_visibility="collapsed",
                )

        # Submit button
        submitted = st.form_submit_button("Update Calculation Weights", type="primary")

        if submitted:
            # Store the user's custom weights in session state so Tab 2/3 can use them
            st.session_state.astro_scores = user_updated_scores
            st.success("Weights applied to current session!")

with tab5:
    if st.session_state.data and st.session_state.astro_scores:
        astrological_data = st.session_state.data

        broken_down_analytics = get_astro_analytics(
            astrological_data, st.session_state.astro_scores
        )

        st.subheader("Element & Modality Distribution")
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Elements**")
            st.dataframe(
                pd.DataFrame(
                    broken_down_analytics["elements"].items(),
                    columns=["Element", "Score"],
                )
            )

        with col2:
            st.write("**Modalities**")
            st.dataframe(
                pd.DataFrame(
                    broken_down_analytics["modalities"].items(),
                    columns=["Modality", "Score"],
                )
            )

        # Assuming 'data' is your chart result and 'weights' is your score dictionary
        house_data = get_house_analytics(
            astrological_data.planets, st.session_state.astro_scores
        )

        st.header("🏠 House Analytics")

        col1, col2 = st.columns(2)

        # --- Quadrant Chart with Tilted Labels ---
        with col1:
            st.subheader("Quadrant Emphasis")

            # Convert dict to DataFrame for Altair
            df_q = pd.DataFrame(
                house_data["Quadrants"].items(), columns=["Quadrant", "Score"]
            )

            chart_q = (
                alt.Chart(df_q)
                .mark_bar(color="#ff4b4b")
                .encode(
                    x=alt.X(
                        "Quadrant:N",
                        sort=None,
                        axis=alt.Axis(labelAngle=-45, labelOverlap=False),
                    ),  # Tilts labels 45 degrees
                    y=alt.Y("Score:Q"),
                    tooltip=["Quadrant", "Score"],
                )
                .properties(height=300)
            )

            st.altair_chart(chart_q, width="stretch")

        # --- Hemisphere Chart ---
        with col2:
            st.subheader("Hemisphere Emphasis")

            df_h = pd.DataFrame(
                house_data["Hemispheres"].items(), columns=["Hemisphere", "Score"]
            )

            chart_h = (
                alt.Chart(df_h)
                .mark_bar(color="#0068c9")
                .encode(
                    x=alt.X("Hemisphere:N", sort=None, axis=alt.Axis(labelAngle=-45)),
                    y=alt.Y("Score:Q"),
                    tooltip=["Hemisphere", "Score"],
                )
                .properties(height=300)
            )

            st.altair_chart(chart_h, width="stretch")
    else:
        st.info("Please enter details in the 'Birth Details' tab and click Calculate.")
