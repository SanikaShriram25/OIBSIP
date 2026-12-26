"""
generator.py — Secure Random Password Generator logic (KeyForge).

Oasis Infobyte — Python Programming Internship (Task 3)
Author: Sanika Ananda Shriram

Uses Python's built-in `secrets` module (cryptographically secure randomness)
instead of `random`, making generated passwords safer for real-world use.
"""

import math
import secrets
import string
from typing import Dict

# Characters that are easy to confuse visually (optional exclusion)
AMBIGUOUS_CHARS = "0Oo1lI|"

# Clean, widely accepted symbol set
SYMBOLS = "!@#$%^&*()-_=+[]{}|;:,.<>?"


class PasswordConfigError(Exception):
    """Raised when password generation options are invalid."""


def build_character_pool(
    use_upper: bool = True,
    use_lower: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> Dict[str, str]:
    """
    Build a dictionary of enabled character groups based on user selections.

    Raises:
        PasswordConfigError: If no character type is selected.
    """
    groups: Dict[str, str] = {}

    if use_upper:
        groups["upper"] = string.ascii_uppercase
    if use_lower:
        groups["lower"] = string.ascii_lowercase
    if use_digits:
        groups["digits"] = string.digits
    if use_symbols:
        groups["symbols"] = SYMBOLS

    if not groups:
        raise PasswordConfigError(
            "Please select at least one character type (uppercase, lowercase, numbers, or symbols)."
        )

    if exclude_ambiguous:
        groups = {
            name: "".join(ch for ch in chars if ch not in AMBIGUOUS_CHARS)
            for name, chars in groups.items()
        }
        groups = {name: chars for name, chars in groups.items() if chars}
        if not groups:
            raise PasswordConfigError(
                "No characters remain with your current settings. Please enable another option."
            )

    return groups


def generate_password(
    length: int = 16,
    use_upper: bool = True,
    use_lower: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> str:
    """
    Generate a cryptographically secure random password matching user preferences.

    Guarantees at least one character from each selected group when `length`
    is greater than or equal to the number of selected groups.
    """
    if not isinstance(length, int) or length < 4 or length > 128:
        raise PasswordConfigError("Password length must be an integer between 4 and 128 characters.")

    groups = build_character_pool(
        use_upper=use_upper,
        use_lower=use_lower,
        use_digits=use_digits,
        use_symbols=use_symbols,
        exclude_ambiguous=exclude_ambiguous,
    )

    combined_pool = "".join(groups.values())
    password_chars = []

    # Ensure every enabled group appears at least once (when length allows)
    if length >= len(groups):
        for chars in groups.values():
            password_chars.append(secrets.choice(chars))

    # Fill the remaining characters securely from the combined pool
    remaining = length - len(password_chars)
    for _ in range(remaining):
        password_chars.append(secrets.choice(combined_pool))

    # Shuffle securely so guaranteed characters aren't always at the front
    secrets.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)


def count_character_types(password: str) -> Dict[str, int]:
    """Count uppercase, lowercase, digit, and symbol characters in a password."""
    return {
        "upper": sum(1 for ch in password if ch in string.ascii_uppercase),
        "lower": sum(1 for ch in password if ch in string.ascii_lowercase),
        "digits": sum(1 for ch in password if ch in string.digits),
        "symbols": sum(1 for ch in password if ch not in string.ascii_letters and ch not in string.digits),
    }


def evaluate_strength(
    password: str,
    pool_size: int,
) -> Dict[str, object]:
    """
    Estimate password strength using Shannon-style pool entropy:
        entropy_bits = length * log2(pool_size)

    Returns label, bar percentage (0–100), color, and rounded entropy bits.
    """
    if not password or pool_size <= 1:
        return {"label": "Weak", "percent": 15, "color": "#b42318", "entropy_bits": 0.0}

    entropy_bits = len(password) * math.log2(pool_size)

    if entropy_bits < 40:
        return {"label": "Weak", "percent": 25, "color": "#b42318", "entropy_bits": round(entropy_bits, 1)}
    if entropy_bits < 60:
        return {"label": "Fair", "percent": 50, "color": "#b7791f", "entropy_bits": round(entropy_bits, 1)}
    if entropy_bits < 80:
        return {"label": "Strong", "percent": 75, "color": "#1d5b9b", "entropy_bits": round(entropy_bits, 1)}
    return {"label": "Very Strong", "percent": 100, "color": "#067647", "entropy_bits": round(entropy_bits, 1)}
