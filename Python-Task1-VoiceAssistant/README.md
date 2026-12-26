# Nova — Python Voice Assistant

A beginner-friendly **Python Voice Assistant** with automatic text-mode fallback, built for **Task 1** of the **Oasis Infobyte Python Programming Internship**.

---

## Project Objective

Create an interactive Python assistant that responds to voice or typed commands—telling the current time and date, greeting the user, opening common websites, performing Google/YouTube searches, fetching short Wikipedia summaries, and telling jokes—with clean error handling and readable code.

---

## Features

- **Voice & Text Modes:** Uses `SpeechRecognition` + microphone when available, and automatically falls back to typed input if no microphone or `PyAudio` is installed.
- **Text-to-Speech Output:** Speaks responses aloud with `pyttsx3` (always prints readable text too).
- **Greetings:** Time-aware greetings (morning / afternoon / evening).
- **Time & Date:** Reports the current local time and full date using `datetime`.
- **Web Search & Shortcuts:** Open Google, YouTube, or GitHub, and search Google or YouTube directly.
- **Wikipedia Summaries:** Answers `who is`, `what is`, and `tell me about` queries with short 2-sentence summaries (falls back to Google search if `wikipedia` is unavailable).
- **Jokes & Help Menu:** Includes built-in programming jokes and a `help` command list.
- **Clean Error Handling:** Handles unrecognized speech, timeouts, missing packages, disambiguation errors, and network failures gracefully.

---

## Folder Structure

```text
Python-Task1-VoiceAssistant/
├── voice_assistant.py   # Main assistant logic, voice/text modes, and commands
├── requirements.txt     # Optional voice, TTS, and Wikipedia packages
├── .gitignore           # Excludes virtual environments and caches
├── README.md            # Project documentation
└── screenshots/         # Place terminal screenshots here
```

---

## Installation & Setup

### 1. Create and activate a virtual environment (optional)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

> **Note:** The assistant still works in **text mode** even if optional packages (`PyAudio`, `pyttsx3`, `wikipedia`) are not installed. To enable live microphone input on Windows, install `PyAudio` (`pip install pyaudio`).

---

## How to Run

```powershell
python voice_assistant.py
```

### Example Commands

| Command | Action |
| --- | --- |
| `hello` / `hi` | Greets you based on the time of day |
| `time` | Tells the current local time |
| `date` / `today` | Tells today's date |
| `search Python tutorials` | Opens a Google search |
| `youtube lo-fi music` | Opens a YouTube search |
| `open github` | Opens GitHub in your browser |
| `who is Alan Turing` | Reads a short Wikipedia summary |
| `joke` | Tells a programming joke |
| `help` | Shows all supported commands |
| `exit` / `bye` | Closes the assistant |

---

## Screenshots

> Run `python voice_assistant.py` and save your terminal screenshots inside `screenshots/`.

- `<!-- Add screenshot: screenshots/assistant_demo.png -->`

---

## Author & Internship Information

- **Author:** Sanika Ananda Shriram
- **GitHub:** [https://github.com/SanikaShriram25](https://github.com/SanikaShriram25)
- **LinkedIn:** [https://www.linkedin.com/in/sanika-shriram-9a42a5343](https://www.linkedin.com/in/sanika-shriram-9a42a5343)
- **Internship Organization:** Oasis Infobyte
- **Domain:** Python Programming
- **Task:** Task 1 — Voice Assistant (`OIBSIP/Python-Task1-VoiceAssistant`)
