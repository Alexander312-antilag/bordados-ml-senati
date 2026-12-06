import streamlit as st

from utils import cargar_datos, costo_hilo, kpi, miles

df = cargar_datos()
_, _, costo = costo_hilo(df["puntadas_totales"].sum(), 1000, 5000, 5.0)

st.title("🧵 Producción de Bordado 2026")
st.markdown("#### Indicadores y Machine Learning para un taller de bordado industrial")
st.write(
    "La empresa registra cada orden de bordado en un Excel: fecha, bordador, cliente, prenda, ubicación, tamaño del "
    "logo y puntadas. Esta app junta los **11 meses de 2026** para responder qué clientes compran más, cuánto se "
    "produjo, cuánto costó el hilo y qué tan eficiente fue el trabajo. Además usa **Machine Learning** para "
    "anticipar si un pedido será pequeño y cuántas puntadas tendrá un logo."
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi(miles(len(df)), "órdenes de bordado (ene–nov 2026)")
with c2:
    kpi(miles(df["cantidad_prendas"].sum()), "prendas bordadas")
with c3:
    kpi(f"{miles(df['puntadas_totales'].sum() / 1e6, 1)} M", "puntadas en el año")
with c4:
    kpi(f"S/ {miles(costo, 2)}", "costo de hilo estimado (cono de 5 000 m a S/ 5)")

st.divider()
st.markdown("##### ¿Qué puedes hacer en esta app?")
c1, c2, c3, c4 = st.columns(4)
with c1, st.container(border=True):
    st.markdown("#### 📊 Indicadores")
    st.write("Mejores clientes, producción por mes, por prenda y por bordador, costo de hilo y eficiencia.")
    st.page_link("indicadores.py", label="Ver indicadores", icon="➡️")
with c2, st.container(border=True):
    st.markdown("#### 📦 ¿Pedido pequeño?")
    st.write("**Clasificación.** Predice si una orden tendrá 24 prendas o menos.")
    st.page_link("formClasificacion.py", label="Predecir", icon="➡️")
with c3, st.container(border=True):
    st.markdown("#### 🧵 Puntadas y costo")
    st.write("**Regresión.** Estima las puntadas de un logo, el hilo, el costo y el tiempo de máquina.")
    st.page_link("formRegresion.py", label="Estimar", icon="➡️")
with c4, st.container(border=True):
    st.markdown("#### 📈 Métricas")
    st.write("Resultados de los 6 modelos y la justificación de los elegidos.")
    st.page_link("metricas.py", label="Ver métricas", icon="➡️")

with st.expander("📁 Ver el dataset (anonimizado)"):
    st.dataframe(df.head(50), width="stretch", hide_index=True)
    st.caption("Fuente: Excel SEGUIMIENTO 2026 de la empresa, limpiado con Data/limpiar_excel.py.")
