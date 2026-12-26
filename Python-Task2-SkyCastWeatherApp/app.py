"""
app.py — SkyCast Weather Information Application (Streamlit UI).

Oasis Infobyte — Python Programming Internship Project.
Fetches real-time weather data via weather.py using the OpenWeatherMap API.
"""

import html
from pathlib import Path
from typing import Any, Dict

import streamlit as st

from weather import (
    WeatherAPIError,
    fetch_current_weather,
    format_current_date,
    format_fetched_time,
    format_local_datetime,
    format_temperature,
    format_unix_time,
    format_visibility,
    format_wind_speed,
    get_api_key,
    get_condition_theme,
    load_icon_svg,
    save_api_key_to_env,
    wind_degrees_to_compass,
)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
STYLE_PATH = ASSETS_DIR / "style.css"

BRAND_LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"
     fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M17.5 19H9a5 5 0 0 1-.5-9.98A6 6 0 0 1 19.9 10.5 4.25 4.25 0 0 1 17.5 19Z"/>
  <circle cx="9" cy="6" r="2.2"/>
</svg>
""".strip()

WELCOME_ICON_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="32" height="32"
     fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="11" cy="11" r="7"/>
  <line x1="21" y1="21" x2="16.65" y2="16.65"/>
</svg>
""".strip()


def load_custom_css() -> None:
    """Inject local stylesheet from assets/style.css."""
    if STYLE_PATH.exists():
        css = STYLE_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_header() -> bool:
    """Render the brand header, current date, and °C / °F toggle. Return True if °F."""
    left_col, right_col = st.columns([3, 1.4], vertical_alignment="center")

    with left_col:
        st.markdown(
            f"""
            <div class="skycast-header">
              <div class="skycast-logo">{BRAND_LOGO_SVG}</div>
              <div>
                <h1 class="skycast-title">SkyCast</h1>
                <p class="skycast-subtitle">Current Weather Information Dashboard</p>
              </div>
            </div>
            <div class="skycast-date-pill">{html.escape(format_current_date())}</div>
            """,
            unsafe_allow_html=True,
        )

    with right_col:
        selected_unit = st.radio(
            "Temperature unit",
            options=["°C", "°F"],
            horizontal=True,
            index=0,
            key="unit_selector",
            label_visibility="collapsed",
        )

    return selected_unit == "°F"


def render_api_key_setup_notice() -> None:
    """Display clear setup instructions and an optional local key form when missing."""
    st.markdown(
        """
        <div class="info-card info-card-warn">
          <h3>OpenWeatherMap API Key Required</h3>
          <p>
            SkyCast uses live weather data from the OpenWeatherMap Current Weather API.
            Copy your free key from <code>home.openweathermap.org/api_keys</code> and paste
            it below (it is saved only to your local <code>.env</code> file, which Git ignores).
          </p>
          <p style="margin-top: 6px; font-size: 0.85rem; color: #52606d;">
            You can also configure <code>OPENWEATHER_API_KEY</code> manually in
            <code>.env</code>, <code>.streamlit/secrets.toml</code>, or your environment variables.
            New keys can take 10 minutes to 2 hours to activate.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form(key="api_key_setup_form", clear_on_submit=True):
        key_col, save_col = st.columns([3.6, 1.3], vertical_alignment="bottom")
        with key_col:
            entered_key = st.text_input(
                "OpenWeatherMap API Key",
                type="password",
                placeholder="Paste your API key here",
                key="api_key_input",
            )
        with save_col:
            save_clicked = st.form_submit_button("Save API Key")

    if save_clicked:
        try:
            save_api_key_to_env(entered_key)
            st.session_state["last_error"] = None
            st.rerun()
        except WeatherAPIError as err:
            render_error_card(err)


def render_error_card(error: WeatherAPIError) -> None:
    """Render a clean, user-friendly error card without exposing sensitive details."""
    variant = "info-card-warn" if error.code in ("validation_error", "missing_api_key") else "info-card-error"
    st.markdown(
        f"""
        <div class="info-card {variant}">
          <h3>{html.escape(error.title)}</h3>
          <p>{html.escape(error.message)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str, note: str = "") -> None:
    """Render a single clean metric card."""
    note_html = f'<div class="metric-note">{html.escape(note)}</div>' if note else ""
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">{html.escape(label)}</div>
          <div class="metric-value">{html.escape(value)}</div>
          {note_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_weather_dashboard(weather: Dict[str, Any], use_fahrenheit: bool) -> None:
    """Display the hero weather summary card and detailed atmospheric metric cards."""
    city = weather["city_name"]
    country = weather["country"]
    location_text = f"{city}, {country}" if country else city

    condition = weather["condition"]
    description = weather["description"]
    icon_code = weather["icon_code"]
    theme = get_condition_theme(condition, icon_code)
    icon_svg = load_icon_svg(icon_code, condition)

    temp_str = format_temperature(weather["temp_c"], use_fahrenheit)
    feels_str = format_temperature(weather["feels_like_c"], use_fahrenheit)
    min_str = format_temperature(weather["temp_min_c"], use_fahrenheit)
    max_str = format_temperature(weather["temp_max_c"], use_fahrenheit)

    has_min_max = weather["temp_min_c"] is not None and weather["temp_max_c"] is not None
    range_text = (
        f"Feels like {feels_str}  ·  High {max_str} / Low {min_str}"
        if has_min_max
        else f"Feels like {feels_str}"
    )

    local_dt_str = format_local_datetime(weather["dt_unix"], weather["timezone_offset"])
    updated_str = format_fetched_time(weather["fetched_at"])
    observed_str = format_unix_time(weather["dt_unix"], weather["timezone_offset"])

    hero_html = "".join(
        [
            f'<div class="hero-card {theme["css_class"]}">',
            '<div class="hero-top">',
            '<div>',
            f'<h2 class="hero-location">{html.escape(location_text)}</h2>',
            f'<div class="hero-local-time">{html.escape(local_dt_str)}</div>',
            f'<span class="hero-badge">{html.escape(condition)}</span>',
            '</div>',
            f'<div class="hero-icon-wrap" aria-label="{html.escape(description)}">{icon_svg}</div>',
            '</div>',
            '<div class="hero-main">',
            f'<div class="hero-temp">{html.escape(temp_str)}</div>',
            '<div class="hero-summary">',
            f'<p class="hero-description">{html.escape(description)}</p>',
            f'<p class="hero-range">{html.escape(range_text)}</p>',
            '</div>',
            '</div>',
            '<div class="hero-meta-bar">',
            f'<span>Condition category: {html.escape(theme["label"])}</span>',
            f'<span>Last updated: {html.escape(updated_str)} (Station reading: {html.escape(observed_str)} local)</span>',
            '</div>',
            '</div>',
        ]
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    # Row 1: Core atmospheric readings
    st.markdown('<div class="section-label">Atmospheric Details</div>', unsafe_allow_html=True)
    row1 = st.columns(4)

    humidity_val = f"{weather['humidity']}%" if weather["humidity"] is not None else "N/A"
    wind_val = format_wind_speed(weather["wind_speed_ms"], use_fahrenheit)
    wind_dir = wind_degrees_to_compass(weather["wind_deg"])
    wind_note = f"Direction: {wind_dir} ({weather['wind_deg']}°)" if wind_dir else "Wind direction N/A"
    pressure_val = f"{weather['pressure_hpa']} hPa" if weather["pressure_hpa"] is not None else "N/A"

    with row1[0]:
        render_metric_card("Feels Like", feels_str, "Perceived temperature")
    with row1[1]:
        render_metric_card("Humidity", humidity_val, "Relative air moisture")
    with row1[2]:
        render_metric_card("Wind Speed", wind_val, wind_note)
    with row1[3]:
        render_metric_card("Pressure", pressure_val, "Atmospheric sea-level")

    # Row 2: Temperature range, visibility, and daylight times
    st.markdown('<div class="section-label">Temperature Range & Daylight</div>', unsafe_allow_html=True)
    row2 = st.columns(4)

    min_max_val = f"{min_str} / {max_str}" if has_min_max else "N/A"
    visibility_val = format_visibility(weather["visibility_m"], use_fahrenheit)
    sunrise_val = format_unix_time(weather["sunrise_unix"], weather["timezone_offset"])
    sunset_val = format_unix_time(weather["sunset_unix"], weather["timezone_offset"])

    with row2[0]:
        render_metric_card("Min / Max", min_max_val, "Current city range")
    with row2[1]:
        render_metric_card(
            "Visibility",
            visibility_val,
            "Max reported: 10 km" if not use_fahrenheit else "Max reported: 6.2 mi",
        )
    with row2[2]:
        render_metric_card("Sunrise", sunrise_val, "Local city time")
    with row2[3]:
        render_metric_card("Sunset", sunset_val, "Local city time")


def render_welcome_state() -> None:
    """Display a calm empty-state prompt before the user performs their first search."""
    st.markdown(
        f"""
        <div class="welcome-card">
          <div class="welcome-icon">{WELCOME_ICON_SVG}</div>
          <h3>Check live weather anywhere in the world</h3>
          <p>
            Type a city name above and click <strong>Search Weather</strong> to view current
            temperature, humidity, wind speed, pressure, visibility, and sunrise/sunset times.
            For ambiguous city names, include a country code such as <em>London,GB</em> or <em>Portland,US</em>.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_about_and_footer() -> None:
    """Render the About expander and project attribution footer."""
    with st.expander("About SkyCast"):
        st.write(
            "SkyCast is a Python weather information dashboard built with Streamlit, Requests, "
            "and the official OpenWeatherMap Current Weather API. It displays real-time weather "
            "readings, supports instant switching between Celsius (°C) and Fahrenheit (°F), "
            "and handles invalid cities, missing API keys, rate limits, and network errors cleanly."
        )
        st.markdown(
            "- **Internship:** Oasis Infobyte — Python Programming Internship\n"
            "- **Data Source:** [OpenWeatherMap Current Weather API](https://openweathermap.org/current)\n"
            "- **Stack:** Python 3, Streamlit, Requests, `datetime`"
        )

    st.markdown(
        """
        <div class="skycast-footer">
          <strong>SkyCast</strong> — Weather Information Application &nbsp;·&nbsp;
          Oasis Infobyte Python Programming Internship Project<br/>
          Live weather data powered by
          <a href="https://openweathermap.org/current" target="_blank" rel="noopener noreferrer">OpenWeatherMap</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Entry point for the SkyCast Streamlit application."""
    st.set_page_config(
        page_title="SkyCast — Weather Information App",
        page_icon="🌤️",
        layout="centered",
        initial_sidebar_state="collapsed",
    )

    load_custom_css()

    # Initialize session state so toggling °C / °F keeps the last loaded result
    if "weather_data" not in st.session_state:
        st.session_state["weather_data"] = None
    if "last_error" not in st.session_state:
        st.session_state["last_error"] = None

    use_fahrenheit = render_header()

    # City search form (Enter key or Search Weather button submits)
    with st.form(key="city_search_form", clear_on_submit=False):
        input_col, btn_col = st.columns([3.6, 1.3], vertical_alignment="bottom")
        with input_col:
            city_input = st.text_input(
                "City name",
                placeholder="e.g., Mumbai, London, Tokyo",
                key="city_query",
            )
        with btn_col:
            submitted = st.form_submit_button("Search Weather")

    api_key = get_api_key()

    if submitted:
        try:
            with st.spinner("Fetching live weather data..."):
                result = fetch_current_weather(city=city_input, api_key=api_key, units="metric")
            st.session_state["weather_data"] = result
            st.session_state["last_error"] = None
        except WeatherAPIError as err:
            st.session_state["last_error"] = err
            if err.code != "validation_error":
                st.session_state["weather_data"] = None

    # Display the latest error right below the search bar for immediate feedback
    last_error = st.session_state["last_error"]
    if last_error is not None:
        if not (last_error.code == "missing_api_key" and api_key is None):
            render_error_card(last_error)

    # Show setup instructions clearly whenever no API key is configured
    if api_key is None:
        render_api_key_setup_notice()

    # Display live weather result or welcome state
    weather_data = st.session_state["weather_data"]
    if weather_data is not None:
        render_weather_dashboard(weather_data, use_fahrenheit=use_fahrenheit)
    elif api_key is not None and last_error is None:
        render_welcome_state()

    render_about_and_footer()


if __name__ == "__main__":
    main()
