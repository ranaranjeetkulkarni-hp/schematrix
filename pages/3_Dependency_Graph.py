import streamlit as st
import streamlit.components.v1 as components

from src.ui.theme import (
    apply_theme,
    render_sidebar_brand,
)

from src.ui.dependency_page import render_dependency_page


st.set_page_config(
    page_title="SCHEMATRIX | Dependency Graph",
    page_icon="🔗",
    layout="wide",
)

apply_theme()
render_sidebar_brand()


def render_cells_background():

    components.html(
        """
<!DOCTYPE html>
<html>
<head>

<style>
html, body {
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #046068;
}

#cells-background {
    width: 100vw;
    height: 100vh;
}
</style>

</head>

<body>

<div id="cells-background"></div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r134/three.min.js"></script>

<script src="https://cdn.jsdelivr.net/npm/vanta@latest/dist/vanta.cells.min.js"></script>

<script>

VANTA.CELLS({
    el: "#cells-background",
    mouseControls: true,
    touchControls: true,
    gyroControls: false,
    minHeight: 200.00,
    minWidth: 200.00,
    scale: 1.00,
    color1: 0x08fefef,
    color2: 0x046068
});

</script>

</body>
</html>
        """,
        height=0,
        scrolling=False,
    )

    st.markdown(
        """
<style>

.stApp {
    background: #046068 !important;
}

[data-testid="stMain"] {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
}

[data-testid="stElementContainer"]:has(
    iframe[title="st.iframe"]
) {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
}

iframe[title="st.iframe"] {
    width: 100vw !important;
    height: 100vh !important;
    border: none !important;
}

[data-testid="stSidebar"] {
    z-index: 10;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* Keep dashboard headings visible */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #FFFFFF !important;
    text-shadow: 0 2px 8px rgba(0,0,0,0.7);
}

</style>
        """,
        unsafe_allow_html=True,
    )


render_cells_background()

render_dependency_page()