import streamlit as st

def render_video_background():
    st.markdown(
        """
<style>
.video-background {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    z-index: 0;
    pointer-events: none;
}

.stApp {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
}

.hero-section {
    background: transparent !important;
}
</style>

<video class="video-background"
autoplay muted loop playsinline>
<source src="https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260508_215831_c6a8989c-d716-4d8d-8745-e972a2eec711.mp4" type="video/mp4">
</video>
        """.strip(),
        unsafe_allow_html=True,
    )


def render_home_page():

    render_video_background()

    st.markdown(
        """
<style>

.hero-section {
    position: relative;
    overflow: hidden;
    padding: 65px 40px;
    border: 1px solid rgba(139,92,246,0.25);
    border-radius: 24px;
    background:
        radial-gradient(
            ellipse at 85% 30%,
            rgba(124,58,237,0.22),
            transparent 50%
        ),
        linear-gradient(135deg,#0B1020,#080B14);
}

.hero-content {
    position: relative;
    z-index: 2;
    max-width: 750px;
}

.hero-label {
    color: #A78BFA;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 25px;
}

.hero-heading {
    font-size: clamp(38px,5vw,76px);
    font-weight: 900;
    line-height: 1.08;
    letter-spacing: -3px;
    color: #111827;
    margin-bottom: 25px;
}

.gradient-text {
    background: linear-gradient(
        90deg,#C4B5FD,#8B5CF6,#22D3EE
    );
    background-size: 200% auto;
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    animation: gradientMove 6s ease infinite;
}

.hero-description {
    color: #94A3B8;
    font-size: 17px;
    line-height: 1.8;
    max-width: 580px;
}

.orb {
    position: absolute;
    width: 340px;
    height: 340px;
    right: -90px;
    top: -60px;
    border-radius: 50%;
    background: #7C3AED;
    filter: blur(100px);
    opacity: 0.20;
    pointer-events: none;
    animation: orbFloat 8s ease-in-out infinite;
}

.matrix-grid {
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(
            rgba(139,92,246,0.05) 1px,
            transparent 1px
        ),
        linear-gradient(
            90deg,
            rgba(139,92,246,0.05) 1px,
            transparent 1px
        );
    background-size: 40px 40px;
    pointer-events: none;
}

.network-art {
    position: absolute;
    width: 300px;
    height: 300px;
    right: 30px;
    bottom: 20px;
    opacity: 0.65;
    pointer-events: none;
}

.network-ring {
    position: absolute;
    inset: 20px;
    border: 1px solid rgba(167,139,250,0.35);
    border-radius: 50%;
    animation: rotateRing 20s linear infinite;
}

.network-ring::before {
    content: "";
    position: absolute;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #22D3EE;
    top: 30px;
    left: 30px;
    box-shadow: 0 0 20px #22D3EE;
}

.ring-two {
    inset: 50px;
    animation-duration: 12s;
    animation-direction: reverse;
}

.ring-three {
    inset: 80px;
    animation-duration: 8s;
}

.network-core {
    position: absolute;
    inset: 110px;
    border: 1px solid #A78BFA;
    border-radius: 20px;
    background: rgba(139,92,246,0.2);
    box-shadow: 0 0 50px rgba(139,92,246,0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 38px;
    color: #C4B5FD;
    animation: orbFloat 4s ease-in-out infinite;
}

.feature-card {
    min-height: 190px;
    height: 100%;
    padding: 25px;
    box-sizing: border-box;
    border-radius: 18px;
    background: linear-gradient(
        145deg,#141B2D,#0D1220
    );
    border: 1px solid rgba(148,163,184,0.15);
    transition: transform 0.3s,
                border-color 0.3s,
                box-shadow 0.3s;
}

.feature-card:hover {
    transform: translateY(-6px);
    border-color: #8B5CF6;
    box-shadow: 0 15px 40px rgba(139,92,246,0.15);
}

.feature-icon {
    font-size: 30px;
    color: #A78BFA;
    margin-bottom: 16px;
}

.feature-title {
    color: #F8FAFC;
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 10px;
}

.feature-description {
    color: #94A3B8;
    font-size: 14px;
    line-height: 1.7;
}

.section-label {
    color: #A78BFA;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 700;
    margin-top: 30px;
}

@keyframes gradientMove {
    0%,100% {
        background-position: 0% center;
    }
    50% {
        background-position: 100% center;
    }
}

@keyframes orbFloat {
    0%,100% {
        transform: translateY(0);
    }
    50% {
        transform: translateY(18px);
    }
}

@keyframes rotateRing {
    from {
        transform: rotate(0deg);
    }
    to {
        transform: rotate(360deg);
    }
}

@media(max-width:1100px) {
    .network-art {
        opacity: 0.15;
    }
}

@media(max-width:768px) {
    .hero-section {
        padding: 35px 20px;
    }

    .hero-heading {
        letter-spacing: -1px;
    }

    .network-art {
        display: none;
    }
}

@media(prefers-reduced-motion:reduce) {
    .orb,
    .gradient-text,
    .network-ring,
    .network-core {
        animation: none;
    }

    .feature-card {
        transition: none;
    }
}

/* PREMIUM MOTION GRAPHICS */

.hero-label {
    animation: revealUp 0.7s ease-out both;
    color: #6D28D9;
}

.hero-heading {
    color: #111827;
    animation: revealUp 0.9s ease-out 0.15s both;
}

.hero-description {
    color: #374151;
    animation: revealUp 0.9s ease-out 0.3s both;
}

.gradient-text {
    background: linear-gradient(
        90deg,
        #7C3AED,
        #6366F1,
        #0891B2,
        #7C3AED
    );
    background-size: 300% auto;
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    animation: gradientMove 6s ease infinite;
}

.hero-section {
    animation: heroReveal 1s ease-out both;
}

.feature-card {
    animation: revealUp 0.8s ease-out both;
    transition: transform 0.35s ease,
                box-shadow 0.35s ease,
                border-color 0.35s ease;
}

.feature-card:hover {
    transform: translateY(-8px);
    border-color: #A78BFA;
    box-shadow: 0 15px 45px rgba(139,92,246,0.25);
}

.stButton > button {
    transition: transform 0.25s ease,
                box-shadow 0.25s ease;
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 30px rgba(124,58,237,0.3);
}

.stButton > button:active {
    transform: scale(0.98);
}

@keyframes revealUp {
    from {
        opacity: 0;
        transform: translateY(25px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes heroReveal {
    from {
        opacity: 0;
        transform: scale(0.98);
    }
    to {
        opacity: 1;
        transform: scale(1);
    }
}

@media (prefers-reduced-motion: reduce) {
    .hero-section,
    .hero-label,
    .hero-heading,
    .hero-description,
    .gradient-text,
    .feature-card {
        animation: none !important;
        transition: none !important;
    }
}

/* ADAPTIVE TEXT CONTRAST */

.adaptive-text {
    color: #FFFFFF !important;
    mix-blend-mode: difference;
}

.hero-section,
.hero-content,
.hero-heading {
    isolation: auto !important;
    animation: none !important;
    transform: none !important;
    z-index: auto !important;
}

.hero-section {
    backdrop-filter: none !important;
    background: transparent !important;
}

/* =========================================
   HOMEPAGE VISIBILITY FIX
========================================= */

/* Main page headings */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #111827 !important;
}

/* Normal text */

[data-testid="stMain"] .stMarkdown p {
    color: #374151 !important;
}

/* Input labels */

[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
    color: #111827 !important;
    font-weight: 500;
}

/* Radio button text */

[data-testid="stMain"] [data-testid="stRadio"] label p {
    color: #111827 !important;
}

/* Captions */

[data-testid="stMain"] [data-testid="stCaptionContainer"] p {
    color: #475569 !important;
}

/* Platform capabilities headings */

.section-title {
    color: #111827 !important;
}

.section-label {
    color: #6D28D9 !important;
}

.section-description {
    color: #374151 !important;
}

/* Preserve dark feature cards */

.feature-card h1,
.feature-card h2,
.feature-card h3,
.feature-card h4 {
    color: #F8FAFC !important;
}

.feature-card p {
    color: #CBD5E1 !important;
}

/* Preserve dark metric cards */

[data-testid="stMetricLabel"] p,
[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
}

/* Preserve file uploader visibility */

[data-testid="stFileUploaderDropzone"] {
    background: #111827 !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #E2E8F0 !important;
}

/* Primary button */

[data-testid="stMain"] button[kind="primary"] {
    background: linear-gradient(
        110deg,
        #7C3AED,
        #6366F1
    ) !important;
    color: #FFFFFF !important;
    border: 1px solid #8B5CF6 !important;
}

[data-testid="stMain"] button[kind="primary"]:hover,
[data-testid="stMain"] button[kind="primary"]:active,
[data-testid="stMain"] button[kind="primary"]:focus {
    background: #6D28D9 !important;
    color: #FFFFFF !important;
}

/* Secondary button visibility */

[data-testid="stMain"] button[kind="secondary"] {
    background: #111827 !important;
    color: #FFFFFF !important;
    border: 1px solid #334155 !important;
}

[data-testid="stMain"] button[kind="secondary"]:hover {
    background: #7C3AED !important;
    color: #FFFFFF !important;
    border-color: #A78BFA !important;
    box-shadow: 0 8px 25px rgba(124,58,237,0.3);
}

[data-testid="stMain"] button[kind="secondary"]:active,
[data-testid="stMain"] button[kind="secondary"]:focus {
    background: #6D28D9 !important;
    color: #FFFFFF !important;
}

/* Keep button labels visible */

[data-testid="stMain"] .stButton button p {
    color: #FFFFFF !important;
}

/* Preserve adaptive headline */

.adaptive-text {
    color: #FFFFFF !important;
    mix-blend-mode: difference;
}

</style>
        """,
        unsafe_allow_html=True,
    )

    # HERO SECTION

    st.markdown(
        """
<div class="hero-section">
<div class="matrix-grid"></div>
<div class="orb"></div>
<div class="network-art">
<div class="network-ring"></div>
<div class="network-ring ring-two"></div>
<div class="network-ring ring-three"></div>
<div class="network-core">◈</div>
</div>
<div class="hero-content">
<div class="hero-label">
NEXT-GENERATION MIGRATION INTELLIGENCE
</div>
<div class="hero-heading">
<span class="adaptive-text">Know the impact.</span><br>
<span class="gradient-text">
Before you deploy.
</span>
</div>
<div class="hero-description">
Understand database schema changes, detect
breaking changes and visualize their dependency
impact before deploying your next migration.
</div>
</div>
</div>
        """.strip(),
        unsafe_allow_html=True,
    )

    st.write("")

    # FUNCTIONAL NAVIGATION

    left, right = st.columns(2)

    with left:

        if st.button(
            "Launch Migration Command Center →",
            type="primary",
            width="stretch",
            key="home_launch",
        ):

            st.switch_page(
                "pages/6_Migration_Command_Center.py"
            )

    with right:

        if st.button(
            "Explore Dependency Graph →",
            width="stretch",
            key="home_graph",
        ):

            st.switch_page(
                "pages/3_Dependency_Graph.py"
            )

    st.divider()

    # PRODUCT STATISTICS

    a, b, c, d = st.columns(4)

    a.metric("Automated Tests Passed", "98")
    b.metric("Core Engines", "5")
    c.metric("SQL Dialect Options", "4")
    d.metric("Analysis Type", "Static")

    st.divider()

    # FEATURES

    st.markdown(
        '<div class="section-label">PLATFORM CAPABILITIES</div>',
        unsafe_allow_html=True,
    )

    st.header("One platform. Complete visibility.")

    features = [
        (
            "◈",
            "Schema Intelligence",
            "Extract tables, columns, data types, "
            "constraints and views from SQL schemas.",
        ),
        (
            "⇄",
            "Migration Comparison",
            "Compare original and proposed database "
            "schemas to identify structural changes.",
        ),
        (
            "⚠",
            "Breaking-Change Detection",
            "Identify potentially destructive changes "
            "and receive risk-based recommendations.",
        ),
        (
            "◎",
            "Dependency Mapping",
            "Explore relationships between database "
            "objects through interactive graphs.",
        ),
        (
            "◉",
            "Blast-Radius Analysis",
            "Discover direct and indirect dependencies "
            "potentially affected by schema changes.",
        ),
        (
            "▤",
            "Migration Reports",
            "Export migration findings, risk assessments "
            "and dependency impact information.",
        ),
    ]

    for start in range(0, len(features), 3):

        columns = st.columns(3)

        for column, feature in zip(
            columns,
            features[start:start + 3],
        ):

            icon, title, description = feature

            with column:

                st.markdown(
                    f"""
<div class="feature-card">
<div class="feature-icon">{icon}</div>
<div class="feature-title">{title}</div>
<div class="feature-description">
{description}
</div>
</div>
                    """.strip(),
                    unsafe_allow_html=True,
                )

        st.write("")

    st.divider()

    st.caption(
        "SCHEMATRIX • Analyze · Predict · Prevent"
    )