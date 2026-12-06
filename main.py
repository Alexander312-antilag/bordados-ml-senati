import streamlit as st

from utils import estilos

st.set_page_config(page_title="Bordados ML", page_icon="🧵", layout="wide")
estilos()

pg = st.navigation([
    st.Page("inicio.py", title="Inicio", icon="🏠", default=True),
    st.Page("indicadores.py", title="Indicadores 2026", icon="📊"),
    st.Page("formClasificacion.py", title="¿Pedido pequeño?", icon="📦"),
    st.Page("formRegresion.py", title="Puntadas y costo de hilo", icon="🧵"),
    st.Page("metricas.py", title="Métricas y justificación", icon="📈"),
])

with st.sidebar:
    st.caption("Proyecto Final de Machine Learning: análisis y predicción de la producción de un taller de "
               "bordado (enero a noviembre de 2026).")
    st.caption("Clientes y bordadores anonimizados.")

pg.run()
