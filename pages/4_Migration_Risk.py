import streamlit as st

from src.ui.theme import (
    apply_theme,
    render_sidebar_brand,
)

from src.ui.risk_page import render_risk_page


st.set_page_config(
    page_title="SCHEMATRIX | Migration Risk",
    page_icon="🛡️",
    layout="wide",
)

apply_theme()
render_sidebar_brand()


# PREMIUM GLOW BACKGROUND

st.markdown(
    """
<style>

/* Main background */

[data-testid="stMain"] {
    background-color: #080B15 !important;

    background-image:
        radial-gradient(
            ellipse at 50% 0%,
            rgba(139, 92, 246, 0.30),
            transparent 55%
        ),
        radial-gradient(
            ellipse at 100% 90%,
            rgba(79, 70, 229, 0.22),
            transparent 55%
        ),
        radial-gradient(
            ellipse at 0% 70%,
            rgba(168, 85, 247, 0.12),
            transparent 50%
        ) !important;

    background-size: 150% 150% !important;

    animation: migrationGlow 9s ease-in-out infinite alternate;
}


/* Smooth moving glow */

@keyframes migrationGlow {

    0% {
        background-position: 0% 0%;
    }

    50% {
        background-position: 100% 50%;
    }

    100% {
        background-position: 50% 100%;
    }
}


/* Transparent content background */

[data-testid="stMainBlockContainer"] {
    background: transparent !important;
}


/* Visible headings */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #F8FAFC !important;
}


/* Visible descriptions */

[data-testid="stMain"] [data-testid="stCaptionContainer"] p {
    color: #CBD5E1 !important;
}


/* Premium heading glow */

[data-testid="stMain"] h1 {
    text-shadow:
        0 0 25px rgba(139, 92, 246, 0.35),
        0 0 60px rgba(139, 92, 246, 0.15);
}


/* Glass metric cards */

[data-testid="stMain"] [data-testid="stMetric"] {

    background: rgba(15, 23, 42, 0.85);

    border: 1px solid rgba(167, 139, 250, 0.25);

    border-radius: 16px;

    padding: 20px;

    backdrop-filter: blur(12px);

    box-shadow:
        0 4px 25px rgba(0, 0, 0, 0.2);

    transition:
        border-color 0.3s ease,
        box-shadow 0.3s ease;
}


/* Metric hover effect */

[data-testid="stMain"] [data-testid="stMetric"]:hover {

    border-color: #A78BFA;

    box-shadow:
        0 0 30px rgba(139, 92, 246, 0.25);
}


/* Primary button */

[data-testid="stMain"] button[kind="primary"] {

    background: linear-gradient(
        90deg,
        #7C3AED,
        #6366F1
    ) !important;

    color: white !important;

    border: 1px solid rgba(167, 139, 250, 0.3);

    border-radius: 12px;

    transition:
        box-shadow 0.3s ease,
        transform 0.3s ease;
}


/* Button glow on hover */

[data-testid="stMain"] button[kind="primary"]:hover {

    background: linear-gradient(
        90deg,
        #7C3AED,
        #6366F1
    ) !important;

    color: white !important;

    box-shadow:
        0 0 20px rgba(139, 92, 246, 0.5),
        0 0 45px rgba(139, 92, 246, 0.2);

    transform: translateY(-2px);
}


/* Button click effect */

[data-testid="stMain"] button[kind="primary"]:active {

    color: white !important;

    transform: scale(0.99);
}


/* Reduced motion accessibility */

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


# RENDER MIGRATION RISK PAGE

render_risk_page()