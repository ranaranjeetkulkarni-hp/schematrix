import streamlit as st

from src.ui.theme import (
    apply_theme,
    render_sidebar_brand,
)

from src.ui.blast_radius_page import render_blast_radius_page


st.set_page_config(
    page_title="SCHEMATRIX | Blast Radius",
    page_icon="🎯",
    layout="wide",
)

apply_theme()
render_sidebar_brand()


# PREMIUM LAMP BACKGROUND

st.markdown(
    """
<style>

/* Cinematic lamp background */

[data-testid="stMain"] {

    background-color: #080D19 !important;

    background-image:

        radial-gradient(
            ellipse at 50% 0%,
            rgba(34, 211, 238, 0.30),
            transparent 40%
        ),

        conic-gradient(
            from 110deg at 50% 0%,
            rgba(34, 211, 238, 0.12),
            transparent 70deg,
            transparent 290deg,
            rgba(34, 211, 238, 0.12)
        ),

        radial-gradient(
            ellipse at 50% 15%,
            rgba(8, 145, 178, 0.18),
            transparent 55%
        ),

        radial-gradient(
            ellipse at 100% 100%,
            rgba(124, 58, 237, 0.12),
            transparent 50%
        ) !important;

    background-size: 110% 110% !important;

    background-repeat: no-repeat !important;

    animation: blastLampGlow 7s ease-in-out infinite alternate;
}


/* Smooth breathing lamp animation */

@keyframes blastLampGlow {

    0% {
        background-position: 50% 0%;
    }

    50% {
        background-position: 50% 35%;
    }

    100% {
        background-position: 50% 0%;
    }
}


/* Transparent content area */

[data-testid="stMainBlockContainer"] {

    background: transparent !important;
}


/* Cinematic heading */

[data-testid="stMain"] h1 {

    color: #F8FAFC !important;

    text-shadow:
        0 0 15px rgba(34, 211, 238, 0.35),
        0 0 40px rgba(34, 211, 238, 0.20),
        0 0 80px rgba(8, 145, 178, 0.15);
}


/* Visible subheadings */

[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {

    color: #F1F5F9 !important;
}


/* Visible description text */

[data-testid="stMain"] [data-testid="stCaptionContainer"] p {

    color: #CBD5E1 !important;
}


/* Glass effect metric cards */

[data-testid="stMain"] [data-testid="stMetric"] {

    background: rgba(15, 23, 42, 0.88);

    border: 1px solid rgba(34, 211, 238, 0.22);

    border-radius: 16px;

    padding: 20px;

    backdrop-filter: blur(12px);

    box-shadow:
        0 4px 25px rgba(0, 0, 0, 0.25);

    transition:
        transform 0.3s ease,
        box-shadow 0.3s ease,
        border-color 0.3s ease;
}


/* Glowing metric cards on hover */

[data-testid="stMain"] [data-testid="stMetric"]:hover {

    transform: translateY(-4px);

    border-color: #22D3EE;

    box-shadow:
        0 0 30px rgba(34, 211, 238, 0.22);
}


/* Premium primary button */

[data-testid="stMain"] button[kind="primary"] {

    background: linear-gradient(
        90deg,
        #7C3AED,
        #6366F1
    ) !important;

    color: #FFFFFF !important;

    border: 1px solid rgba(167, 139, 250, 0.35);

    border-radius: 12px;

    transition:
        transform 0.25s ease,
        box-shadow 0.25s ease;
}


/* Button hover glow */

[data-testid="stMain"] button[kind="primary"]:hover {

    background: linear-gradient(
        90deg,
        #7C3AED,
        #6366F1
    ) !important;

    color: #FFFFFF !important;

    transform: translateY(-2px);

    box-shadow:
        0 0 20px rgba(34, 211, 238, 0.30),
        0 0 40px rgba(124, 58, 237, 0.25);
}


/* Button click effect */

[data-testid="stMain"] button[kind="primary"]:active {

    color: #FFFFFF !important;

    transform: scale(0.99);
}


/* Accessibility */

@media (prefers-reduced-motion: reduce) {

    [data-testid="stMain"] {

        animation: none !important;
    }

    [data-testid="stMain"] button,
    [data-testid="stMain"] [data-testid="stMetric"] {

        transition: none !important;
    }
}

</style>
    """,
    unsafe_allow_html=True,
)


# RENDER BLAST RADIUS PAGE

render_blast_radius_page()