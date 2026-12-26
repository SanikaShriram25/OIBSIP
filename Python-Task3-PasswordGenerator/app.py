"""
app.py — KeyForge Random Password Generator (Streamlit UI).

Oasis Infobyte — Python Programming Internship (Task 3)
Author: Sanika Ananda Shriram
"""

import html
from pathlib import Path

import streamlit as st

from generator import (
    PasswordConfigError,
    build_character_pool,
    count_character_types,
    evaluate_strength,
    generate_password,
)

STYLE_PATH = Path(__file__).resolve().parent / "assets" / "style.css"

LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" '
    'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="3" y="11" width="18" height="10" rx="2"/>'
    '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>'
    '</svg>'
)


def load_css() -> None:
    """Apply custom navy/slate/white styling from assets/style.css."""
    if STYLE_PATH.exists():
        css = STYLE_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_metric_card(label: str, value: str) -> None:
    """Render a compact stat card for character breakdown."""
    card_html = "".join(
        [
            '<div class="metric-card">',
            f'<div class="metric-label">{html.escape(label)}</div>',
            f'<div class="metric-value">{html.escape(value)}</div>',
            '</div>',
        ]
    )
    st.markdown(card_html, unsafe_allow_html=True)


def main() -> None:
    """Entry point for the KeyForge Streamlit app."""
    st.set_page_config(
        page_title="KeyForge — Random Password Generator",
        page_icon="🔐",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    load_css()

    # Header
    header_html = "".join(
        [
            '<div class="kf-header">',
            f'<div class="kf-logo">{LOGO_SVG}</div>',
            '<div>',
            '<h1 class="kf-title">KeyForge</h1>',
            '<p class="kf-subtitle">Secure Random Password Generator</p>',
            '</div>',
            '</div>',
        ]
    )
    st.markdown(header_html, unsafe_allow_html=True)

    # Controls Card
    with st.container(border=True):
        length = st.slider(
            "Password Length",
            min_value=6,
            max_value=64,
            value=16,
            step=1,
            help="Longer passwords provide significantly stronger security.",
        )

        col1, col2 = st.columns(2)
        with col1:
            use_upper = st.checkbox("Uppercase Letters (A–Z)", value=True)
            use_digits = st.checkbox("Numbers (0–9)", value=True)
        with col2:
            use_lower = st.checkbox("Lowercase Letters (a–z)", value=True)
            use_symbols = st.checkbox("Symbols (!@#$...)", value=True)

        exclude_ambiguous = st.checkbox(
            "Exclude ambiguous characters (0, O, o, 1, l, I, |)",
            value=False,
        )

        generate_clicked = st.button("Generate Password", type="primary", use_container_width=True)

    # Generate initial password on first load, or whenever button is clicked
    if "current_password" not in st.session_state or generate_clicked:
        try:
            groups = build_character_pool(
                use_upper=use_upper,
                use_lower=use_lower,
                use_digits=use_digits,
                use_symbols=use_symbols,
                exclude_ambiguous=exclude_ambiguous,
            )
            pool_size = len("".join(groups.values()))
            password = generate_password(
                length=length,
                use_upper=use_upper,
                use_lower=use_lower,
                use_digits=use_digits,
                use_symbols=use_symbols,
                exclude_ambiguous=exclude_ambiguous,
            )
            st.session_state["current_password"] = password
            st.session_state["pool_size"] = pool_size
            st.session_state["config_error"] = None
        except PasswordConfigError as err:
            st.session_state["config_error"] = str(err)
            st.session_state["current_password"] = ""

    # Error display
    if st.session_state.get("config_error"):
        st.warning(st.session_state["config_error"])

    # Output Display
    password = st.session_state.get("current_password", "")
    if password:
        st.markdown('<div class="section-label">Generated Password</div>', unsafe_allow_html=True)
        # st.code provides a built-in one-click copy button and safe text rendering
        st.code(password, language=None)

        strength = evaluate_strength(password, st.session_state.get("pool_size", 1))
        strength_html = "".join(
            [
                '<div class="strength-card">',
                '<div class="strength-row">',
                f'<span class="strength-label">Strength: <strong style="color:{strength["color"]}">{html.escape(str(strength["label"]))}</strong></span>',
                f'<span class="strength-meta">~{strength["entropy_bits"]} bits entropy · {len(password)} characters</span>',
                '</div>',
                '<div class="strength-track">',
                f'<div class="strength-fill" style="width:{strength["percent"]}%;background-color:{strength["color"]};"></div>',
                '</div>',
                '</div>',
            ]
        )
        st.markdown(strength_html, unsafe_allow_html=True)

        # Character Breakdown
        counts = count_character_types(password)
        st.markdown('<div class="section-label">Character Breakdown</div>', unsafe_allow_html=True)
        r = st.columns(4)
        with r[0]:
            render_metric_card("Uppercase", str(counts["upper"]))
        with r[1]:
            render_metric_card("Lowercase", str(counts["lower"]))
        with r[2]:
            render_metric_card("Numbers", str(counts["digits"]))
        with r[3]:
            render_metric_card("Symbols", str(counts["symbols"]))

    # About & Footer
    with st.expander("About KeyForge"):
        st.write(
            "KeyForge generates cryptographically strong passwords locally inside Python using "
            "the standard-library `secrets` module. Passwords are never saved to disk or sent "
            "over the internet."
        )
        st.markdown(
            "- **Tip:** Aim for at least 12–16 characters mixing letters, numbers, and symbols.\n"
            "- **Internship:** Oasis Infobyte — Python Programming Internship (Task 3)\n"
            "- **Stack:** Python 3, Streamlit, `secrets`, `string`, `math`"
        )

    st.markdown(
        '<div class="kf-footer"><strong>KeyForge</strong> — Random Password Generator &nbsp;·&nbsp; '
        'Oasis Infobyte Python Programming Internship Project</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
