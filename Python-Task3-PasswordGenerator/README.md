# KeyForge — Random Password Generator

A clean, modern, beginner-friendly **Random Password Generator** built with **Python 3** and **Streamlit** using Python's cryptographically secure **`secrets`** module for **Task 3** of the **Oasis Infobyte Python Programming Internship**.

---

## Project Objective

Help users generate strong, unpredictable passwords tailored to their length and character-set requirements—with clear strength feedback, instant copy support, and proper input validation—using readable, well-structured Python code.

---

## Features

- **Cryptographically Secure Generation:** Uses Python's standard `secrets` module (instead of `random`) for strong unpredictability.
- **Customizable Length:** Choose password length from `6` to `64` characters (default `16`).
- **Character Type Selection:** Toggle **Uppercase (`A–Z`)**, **Lowercase (`a–z`)**, **Numbers (`0–9`)**, and **Symbols (`!@#$...`)**.
- **Exclude Ambiguous Characters:** Optional toggle to avoid confusing characters (`0, O, o, 1, l, I, |`).
- **Guaranteed Mix:** Ensures at least one character from each selected category appears in the password.
- **Strength & Entropy Meter:** Displays password strength (`Weak`, `Fair`, `Strong`, `Very Strong`) and estimated entropy in bits.
- **Character Breakdown Cards:** Shows exact counts of uppercase, lowercase, digits, and symbols.
- **One-Click Copy:** Uses Streamlit's clean code display box with a built-in Copy icon.
- **Input Validation:** Shows a friendly warning if no character type is selected.
- **Local & Private:** Generated passwords stay strictly in your session—never saved to disk or sent over the network.

---

## Folder Structure

```text
Python-Task3-PasswordGenerator/
├── app.py               # Streamlit dashboard UI and interaction flow
├── generator.py         # Password generation, validation, and strength logic
├── requirements.txt     # Required Python package (streamlit)
├── .gitignore           # Excludes virtual environments and caches
├── README.md            # Project documentation
├── .streamlit/
│   └── config.toml      # Light blue/navy/white Streamlit theme config
├── assets/
│   └── style.css        # Custom clean CSS styling
└── screenshots/         # Place app screenshots here
```

---

## Installation & How to Run

### 1. Create and activate a virtual environment (optional)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Run the app
```powershell
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## Testing Details

| Scenario | Expected Result | Verified |
| --- | --- | --- |
| Default options (length `16`, all groups) | Generates 16-char password containing upper, lower, digit, and symbol | Automated unit test + AppTest UI test |
| Only lowercase + numbers | Password contains only lowercase letters and digits | Automated unit test |
| Exclude ambiguous characters | Password omits `0, O, o, 1, l, I, |` | Automated unit test |
| No character type selected | Shows friendly validation warning without crashing | Automated unit test + AppTest UI test |
| Strength evaluation | Correctly labels `Weak`, `Fair`, `Strong`, `Very Strong` by entropy bits | Automated unit test |
| Regenerate button | Produces a fresh password cleanly | AppTest UI test |

---

## Screenshots

> Run `streamlit run app.py` and save screenshots inside `screenshots/`.

- `<!-- Add screenshot: screenshots/keyforge_dashboard.png -->`

---

## Author & Internship Information

- **Author:** Sanika Ananda Shriram
- **GitHub:** [https://github.com/SanikaShriram25](https://github.com/SanikaShriram25)
- **LinkedIn:** [https://www.linkedin.com/in/sanika-shriram-9a42a5343](https://www.linkedin.com/in/sanika-shriram-9a42a5343)
- **Internship Organization:** Oasis Infobyte
- **Domain:** Python Programming
- **Task:** Task 3 — Random Password Generator (`OIBSIP/Python-Task3-PasswordGenerator`)
