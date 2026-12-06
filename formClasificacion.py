import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import moda, AZUL, MESES, NARANJA, cargar_modelos, opciones, tarjeta

modelos, metricas, mejor = cargar_modelos("clasificacion")

st.title("📦 ¿El pedido será pequeño?")
st.write(f"Predice si una orden tendrá **24 prendas o menos** (hasta 2 docenas). Se usa el **{mejor}**, el modelo "
         "más confiable según las métricas. Sirve para agrupar pedidos pequeños y planificar la semana.")

with st.form("form_clf"):
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown("**🧾 Datos del pedido**")
        cliente = st.selectbox("Cliente", opciones("cliente"), index=moda("cliente"), key="clf_cliente")
        a, b = st.columns(2)
        mes = a.selectbox("Mes", list(range(1, 13)), index=11, format_func=lambda m: MESES[m - 1], key="clf_mes")
        bordador = b.selectbox("Bordador", opciones("bordador"), index=moda("bordador"), key="clf_bordador")
        a, b = st.columns(2)
        prenda = a.selectbox("Tipo de prenda", opciones("tipo_prenda"), index=moda("tipo_prenda"), key="clf_prenda")
        ubic = b.selectbox("Ubicación del bordado", opciones("ubicacion"), index=moda("ubicacion"), key="clf_ubic")
    with c2, st.container(border=True):
        st.markdown("**🧵 Datos del logo**")
        a, b = st.columns(2)
        ancho = a.number_input("Ancho (mm)", 10, 400, 75, key="clf_ancho")
        alto = b.number_input("Alto (mm)", 5, 400, 35, key="clf_alto")
        puntadas = st.number_input("Puntadas por prenda", 100, 40000, 2600, 100, key="clf_ptdas",
                                   help="Si no la sabes, estímala en la página 'Puntadas y costo de hilo'.")
    enviado = st.form_submit_button("Predecir", type="primary", width="stretch")

if enviado:
    X = pd.DataFrame([{"mes": mes, "puntadas_por_prenda": puntadas, "ancho_mm": ancho, "alto_mm": alto,
                       "cliente": cliente, "bordador": bordador, "tipo_prenda": prenda, "ubicacion": ubic}])
    p = modelos[mejor].predict_proba(X)[0, 1]
    st.divider()
    if p >= 0.5:
        tarjeta("Resultado: pedido PEQUEÑO",
                f"Probabilidad de que tenga 24 prendas o menos: <b>{p:.1%}</b>. Conviene agruparlo con otros pedidos "
                "pequeños del mismo hilo o logo para reducir cambios de máquina.", NARANJA)
    else:
        tarjeta("Resultado: pedido GRANDE",
                f"Probabilidad de que sea pequeño: <b>{p:.1%}</b>. Se espera más de 24 prendas: reservar tiempo de "
                "máquina continuo y revisar el stock de hilo.", AZUL)
    st.caption(f"Modelo usado: {mejor} (el más confiable según las métricas).")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Probabilidad de cada categoría**")
        fig = go.Figure(go.Bar(x=[(1 - p) * 100, p * 100], y=["Grande (más de 24)", "Pequeño (24 o menos)"],
                               orientation="h", marker_color=[AZUL, NARANJA],
                               text=[f"{1 - p:.1%}", f"{p:.1%}"], textposition="auto"))
        fig.update_layout(height=230, margin=dict(l=10, r=10, t=10, b=10), xaxis=dict(range=[0, 100], title="%"))
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.markdown("**Comparación con los demás modelos**")
        filas = [{"Modelo": n + (" ⭐" if n == mejor else ""),
                  "Predicción": "Pequeño" if m.predict_proba(X)[0, 1] >= 0.5 else "Grande",
                  "Prob. pequeño": f"{m.predict_proba(X)[0, 1]:.1%}"} for n, m in modelos.items()]
        st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")
