import streamlit as st

from src.ui.theme import (
    apply_theme,
    render_sidebar_brand,
)

from src.ui.breaking_change_page import (
    render_breaking_change_page,
)


st.set_page_config(
    page_title="SCHEMATRIX | Breaking Change Detection",
    page_icon="⚠️",
    layout="wide",
)

apply_theme()
render_sidebar_brand()


def render_beams_background():

    beams = "".join(
        f'<div class="risk-beam" style="'
        f'--x: {i * 2.6 - 15}%;'
        f'--delay: {-i * 0.37}s;'
        f'--duration: {4 + (i % 7) * 0.4}s;'
        f'--width: {1 + i % 3}px;'
        f'"></div>'
        for i in range(48)
    )

    st.markdown(
        """
<style>

/* ANIMATED BEAMS BACKGROUND */

.risk-beams-background {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
    background:
        radial-gradient(
            ellipse at 70% 20%,
            #241442,
            transparent 65%
        ),
        #080B14;
}

.risk-beams-track {
    position: absolute;
    inset: -50%;
    transform: rotate(21deg);
}

.risk-beam {
    position: absolute;
    left: var(--x);
    top: 0;
    width: var(--width);
    height: 100%;
    background: linear-gradient(
        180deg,
        transparent 0%,
        rgba(139, 92, 246, 0.08) 25%,
        rgba(139, 92, 246, 0.15) 50%,
        transparent 100%
    );
}

.risk-beam::after {
    content: "";
    position: absolute;
    width: 100%;
    height: 25%;
    top: -30%;
    background: linear-gradient(
        180deg,
        transparent,
        #6366F1,
        #A78BFA,
        #E9D5FF,
        transparent
    );
    box-shadow:
        0 0 8px #8B5CF6,
        0 0 18px #7C3AED,
        0 0 35px #6366F1;

    animation: beamTravel
        var(--duration)
        linear
        var(--delay)
        infinite;
}

@keyframes beamTravel {
    from {
        top: -30%;
        opacity: 0;
    }

    15% {
        opacity: 0.95;
    }

    85% {
        opacity: 0.95;
    }

    to {
        top: 110%;
        opacity: 0;
    }
}

/* SOFT BACKGROUND OVERLAY */

.risk-beams-background::after {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        rgba(8,11,20,0.65),
        rgba(8,11,20,0.25)
    );
}

/* STREAMLIT INTEGRATION */

.stApp {
    background: transparent !important;
}

[data-testid="stMain"] {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
}

[data-testid="stSidebar"] {
    z-index: 10;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* TEXT VISIBILITY */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #F8FAFC !important;
    text-shadow: 0 2px 12px #0008;
}

[data-testid="stMain"] 
[data-testid="stCaptionContainer"] p {
    color: #CBD5E1 !important;
}

[data-testid="stMain"]
[data-testid="stWidgetLabel"] p {
    color: #F8FAFC !important;
}

/* BUTTON VISIBILITY */

[data-testid="stMain"] .stButton button {
    background: linear-gradient(
        110deg,
        #7C3AED,
        #6366F1
    ) !important;
    color: #FFFFFF !important;
    border: 1px solid #8B5CF6 !important;
}

[data-testid="stMain"] .stButton button:hover,
[data-testid="stMain"] .stButton button:active,
[data-testid="stMain"] .stButton button:focus {
    background: #6D28D9 !important;
    color: #FFFFFF !important;
}

[data-testid="stMain"] .stButton button p {
    color: #FFFFFF !important;
}

/* REDUCED MOTION SUPPORT */

@media (prefers-reduced-motion: reduce) {
    .risk-beam::after {
        animation: none !important;
    }
}

</style>
<div class="risk-beams-background" aria-hidden="true">
<div class="risk-beams-track">
"""
        + beams
        + """
</div>
</div>
""",
        unsafe_allow_html=True,
    )


render_beams_background()

render_breaking_change_page()