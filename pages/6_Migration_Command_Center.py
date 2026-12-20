import streamlit as st

import streamlit.components.v1 as components

from src.ui.theme import (
    apply_theme,
    render_sidebar_brand,
)

from src.ui.migration_page import (
    render_migration_page,
)

st.set_page_config(
    page_title="Migration Command Center | SCHEMATRIX",
    page_icon="⚡",
    layout="wide",
)

apply_theme()
render_sidebar_brand()

def render_topology_background():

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
}

#topology-background {
    width: 100vw;
    height: 100vh;
}
</style>

</head>

<body>

<div id="topology-background"></div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.1.9/p5.min.js"></script>

<script src="https://cdn.jsdelivr.net/npm/vanta@latest/dist/vanta.topology.min.js"></script>

<script>

VANTA.TOPOLOGY({
    el: "#topology-background",
    mouseControls: true,
    touchControls: true,
    gyroControls: false,
    minHeight: 200.00,
    minWidth: 200.00,
    scale: 1.00,
    scaleMobile: 1.00,
    color: 0x8d4e96,
    backgroundColor: 0x021d1d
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
    background: #021d1d !important;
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

</style>
        """,
        unsafe_allow_html=True,
    )


render_topology_background()

render_migration_page()