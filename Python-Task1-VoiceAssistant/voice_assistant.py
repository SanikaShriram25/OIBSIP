"""
voice_assistant.py — Python Voice Assistant (with Text Fallback)

Oasis Infobyte — Python Programming Internship (Task 1)
Author: Sanika Ananda Shriram

Features:
- Listens via microphone when SpeechRecognition + PyAudio are available.
- Automatically falls back to typed text input if no microphone or PyAudio is present.
- Speaks responses aloud when pyttsx3 is installed (prints text in all cases).
- Handles greetings, time, date, Google/YouTube/GitHub search, Wikipedia summaries,
  jokes, help, and graceful exit.
"""

from datetime import datetime
import random
import urllib.parse
import webbrowser

# Optional voice & web libraries (loaded safely so the assistant always runs)
try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    import wikipedia
except ImportError:
    wikipedia = None

ASSISTANT_NAME = "Nova"

JOKES = [
    "Why do Python programmers prefer dark mode? Because light attracts bugs.",
    "Why was the developer broke after building a website? Because they used up all their cache.",
    "There are only 10 kinds of people in the world: those who understand binary and those who do not.",
    "Why did the function break up with the loop? It felt stuck going in circles.",
]


def create_speech_engine():
    """Initialize text-to-speech engine if pyttsx3 is available."""
    if pyttsx3 is None:
        return None
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 170)
        return engine
    except Exception:
        return None


def speak(text: str, engine=None) -> None:
    """Print the response and speak it aloud if TTS is available."""
    print(f"\n{ASSISTANT_NAME}: {text}")
    if engine is not None:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass


def listen_voice(recognizer, microphone) -> str:
    """Capture one voice command from the microphone and convert it to text."""
    try:
        with microphone as source:
            print("\nListening... (speak clearly)")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=7)
        command = recognizer.recognize_google(audio).strip()
        print(f"You (voice): {command}")
        return command.lower()
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        speak("Sorry, I could not understand that. Please try again.")
        return ""
    except sr.RequestError:
        speak("Speech recognition service is unavailable right now. Please check your internet connection.")
        return ""
    except Exception:
        return ""


def get_greeting() -> str:
    """Return a time-appropriate greeting message."""
    hour = datetime.now().hour
    if hour < 12:
        period = "Good morning"
    elif hour < 17:
        period = "Good afternoon"
    else:
        period = "Good evening"
    return f"{period}! I am {ASSISTANT_NAME}, your Python assistant. How can I help you?"


def get_help_text() -> str:
    """Return a readable summary of supported commands."""
    return (
        "You can try saying or typing:\n"
        "  - 'hello' / 'hi'            -> Greeting\n"
        "  - 'time'                    -> Current time\n"
        "  - 'date' / 'today'          -> Today's date\n"
        "  - 'search <topic>'          -> Search on Google\n"
        "  - 'youtube <topic>'         -> Search on YouTube\n"
        "  - 'open google/youtube/github' -> Open website in browser\n"
        "  - 'who is <person>'         -> Short Wikipedia summary\n"
        "  - 'what is <topic>'         -> Short Wikipedia summary\n"
        "  - 'joke'                    -> Tell a programming joke\n"
        "  - 'help'                    -> Show this menu\n"
        "  - 'exit' / 'bye' / 'quit'   -> Close the assistant"
    )


def fetch_wikipedia_summary(topic: str) -> str:
    """Fetch a short 2-sentence Wikipedia summary if the package is installed."""
    if not topic:
        return "Please tell me what topic you would like me to look up."

    if wikipedia is None:
        url = f"https://www.google.com/search?q={urllib.parse.quote_plus(topic)}"
        webbrowser.open(url)
        return f"Wikipedia package is not installed, so I opened a Google search for '{topic}'."

    try:
        summary = wikipedia.summary(topic, sentences=2, auto_suggest=True)
        return summary
    except wikipedia.exceptions.DisambiguationError:
        return f"'{topic}' has multiple meanings. Please be more specific."
    except wikipedia.exceptions.PageError:
        return f"I could not find a Wikipedia page for '{topic}'."
    except Exception:
        return "I could not reach Wikipedia right now. Please check your internet connection."


def process_command(command: str, open_browser: bool = True):
    """
    Process a single lowercase user command.

    Returns:
        tuple[str, bool]: (response_message, should_continue)
    """
    cleaned = (command or "").strip().lower()
    if not cleaned:
        return ("", True)

    # Exit commands
    if any(word in cleaned for word in ("exit", "quit", "goodbye", "bye", "stop assistant")):
        return (f"Goodbye! Have a great day.", False)

    # Help
    if cleaned in ("help", "commands", "what can you do") or "help me" in cleaned:
        return (get_help_text(), True)

    # Greetings
    if cleaned.startswith(("hello", "hi", "hey")) or "good morning" in cleaned or "good afternoon" in cleaned or "good evening" in cleaned:
        return (get_greeting(), True)

    # Time
    if "time" in cleaned:
        now_time = datetime.now().strftime("%I:%M %p").lstrip("0")
        return (f"The current time is {now_time}.", True)

    # Date
    if "date" in cleaned or "today" in cleaned or "day is it" in cleaned:
        today = datetime.now().strftime("%A, %B %d, %Y")
        return (f"Today is {today}.", True)

    # Jokes
    if "joke" in cleaned:
        return (random.choice(JOKES), True)

    # Open common websites
    sites = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "github": "https://github.com",
    }
    if cleaned.startswith("open "):
        target = cleaned.replace("open ", "", 1).strip()
        if target in sites:
            if open_browser:
                webbrowser.open(sites[target])
            return (f"Opening {target.capitalize()}.", True)

    # YouTube search
    if cleaned.startswith("youtube "):
        query = cleaned.replace("youtube ", "", 1).strip()
        if query:
            url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(query)}"
            if open_browser:
                webbrowser.open(url)
            return (f"Searching YouTube for '{query}'.", True)
        return ("Please provide something to search on YouTube.", True)

    # Google search
    if cleaned.startswith("search for ") or cleaned.startswith("search "):
        prefix = "search for " if cleaned.startswith("search for ") else "search "
        query = cleaned.replace(prefix, "", 1).strip()
        if query:
            url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
            if open_browser:
                webbrowser.open(url)
            return (f"Searching Google for '{query}'.", True)
        return ("Please tell me what you want to search for.", True)

    # Wikipedia lookups
    for prefix in ("who is ", "what is ", "tell me about ", "wikipedia "):
        if cleaned.startswith(prefix):
            topic = cleaned.replace(prefix, "", 1).strip()
            if open_browser:
                return (fetch_wikipedia_summary(topic), True)
            return (f"Would look up '{topic}' on Wikipedia.", True)

    # Friendly fallback
    return (
        "I did not recognize that command yet. Type or say 'help' to see what I can do.",
        True,
    )


def choose_input_mode() -> tuple[str, object, object]:
    """Enable microphone mode only when SpeechRecognition and a mic are working."""
    if sr is None:
        return ("text", None, None)

    try:
        recognizer = sr.Recognizer()
        microphone = sr.Microphone()
        # Ask user whether they prefer voice or text when mic is ready
        choice = input("Choose mode — type [v] for voice or [t] for text (default: t): ").strip().lower()
        if choice == "v":
            return ("voice", recognizer, microphone)
        return ("text", None, None)
    except Exception:
        return ("text", None, None)


def main() -> None:
    """Run the main assistant interaction loop."""
    engine = create_speech_engine()
    print("=" * 56)
    print(f"  {ASSISTANT_NAME} — Python Voice Assistant (OIBSIP Task 1)")
    print("=" * 56)

    mode, recognizer, microphone = choose_input_mode()
    print(f"Active mode: {mode.upper()}  (type/say 'help' for commands, 'exit' to quit)")
    speak(get_greeting(), engine)

    running = True
    while running:
        try:
            if mode == "voice" and recognizer is not None and microphone is not None:
                command = listen_voice(recognizer, microphone)
            else:
                command = input("\nYou: ").strip()

            response, running = process_command(command)
            if response:
                speak(response, engine)
        except KeyboardInterrupt:
            speak("Assistant stopped. Goodbye!", engine)
            break


if __name__ == "__main__":
    main()
