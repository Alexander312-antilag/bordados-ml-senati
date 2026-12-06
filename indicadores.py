import plotly.express as px
import streamlit as st

from utils import AZUL, MESES, NARANJA, cargar_datos, costo_hilo, kpi, miles, parametros_costo

df = cargar_datos()
st.title("📊 Indicadores 2026")

with st.expander("⚙️ Filtros y supuestos de costo", expanded=False):
    rango = st.select_slider("Meses", options=list(range(1, 12)), value=(1, 11),
                             format_func=lambda m: MESES[m - 1])
    ppm, mpc, pc = parametros_costo("ind")

d = df[df["mes"].between(*rango)].copy()
d["metros"], d["conos"], d["costo"] = costo_hilo(d["puntadas_totales"], ppm, mpc, pc)

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    kpi(miles(len(d)), "órdenes")
with c2:
    kpi(miles(d["cantidad_prendas"].sum()), "prendas")
with c3:
    kpi(f"{miles(d['puntadas_totales'].sum() / 1e6, 1)} M", "puntadas")
with c4:
    kpi(f"{miles(d['metros'].sum())} m", f"de hilo ({miles(d['conos'].sum(), 1)} conos)")
with c5:
    kpi(f"S/ {miles(d['costo'].sum(), 2)}", "costo de hilo")

st.divider()
st.subheader("¿Quiénes fueron los mejores clientes?")
cli = (d[d["cliente"] != "Sin registro"].groupby("cliente")
       .agg(Órdenes=("cliente", "size"), Prendas=("cantidad_prendas", "sum"), Puntadas=("puntadas_totales", "sum"),
            Costo_hilo=("costo", "sum")).sort_values("Prendas", ascending=False))
c1, c2 = st.columns(2)
with c1:
    top = cli.head(10).reset_index()
    fig = px.bar(top, x="Prendas", y="cliente", orientation="h", title="Top 10 por prendas", text_auto=True,
                 color_discrete_sequence=[AZUL])
    fig.update_layout(yaxis=dict(autorange="reversed", title=""), height=400)
    st.plotly_chart(fig, width="stretch")
with c2:
    topp = cli.sort_values("Puntadas", ascending=False).head(10).reset_index()
    topp["Millones de puntadas"] = (topp["Puntadas"] / 1e6).round(2)
    fig = px.bar(topp, x="Millones de puntadas", y="cliente", orientation="h", title="Top 10 por puntadas",
                 text_auto=True, color_discrete_sequence=[NARANJA])
    fig.update_layout(yaxis=dict(autorange="reversed", title=""), height=400)
    st.plotly_chart(fig, width="stretch")
sin = d.loc[d["cliente"] == "Sin registro", "cantidad_prendas"].sum()
if sin:
    st.caption(f"{miles(sin)} prendas no tienen cliente anotado en el Excel: no entran al ranking, sí a los totales.")
with st.expander("Ver tabla completa de clientes"):
    t = cli.copy()
    t["% prendas"] = (t["Prendas"] / t["Prendas"].sum() * 100).round(1)
    st.dataframe(t.style.format({"Prendas": "{:,.0f}", "Puntadas": "{:,.0f}", "Costo_hilo": "S/ {:.2f}"}),
                 width="stretch")

st.subheader("Producción por mes")
mes = d.groupby("mes").agg(Prendas=("cantidad_prendas", "sum"), Puntadas=("puntadas_totales", "sum")).reset_index()
mes["Mes"] = mes["mes"].map(lambda m: MESES[m - 1])
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(px.bar(mes, x="Mes", y="Prendas", title="Prendas por mes", text_auto=True,
                           color_discrete_sequence=[AZUL]), width="stretch")
with c2:
    mes["Millones de puntadas"] = (mes["Puntadas"] / 1e6).round(2)
    st.plotly_chart(px.line(mes, x="Mes", y="Millones de puntadas", markers=True, title="Puntadas por mes",
                            color_discrete_sequence=[NARANJA]), width="stretch")

st.subheader("Por tipo de prenda y por bordador")
c1, c2 = st.columns(2)
with c1:
    tp = d.groupby("tipo_prenda")["cantidad_prendas"].sum().sort_values().reset_index()
    st.plotly_chart(px.bar(tp, x="cantidad_prendas", y="tipo_prenda", orientation="h", title="Prendas por tipo",
                           labels={"cantidad_prendas": "Prendas", "tipo_prenda": ""},
                           color_discrete_sequence=[AZUL]), width="stretch")
with c2:
    bo = d.groupby("bordador").agg(Prendas=("cantidad_prendas", "sum"), Órdenes=("bordador", "size")).reset_index()
    st.plotly_chart(px.pie(bo, names="bordador", values="Prendas", title="Prendas por bordador", hole=0.45),
                    width="stretch")

st.subheader("Eficiencia (septiembre a noviembre)")
ef = d.dropna(subset=["velocidad_ptdas_min", "tiempo_maquina_min"])
ef = ef[ef["tiempo_maquina_min"] > 0]
if len(ef):
    horas = ef["tiempo_maquina_min"].sum() / 60
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi(f"{miles(ef['velocidad_ptdas_min'].mean())}", "puntadas por minuto (promedio)")
    with c2:
        kpi(f"{miles(horas, 1)} h", "de máquina")
    with c3:
        kpi(f"{miles(ef['tiempo_manual_min'].sum() / 60, 1)} h", "de trabajo manual")
    with c4:
        kpi(miles(ef["cantidad_prendas"].sum() / horas, 1), "prendas por hora de máquina")
    ef = ef.assign(prendas_hora=ef["cantidad_prendas"] / (ef["tiempo_maquina_min"] / 60))
    fig = px.scatter(ef, x="puntadas_por_prenda", y="prendas_hora", color="tipo_prenda",
                     title="Más puntadas por prenda = menos prendas por hora",
                     labels={"puntadas_por_prenda": "Puntadas por prenda", "prendas_hora": "Prendas por hora"})
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Basado en {len(ef)} órdenes con tiempos registrados (desde septiembre).")
else:
    st.info("En los meses elegidos no hay órdenes con tiempos registrados (se registran desde septiembre).")
