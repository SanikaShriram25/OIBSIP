"""
weather.py — OpenWeatherMap API communication and data formatting helpers for SkyCast.

This module keeps all API calls, error handling, unit conversions, and
date/time formatting separate from the Streamlit UI code in app.py.
"""

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
from typing import Any, Dict, Optional

import requests

# Official OpenWeatherMap Current Weather Data API endpoint (v2.5)
API_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT_SECONDS = 10

# Paths to local assets
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"

# Placeholder values that should be treated as "not configured"
PLACEHOLDER_KEYS = {
    "",
    "your_api_key_here",
    "your_real_api_key_here",
    "paste_your_api_key_here",
    "your_openweathermap_api_key",
    "replace_with_your_api_key",
    "api_key_here",
}


class WeatherAPIError(Exception):
    """Custom exception representing a user-friendly weather lookup error."""

    def __init__(self, code: str, title: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.title = title
        self.message = message


def _load_dotenv_file() -> None:
    """Load variables from a local .env file if python-dotenv is installed."""
    try:
        from dotenv import load_dotenv

        current_val = os.getenv("OPENWEATHER_API_KEY", "").strip().lower()
        # Re-read .env if the variable is missing or still a placeholder so users
        # can paste their real key into .env without restarting Streamlit.
        should_override = current_val in PLACEHOLDER_KEYS
        load_dotenv(BASE_DIR / ".env", override=should_override)
    except ImportError:
        # python-dotenv is optional if the user sets environment variables directly.
        pass


def get_api_key() -> Optional[str]:
    """
    Read the OpenWeatherMap API key securely from:
      1. Environment variable `OPENWEATHER_API_KEY` (including local `.env`)
      2. Streamlit secrets (`st.secrets["OPENWEATHER_API_KEY"]`)

    Returns None when the key is missing or still set to a placeholder.
    """
    _load_dotenv_file()

    env_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if env_key and env_key.lower() not in PLACEHOLDER_KEYS:
        return env_key

    # Safely check Streamlit secrets without failing when running outside Streamlit
    # or when .streamlit/secrets.toml does not exist.
    try:
        import streamlit as st

        secret_key = str(st.secrets.get("OPENWEATHER_API_KEY", "")).strip()
        if secret_key and secret_key.lower() not in PLACEHOLDER_KEYS:
            return secret_key
    except Exception:
        pass

    return None


def save_api_key_to_env(api_key: str) -> None:
    """
    Save the user's OpenWeatherMap API key to the local gitignored .env file
    and activate it for the current session without printing or logging it.
    """
    cleaned = (api_key or "").strip().strip('"').strip("'")
    if not cleaned or cleaned.lower() in PLACEHOLDER_KEYS:
        raise WeatherAPIError(
            code="validation_error",
            title="API key required",
            message="Please paste a valid OpenWeatherMap API key before saving.",
        )

    env_path = BASE_DIR / ".env"
    lines = []
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if not line.strip().startswith("OPENWEATHER_API_KEY="):
                lines.append(line)
    lines.append(f"OPENWEATHER_API_KEY={cleaned}")
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ["OPENWEATHER_API_KEY"] = cleaned


def validate_city_name(city: str) -> str:
    """Strip whitespace and ensure the user entered a non-empty city name."""
    cleaned = (city or "").strip()
    if not cleaned:
        raise WeatherAPIError(
            code="validation_error",
            title="City name required",
            message="Please enter a city name (for example: Mumbai, London, or Tokyo) before searching.",
        )
    return cleaned


def fetch_current_weather(
    city: str,
    api_key: Optional[str] = None,
    units: str = "metric",
) -> Dict[str, Any]:
    """
    Fetch current weather data for a city from the OpenWeatherMap API.

    Parameters:
        city: City name (optionally with country code, e.g., "London,GB").
        api_key: Optional explicit API key. If omitted, read via get_api_key().
        units: "metric" (Celsius, m/s) or "imperial" (Fahrenheit, mph).

    Returns:
        A structured dictionary with normalized weather values (temperatures in
        Celsius and wind speed in m/s so UI unit toggling needs no extra API call).

    Raises:
        WeatherAPIError: For validation, missing key, HTTP, network, or parse errors.
    """
    cleaned_city = validate_city_name(city)

    if units not in ("metric", "imperial"):
        raise WeatherAPIError(
            code="validation_error",
            title="Invalid unit system",
            message="Please choose either Celsius (metric) or Fahrenheit (imperial).",
        )

    resolved_key = api_key.strip() if isinstance(api_key, str) else get_api_key()
    if not resolved_key or resolved_key.lower() in PLACEHOLDER_KEYS:
        raise WeatherAPIError(
            code="missing_api_key",
            title="OpenWeatherMap API key not configured",
            message=(
                "SkyCast needs a valid OpenWeatherMap API key to fetch live weather data. "
                "Follow the setup instructions below to add your key safely."
            ),
        )

    params = {
        "q": cleaned_city,
        "appid": resolved_key,
        "units": units,
    }

    try:
        response = requests.get(
            API_BASE_URL,
            params=params,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        raise WeatherAPIError(
            code="network_error",
            title="Request timed out",
            message=(
                "The weather service took too long to respond. "
                "Please check your internet connection and try again."
            ),
        ) from None
    except requests.exceptions.ConnectionError:
        raise WeatherAPIError(
            code="network_error",
            title="Unable to connect",
            message=(
                "Could not reach the OpenWeatherMap server. "
                "Please verify your internet connection and try again."
            ),
        ) from None
    except requests.exceptions.RequestException:
        # Avoid forwarding raw exception strings because they may include the request URL/key.
        raise WeatherAPIError(
            code="network_error",
            title="Network error",
            message=(
                "A network problem occurred while contacting the weather service. "
                "Please try again in a moment."
            ),
        ) from None

    # Handle HTTP error status codes without leaking sensitive request details.
    if response.status_code == 401:
        raise WeatherAPIError(
            code="auth_error",
            title="Invalid or inactive API key",
            message=(
                "OpenWeatherMap rejected the configured API key (HTTP 401). "
                "Check that your key is copied correctly. Newly created keys can take "
                "10 minutes to 2 hours to activate."
            ),
        )

    if response.status_code == 404:
        raise WeatherAPIError(
            code="city_not_found",
            title="City not found",
            message=(
                f"We could not find weather data for '{cleaned_city}'. "
                "Please check the spelling or add a country code (for example: 'London,GB' or 'Paris,FR')."
            ),
        )

    if response.status_code == 429:
        raise WeatherAPIError(
            code="rate_limit",
            title="API rate limit reached",
            message=(
                "Too many requests were sent to OpenWeatherMap (HTTP 429). "
                "Please wait a minute and try searching again."
            ),
        )

    if response.status_code != 200:
        raise WeatherAPIError(
            code="api_error",
            title="Weather service error",
            message=(
                f"The weather service returned an unexpected error (HTTP {response.status_code}). "
                "Please try again later."
            ),
        )

    try:
        payload = response.json()
    except ValueError:
        raise WeatherAPIError(
            code="parse_error",
            title="Unexpected API response",
            message="Received an unreadable response from the weather service. Please try again.",
        ) from None

    return parse_weather_response(payload, units=units)


def parse_weather_response(payload: Dict[str, Any], units: str = "metric") -> Dict[str, Any]:
    """
    Extract and normalize relevant fields from an OpenWeatherMap JSON response.

    Internally stores temperatures in Celsius and wind speed in m/s so that
    switching between °C and °F in the interface works instantaneously.
    """
    if not isinstance(payload, dict):
        raise WeatherAPIError(
            code="parse_error",
            title="Unexpected API response",
            message="Weather data was not returned in the expected format.",
        )

    main = payload.get("main") or {}
    weather_list = payload.get("weather") or []
    wind = payload.get("wind") or {}
    sys_info = payload.get("sys") or {}

    if "temp" not in main or not weather_list or not isinstance(weather_list[0], dict):
        raise WeatherAPIError(
            code="parse_error",
            title="Incomplete weather data",
            message="The weather service response was missing required temperature or condition details.",
        )

    primary_weather = weather_list[0]

    def _to_celsius(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        numeric = float(value)
        return (numeric - 32.0) * 5.0 / 9.0 if units == "imperial" else numeric

    def _to_ms(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        numeric = float(value)
        return numeric / 2.23693629 if units == "imperial" else numeric

    raw_description = str(primary_weather.get("description", "")).strip()
    description = raw_description.title() if raw_description else "Not available"

    return {
        "city_name": str(payload.get("name") or "Unknown City"),
        "country": str(sys_info.get("country") or ""),
        "temp_c": _to_celsius(main.get("temp")),
        "feels_like_c": _to_celsius(main.get("feels_like")),
        "temp_min_c": _to_celsius(main.get("temp_min")),
        "temp_max_c": _to_celsius(main.get("temp_max")),
        "condition": str(primary_weather.get("main") or "Unknown"),
        "description": description,
        "icon_code": str(primary_weather.get("icon") or "03d"),
        "weather_id": primary_weather.get("id"),
        "humidity": main.get("humidity"),
        "pressure_hpa": main.get("pressure"),
        "wind_speed_ms": _to_ms(wind.get("speed")),
        "wind_deg": wind.get("deg"),
        "visibility_m": payload.get("visibility"),
        "sunrise_unix": sys_info.get("sunrise"),
        "sunset_unix": sys_info.get("sunset"),
        "dt_unix": payload.get("dt"),
        "timezone_offset": int(payload.get("timezone") or 0),
        "fetched_at": datetime.now(),
    }


# ---------------------------------------------------------------------------
# Unit conversion helpers
# ---------------------------------------------------------------------------

def celsius_to_fahrenheit(temp_c: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return (temp_c * 9.0 / 5.0) + 32.0


def ms_to_mph(speed_ms: float) -> float:
    """Convert wind speed from meters per second to miles per hour."""
    return speed_ms * 2.23693629


def meters_to_miles(distance_m: float) -> float:
    """Convert distance from meters to miles."""
    return distance_m / 1609.344


# ---------------------------------------------------------------------------
# Display formatting helpers
# ---------------------------------------------------------------------------

def format_temperature(temp_c: Optional[float], use_fahrenheit: bool = False) -> str:
    """Format a Celsius temperature value as °C or °F."""
    if temp_c is None:
        return "N/A"
    value = celsius_to_fahrenheit(temp_c) if use_fahrenheit else temp_c
    unit = "°F" if use_fahrenheit else "°C"
    return f"{round(value)}{unit}"


def format_wind_speed(speed_ms: Optional[float], use_fahrenheit: bool = False) -> str:
    """Format wind speed in m/s (metric) or mph (imperial)."""
    if speed_ms is None:
        return "N/A"
    if use_fahrenheit:
        return f"{ms_to_mph(speed_ms):.1f} mph"
    return f"{speed_ms:.1f} m/s"


def format_visibility(visibility_m: Optional[float], use_fahrenheit: bool = False) -> str:
    """Format visibility distance in km (metric) or mi (imperial)."""
    if visibility_m is None:
        return "N/A"
    if use_fahrenheit:
        return f"{meters_to_miles(float(visibility_m)):.1f} mi"
    return f"{float(visibility_m) / 1000.0:.1f} km"


def wind_degrees_to_compass(degrees: Optional[float]) -> str:
    """Convert meteorological wind direction in degrees to a 16-point compass label."""
    if degrees is None:
        return ""
    directions = [
        "N", "NNE", "NE", "ENE",
        "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW",
        "W", "WNW", "NW", "NNW",
    ]
    index = round((float(degrees) % 360) / 22.5) % 16
    return directions[index]


def format_current_date() -> str:
    """Return today's date in a clean readable format (e.g., Saturday, Dec 26, 2026)."""
    return datetime.now().strftime("%A, %b %d, %Y")


def format_unix_time(unix_ts: Optional[int], timezone_offset_sec: int = 0) -> str:
    """Format a Unix UTC timestamp in the city's local time (e.g., 06:42 AM)."""
    if unix_ts is None:
        return "N/A"
    city_tz = timezone(timedelta(seconds=int(timezone_offset_sec)))
    local_dt = datetime.fromtimestamp(int(unix_ts), tz=city_tz)
    return local_dt.strftime("%I:%M %p").lstrip("0") or "12:00 AM"


def format_local_datetime(unix_ts: Optional[int], timezone_offset_sec: int = 0) -> str:
    """Format a Unix UTC timestamp as city local date and time."""
    if unix_ts is None:
        return "Time unavailable"
    city_tz = timezone(timedelta(seconds=int(timezone_offset_sec)))
    local_dt = datetime.fromtimestamp(int(unix_ts), tz=city_tz)
    time_part = local_dt.strftime("%I:%M %p").lstrip("0")
    return f"{local_dt.strftime('%a, %b %d')} · {time_part} (Local)"


def format_fetched_time(fetched_at: Optional[datetime]) -> str:
    """Format the local timestamp when the weather data was retrieved."""
    if fetched_at is None:
        return "N/A"
    return fetched_at.strftime("%I:%M:%S %p").lstrip("0")


# ---------------------------------------------------------------------------
# Visual theme and icon helpers
# ---------------------------------------------------------------------------

def get_icon_filename(icon_code: str, condition: str) -> str:
    """Map OpenWeatherMap icon code or condition name to a local SVG filename."""
    code = (icon_code or "").lower()
    cond = (condition or "").lower()
    is_night = code.endswith("n")

    if code.startswith("01"):
        return "clear_night.svg" if is_night else "clear_day.svg"
    if code.startswith("02"):
        return "partly_cloudy_night.svg" if is_night else "partly_cloudy_day.svg"
    if code.startswith(("03", "04")):
        return "cloudy.svg"
    if code.startswith("09"):
        return "drizzle.svg"
    if code.startswith("10"):
        return "rain.svg"
    if code.startswith("11"):
        return "thunderstorm.svg"
    if code.startswith("13"):
        return "snow.svg"
    if code.startswith("50"):
        return "mist.svg"

    # Fallback by condition group
    if "thunder" in cond:
        return "thunderstorm.svg"
    if "drizzle" in cond:
        return "drizzle.svg"
    if "rain" in cond:
        return "rain.svg"
    if "snow" in cond:
        return "snow.svg"
    if any(word in cond for word in ("mist", "fog", "haze", "smoke", "dust", "sand", "ash")):
        return "mist.svg"
    if "clear" in cond:
        return "clear_night.svg" if is_night else "clear_day.svg"
    return "cloudy.svg"


def load_icon_svg(icon_code: str, condition: str) -> str:
    """Load the SVG markup for the matching weather icon as compact single-line HTML."""
    icon_path = ICONS_DIR / get_icon_filename(icon_code, condition)
    if not icon_path.exists():
        icon_path = ICONS_DIR / "cloudy.svg"
    if not icon_path.exists():
        return ""
    raw = icon_path.read_text(encoding="utf-8")
    # Collapse newlines and indentation so Markdown never treats SVG lines as code blocks.
    return " ".join(line.strip() for line in raw.splitlines() if line.strip())


def get_condition_theme(condition: str, icon_code: str) -> Dict[str, str]:
    """
    Return subtle blue/navy CSS theme class and label for the given weather condition.
    """
    cond = (condition or "").lower()
    is_night = (icon_code or "").lower().endswith("n")

    if "thunder" in cond:
        return {"css_class": "theme-storm", "label": "Storm Alert"}
    if "rain" in cond or "drizzle" in cond:
        return {"css_class": "theme-rain", "label": "Wet Conditions"}
    if "snow" in cond:
        return {"css_class": "theme-snow", "label": "Wintry Conditions"}
    if any(word in cond for word in ("mist", "fog", "haze", "smoke", "dust", "sand", "ash", "squall", "tornado")):
        return {"css_class": "theme-mist", "label": "Reduced Visibility"}
    if "clear" in cond:
        if is_night:
            return {"css_class": "theme-clear-night", "label": "Clear Night"}
        return {"css_class": "theme-clear-day", "label": "Clear Skies"}
    return {"css_class": "theme-clouds", "label": "Cloudy Skies"}
