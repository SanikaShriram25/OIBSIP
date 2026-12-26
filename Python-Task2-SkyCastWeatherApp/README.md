# SkyCast — Weather Information Application

A clean, modern, beginner-friendly weather dashboard built with **Python 3**, **Streamlit**, **Requests**, and the official **OpenWeatherMap Current Weather API** for the **Oasis Infobyte Python Programming Internship**.

---

## Project Objective

Develop a practical, reliable, and visually polished weather application that lets users search for any city worldwide and view real-time weather conditions fetched live from the OpenWeatherMap API—with clear error handling, secure API key management, and readable Python code suitable for internship evaluation.

---

## Features

### City Search & Validation
- Search for any city globally (supports optional ISO country codes such as `London,GB` or `Portland,US`).
- Submit via the **Search Weather** button or by pressing `Enter`.
- Validates empty and whitespace-only input with a clear message.
- Displays a friendly error card when a city cannot be found.

### Current Weather Data
- City name, country code, and local city date/time.
- Current temperature (`°C` or `°F`).
- Feels-like temperature.
- Minimum and maximum temperatures (when provided by the API).
- Primary weather condition and detailed description.
- Humidity percentage.
- Wind speed (`m/s` or `mph`) and compass direction (when available).
- Atmospheric pressure (`hPa`).
- Visibility (`km` or `mi`, when available).
- Sunrise and sunset times converted to the searched city's local timezone.

### Visualization & Usability
- Crisp minimalist SVG weather condition icons stored locally in `assets/icons/`.
- Condition-aware blue/navy/white styling that adjusts subtly for clear day/night, clouds, rain, thunderstorm, snow, and mist.
- Instant **Celsius (`°C`) / Fahrenheit (`°F`)** toggle without making extra API calls.
- Current date pill and last-updated timestamp (including station reading time).
- Responsive card layout designed for both desktop and mobile viewports.
- Collapsible **About SkyCast** section and internship attribution footer.

### Error Handling & Security
- Empty city input validation.
- Missing API key detection with clear setup instructions (no fake weather data).
- Invalid/inactive API key handling (HTTP `401`).
- Invalid city name handling (HTTP `404`).
- Rate-limit handling (HTTP `429`).
- General API/HTTP error and malformed JSON handling.
- Network timeout and connection failure handling.
- Sensitive API keys are never printed, logged, or exposed in error messages or request URLs.

---

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python 3 | Core application logic |
| Streamlit | Interactive web dashboard UI |
| Requests | HTTP communication with OpenWeatherMap API |
| python-dotenv | Loads `OPENWEATHER_API_KEY` from local `.env` |
| `datetime` (stdlib) | Current date, local city time, sunrise/sunset, and update timestamps |
| OpenWeatherMap API (v2.5) | Live current weather data |

---

## Project Folder Structure

```text
SkyCast-Weather-App/
│
├── app.py                   # Streamlit UI layout, theme rendering, and interaction flow
├── weather.py               # OpenWeatherMap API client, error handling, and formatters
├── requirements.txt         # Required Python packages
├── README.md                # Project documentation
├── .env.example             # Safe placeholder template for API key configuration
├── .gitignore               # Excludes .env, secrets, virtual envs, and caches
├── .streamlit/
│   └── config.toml          # Light blue/navy/white Streamlit theme config (no secrets)
├── docs/                    # Screenshots embedded in README.md
│
└── assets/
    ├── style.css            # Custom blue/navy/white responsive CSS theme
    └── icons/               # Minimalist local SVG weather condition icons
        ├── clear_day.svg
        ├── clear_night.svg
        ├── cloudy.svg
        ├── drizzle.svg
        ├── mist.svg
        ├── partly_cloudy_day.svg
        ├── partly_cloudy_night.svg
        ├── rain.svg
        ├── snow.svg
        └── thunderstorm.svg
```

### GitHub Repository Placement (`OIBSIP`)

When uploading this task to your GitHub repository **`OIBSIP`**, place the project files inside:

```text
OIBSIP/
└── Python-Task2-SkyCastWeatherApp/
    ├── app.py
    ├── weather.py
    ├── requirements.txt
    ├── README.md
    ├── .env.example
    ├── .gitignore
    ├── .streamlit/
    │   └── config.toml
    ├── docs/
    └── assets/
```

Before pushing, confirm that `.env` and `.streamlit/secrets.toml` are **not** committed (both are excluded by `.gitignore`).

---

## Required Python Packages

Listed in `requirements.txt`:

- `streamlit>=1.35.0`
- `requests>=2.31.0`
- `python-dotenv>=1.0.0`

---

## Installation & Setup (VS Code)

### 1. Open the project folder in Visual Studio Code
Open VS Code and open the `SkyCast-Weather-App` folder (or `Python-Task2-SkyCastWeatherApp`).

### 2. Create and activate a virtual environment
Open the integrated terminal in VS Code (`Ctrl + ~`):

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## API Key Setup

SkyCast uses the official [OpenWeatherMap Current Weather API](https://openweathermap.org/current).

1. Create a free account at [https://openweathermap.org/api](https://openweathermap.org/api).
2. Open **My API Keys** in your OpenWeatherMap dashboard and copy your key.
3. Configure the key using **one** of the three options below:

### Option A — Local `.env` file (Recommended for VS Code)
1. Copy `.env.example` and rename the copy to `.env`.
2. Replace `your_api_key_here` with your real API key:
   ```env
   OPENWEATHER_API_KEY=your_real_api_key_here
   ```

### Option B — Streamlit Secrets
Create `.streamlit/secrets.toml` in the project root:
```toml
OPENWEATHER_API_KEY = "your_real_api_key_here"
```

### Option C — Environment Variable
**Windows (PowerShell):**
```powershell
$env:OPENWEATHER_API_KEY="your_real_api_key_here"
```

**macOS / Linux:**
```bash
export OPENWEATHER_API_KEY="your_real_api_key_here"
```

> **Note:** Newly created OpenWeatherMap API keys can take anywhere from **10 minutes to 2 hours** to activate. Until activated, requests may return HTTP `401`.

---

## Running the Application

With your virtual environment activated and API key configured, run:

```bash
streamlit run app.py
```

Streamlit will start a local server and display the URL (typically `http://localhost:8501`) in your terminal. Open it in your browser.

---

## Sample Usage

1. Launch SkyCast with `streamlit run app.py`.
2. Enter a city name such as `Mumbai`, `London,GB`, or `Tokyo` in the search box.
3. Click **Search Weather** (or press `Enter`).
4. Review the hero weather summary card and atmospheric detail cards.
5. Toggle between **°C** and **°F** in the top-right corner to convert temperature, wind speed, and visibility instantly.

---

## Screenshots

### Dashboard Overview — Celsius (`°C`)
![SkyCast Dashboard Celsius](docs/dashboard_celsius.png)

### Atmospheric Details & Daylight — Celsius (`°C`)
![SkyCast Metrics Celsius](docs/metrics_celsius.png)

### Dashboard Overview — Fahrenheit (`°F`)
![SkyCast Dashboard Fahrenheit](docs/dashboard_fahrenheit.png)

### Atmospheric Details & Daylight — Fahrenheit (`°F`)
![SkyCast Metrics Fahrenheit](docs/metrics_fahrenheit.png)

---

## Testing Details

| # | Scenario | Expected Result | Verification Method |
| --- | --- | --- | --- |
| 1 | Valid city name (e.g., `Sangli`, `Mumbai`, `London`) | Parses and displays temp, feels-like, min/max, condition, humidity, wind, pressure, visibility, sunrise/sunset | Live OpenWeatherMap API test (`Sangli, IN`, `Mumbai, IN`) + mocked unit test (`London`) |
| 2 | Invalid city name (e.g., `InvalidCityXYZ`) | Displays friendly `City not found` message (HTTP `404`) | Automated unit test (mocked HTTP 404 response) |
| 3 | Empty / whitespace search input | Shows `City name required` validation message without calling API | Automated unit test |
| 4 | Missing or placeholder API key | Displays clear API key setup instructions without calling API | Automated unit test + UI verification |
| 5 | Network connection failure / timeout | Shows friendly `Unable to connect` / `Request timed out` message without leaking key | Automated unit test (mocked `ConnectionError` & `Timeout`) |
| 6 | API error response (`401`, `429`, `500`) | Shows appropriate user-friendly error without exposing the API key | Automated unit test (mocked HTTP 401, 429, 500 responses) |
| 7 | Celsius & Fahrenheit conversion | Accurately converts temperature, wind speed (`m/s` ↔ `mph`), and visibility (`km` ↔ `mi`) | Live browser verification (`Sangli, IN`, `Mumbai, IN`) + automated unit test |

> **Note:** Error-handling edge cases (`401`, `404`, `429`, `500`, connection errors, timeouts) are verified via automated mocked-HTTP tests so they are reproducible without consuming API quota. Live end-to-end weather fetching and unit toggling were verified against OpenWeatherMap using a local `.env` API key.

---

## Future Improvements

- Add a **5-day / 3-hour weather forecast** panel using OpenWeatherMap's `/data/2.5/forecast` endpoint.
- Add **recent searches** or **favorite cities** saved in the session.
- Add **city autocomplete / geolocation lookup** via OpenWeatherMap Geocoding API.
- Display **air quality index (AQI)** metrics alongside current weather.
- Add simple caching (`@st.cache_data(ttl=600)`) to minimize duplicate API requests.

---

## Author & Internship Information

- **Author:** Sanika Ananda Shriram
- **GitHub:** [https://github.com/SanikaShriram25](https://github.com/SanikaShriram25)
- **LinkedIn:** [https://www.linkedin.com/in/sanika-shriram-9a42a5343](https://www.linkedin.com/in/sanika-shriram-9a42a5343)
- **Internship Organization:** Oasis Infobyte
- **Domain:** Python Programming
- **Task:** Task 2 — SkyCast Weather Information Application (`OIBSIP/Python-Task2-SkyCastWeatherApp`)

---

*Weather data provided by [OpenWeatherMap](https://openweathermap.org/current). Built for educational purposes as part of the Oasis Infobyte Python Programming Internship.*
