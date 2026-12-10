"""App de los dashboards municipales (SIAF + RENAMU + SISMEPRE), sobre la capa Gold.

Ejecutar desde la raíz del proyecto:
    .venv/bin/streamlit run consumo/streamlit/app.py
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

st.set_page_config(page_title="Finanzas municipales · Perú", page_icon="📊", layout="wide")

paginas = [
    st.Page("paginas/d1_panorama.py", title="1 · Panorama financiero", default=True),
    st.Page("paginas/d2_tributaria.py", title="2 · Gestión tributaria"),
    st.Page("paginas/d3_catastro.py", title="3 · Catastro y fiscalización"),
    st.Page("paginas/d4_cobranza.py", title="4 · Cobranza y morosidad"),
]
st.navigation(paginas).run()
