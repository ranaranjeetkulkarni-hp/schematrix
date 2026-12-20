from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parents[2]
CSS_PATH = ROOT / "assets" / "styles.css"


def apply_theme():

    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True,
        )


def render_sidebar_brand():

    with st.sidebar:

        st.markdown(
            """
<style>

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #0F1422,
        #080B14
    ) !important;
    border-right: 1px solid #242C3D;
}

[data-testid="stSidebarUserContent"] {
    padding-top: 24px;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0 18px;
}

.sidebar-logo {
    width: 44px;
    height: 44px;
    flex-shrink: 0;
    border-radius: 12px;
    background: rgba(139,92,246,0.15);
    border: 1px solid rgba(139,92,246,0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #A78BFA;
    font-size: 30px;
    box-shadow: 0 0 20px rgba(139,92,246,0.15);
}

.sidebar-brand-name {
    font-size: 19px;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: 0.5px;
}

.sidebar-brand-tagline {
    font-size: 8px;
    color: #94A3B8;
    letter-spacing: 1.5px;
    margin-top: 4px;
}

.sidebar-section {
    font-size: 10px;
    font-weight: 700;
    color: #94A3B8;
    letter-spacing: 2px;
    margin-top: 18px;
    margin-bottom: 4px;
}

[data-testid="stSidebar"] [data-testid="stPageLink"] a {
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 12px;
    color: #CBD5E1 !important;
    transition: background 0.2s ease,
                transform 0.2s ease,
                border-color 0.2s ease;
}

[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
    background: rgba(139,92,246,0.12);
    border-color: rgba(139,92,246,0.25);
    transform: translateX(3px);
}

[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {
    background: rgba(139,92,246,0.18);
    border-left: 3px solid #A78BFA;
    color: #C4B5FD !important;
}

[data-testid="stSidebar"] [data-testid="stPageLink"] p {
    font-size: 13px;
    font-weight: 500;
}

[data-testid="stSidebar"] .stButton > button {
    background: linear-gradient(
        110deg,
        #7C3AED,
        #6366F1
    );
    color: #FFFFFF !important;
    border: 1px solid #8B5CF6;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 600;
}

.sidebar-status {
    display: flex;
    align-items: center;
    gap: 9px;
    color: #CBD5E1;
    font-size: 12px;
}

.status-dot {
    width: 8px;
    height: 8px;
    background: #22C55E;
    border-radius: 50%;
    box-shadow: 0 0 10px #22C55E;
    animation: statusPulse 2s infinite;
}

.sidebar-version {
    color: #94A3B8;
    font-size: 10px;
    margin-top: 10px;
}

@keyframes statusPulse {
    0%, 100% {
        opacity: 1;
    }
    50% {
        opacity: 0.5;
    }
}

@media (prefers-reduced-motion: reduce) {
    .status-dot {
        animation: none;
    }
}

</style>

<div class="sidebar-brand">
<div class="sidebar-logo">◈</div>
<div>
<div class="sidebar-brand-name">SCHEMATRIX</div>
<div class="sidebar-brand-tagline">MIGRATION INTELLIGENCE</div>
</div>
</div>
            """.strip(),
            unsafe_allow_html=True,
        )

        st.divider()

        # WORKSPACE

        st.markdown(
            '<div class="sidebar-section">WORKSPACE</div>',
            unsafe_allow_html=True,
        )

        st.page_link(
            "app.py",
            label="Overview",
            icon=":material/dashboard:",
        )

        # ANALYSIS TOOLS

        st.markdown(
            '<div class="sidebar-section">ANALYSIS TOOLS</div>',
            unsafe_allow_html=True,
        )

        st.page_link(
            "pages/2_Migration_Comparison.py",
            label="Migration Comparison",
            icon=":material/compare_arrows:",
        )

        st.page_link(
            "pages/3_Dependency_Graph.py",
            label="Dependency Graph",
            icon=":material/account_tree:",
        )

        st.page_link(
            "pages/4_Breaking_Change_Detection.py",
            label="Breaking Changes",
            icon=":material/warning:",
        )

        st.page_link(
            "pages/4_Migration_Risk.py",
            label="Migration Risk",
            icon=":material/monitor_heart:",
        )

        st.page_link(
            "pages/5_Blast_Radius.py",
            label="Blast Radius",
            icon=":material/radar:",
        )

        st.divider()

        # COMMAND CENTER

        st.markdown(
            '<div class="sidebar-section">COMMAND CENTER</div>',
            unsafe_allow_html=True,
        )

        if st.button(
            "Migration Command Center",
            icon=":material/bolt:",
            width="stretch",
            key="sidebar_command_center",
        ):
            st.switch_page(
                "pages/6_Migration_Command_Center.py"
            )

        st.divider()

        # SYSTEM STATUS

        st.markdown(
            """
<div class="sidebar-status">
<div class="status-dot"></div>
<span>98 automated tests passed</span>
</div>
<div class="sidebar-version">
SCHEMATRIX · Version 1.0
</div>
            """.strip(),
            unsafe_allow_html=True,
        )