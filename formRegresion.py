import pandas as pd
import streamlit as st

from utils import moda, NARANJA, cargar_modelos, costo_hilo, miles, opciones, parametros_costo, tarjeta

modelos, metricas, mejor = cargar_modelos("regresion")
mae = metricas.loc[metricas["Seleccionado"], "MAE"].iloc[0]

st.title("🧵 Puntadas y costo de hilo")
st.write(f"Estima las **puntadas por prenda** de un logo según su tamaño y ubicación, y con eso el **hilo**, el "
         f"**costo** y el **tiempo de máquina** del pedido. Se usa el **{mejor}**, el modelo con menor error.")

with st.form("form_reg"):
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown("**🧵 Logo**")
        a, b = st.columns(2)
        ancho = a.number_input("Ancho (mm)", 10, 400, 90, key="reg_ancho")
        alto = b.number_input("Alto (mm)", 5, 400, 35, key="reg_alto")
        ubic = st.selectbox("Ubicación del bordado", opciones("ubicacion"), index=moda("ubicacion"), key="reg_ubic")
    with c2, st.container(border=True):
        st.markdown("**🧾 Pedido**")
        a, b = st.columns(2)
        prenda = a.selectbox("Tipo de prenda", opciones("tipo_prenda"), index=moda("tipo_prenda"), key="reg_prenda")
        cliente = b.selectbox("Cliente", opciones("cliente"), index=moda("cliente"), key="reg_cliente")
        a, b = st.columns(2)
        cantidad = a.number_input("Cantidad de prendas", 1, 5000, 100, key="reg_cant")
        velocidad = b.number_input("Velocidad (puntadas/min)", 100, 1500, 900, 50, key="reg_vel",
                                   help="Promedio registrado de septiembre a noviembre: unas 890 puntadas/min.")
    with st.container(border=True):
        st.markdown("**💲 Supuestos de costo**")
        ppm, mpc, pc = parametros_costo("reg")
    enviado = st.form_submit_button("Estimar", type="primary", width="stretch")

if enviado:
    X = pd.DataFrame([{"ancho_mm": ancho, "alto_mm": alto, "area_cm2": ancho * alto / 100,
                       "ubicacion": ubic, "tipo_prenda": prenda, "cliente": cliente}])
    ptdas = max(float(modelos[mejor].predict(X)[0]), 0)
    total = ptdas * cantidad
    metros, conos, costo = costo_hilo(total, ppm, mpc, pc)
    minutos = total / velocidad
    st.divider()
    tarjeta(f"≈ {miles(ptdas)} puntadas por prenda",
            f"Para <b>{miles(cantidad)} prendas</b>: {miles(total)} puntadas, <b>{miles(metros)} m de hilo</b> "
            f"({miles(conos, 2)} conos), costo de hilo <b>S/ {miles(costo, 2)}</b> y unas "
            f"<b>{miles(minutos / 60, 1)} horas</b> de máquina.", NARANJA)
    st.caption(f"Modelo usado: {mejor}. Error promedio: ±{miles(mae)} puntadas por prenda.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Puntadas por prenda", miles(ptdas))
    m2.metric("Hilo del pedido", f"{miles(metros)} m")
    m3.metric("Costo de hilo", f"S/ {miles(costo, 2)}")
    m4.metric("Tiempo de máquina", f"{miles(minutos / 60, 1)} h")
    st.markdown("**Comparación con los demás modelos**")
    filas = []
    for n, m in modelos.items():
        p = max(float(m.predict(X)[0]), 0)
        _, _, c = costo_hilo(p * cantidad, ppm, mpc, pc)
        filas.append({"Modelo": n + (" ⭐" if n == mejor else ""), "Puntadas por prenda": miles(p),
                      "Costo de hilo del pedido": f"S/ {miles(c, 2)}"})
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")
