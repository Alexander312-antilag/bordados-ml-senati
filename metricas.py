import plotly.express as px
import streamlit as st

from utils import CARPETA_IMAGENES, cargar_modelos

_, met_clf, mejor_clf = cargar_modelos("clasificacion")
_, met_reg, mejor_reg = cargar_modelos("regresion")


def tabla(df, cols, fmt):
    t = df[["Modelo", *cols]].copy()
    t["Modelo"] = t["Modelo"] + df["Seleccionado"].map({True: " ⭐", False: ""})
    st.dataframe(t.style.format({c: fmt for c in cols}), hide_index=True, width="stretch")


def barras(df, cols, titulo, rango=None):
    largo = df.melt(id_vars="Modelo", value_vars=cols, var_name="Métrica", value_name="Valor")
    fig = px.bar(largo, x="Métrica", y="Valor", color="Modelo", barmode="group", text_auto=".3f", title=titulo,
                 color_discrete_sequence=["#4EA8DE", "#F5A524", "#F28C28"])
    fig.update_layout(height=380, yaxis_range=rango, legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, width="stretch")


def imagen(archivo, titulo):
    ruta = CARPETA_IMAGENES / archivo
    if ruta.exists():
        st.image(str(ruta), caption=titulo, width="stretch")


st.title("📈 Métricas y justificación")
st.write("Cada modelo se entrenó con el 80 % de los datos y se evaluó con el 20 % restante. Además se usó "
         "validación cruzada de 5 particiones, más confiable con pocos datos.")
tab1, tab2 = st.tabs(["📦 Clasificación (¿pedido pequeño?)", "🧵 Regresión (puntadas por prenda)"])

with tab1:
    tabla(met_clf, ["Accuracy", "Precision", "Recall", "F1", "ROC_AUC", "F1_CV_media"], "{:.3f}")
    barras(met_clf, ["Accuracy", "Precision", "Recall", "F1", "ROC_AUC", "F1_CV_media"], "Comparación de métricas", [0, 1])
    st.success(f"**Modelo seleccionado: {mejor_clf}**")
    st.markdown("""
- La prueba tiene solo **111 pedidos**. La **validación cruzada** es más confiable, y ahí el Random Forest tiene el **mejor F1 (0.747)** con la **menor variación (±0.034)**.
- Tiene el **mejor ROC-AUC (0.791)**, el mejor **Accuracy (0.703)** y la mejor **Precision (0.690)** en la prueba.
- El Árbol de Decisión gana en F1 de prueba por su Recall alto, pero varía más entre particiones y su AUC es el más bajo.
- La Regresión Logística queda por debajo: la relación con el tamaño del pedido **no es lineal**.
""")
    imagen("clf_05_matrices_confusion.png", "Matrices de confusión")
    c1, c2 = st.columns(2)
    with c1:
        imagen("clf_06_curvas_roc.png", "Curvas ROC")
    with c2:
        imagen("clf_07_importancia.png", "Variables más importantes")

with tab2:
    tabla(met_reg, ["MAE", "RMSE", "R2", "R2_CV_media"], "{:,.3f}")
    c1, c2 = st.columns(2)
    with c1:
        barras(met_reg, ["MAE", "RMSE"], "Error en puntadas (menor es mejor)")
    with c2:
        barras(met_reg, ["R2", "R2_CV_media"], "R² (mayor es mejor)", [0, 1])
    st.success(f"**Modelo seleccionado: {mejor_reg}**")
    st.markdown("""
- Tiene el **menor MAE (919 puntadas)** y **RMSE (1 839)**, y el **mayor R² (0.769)** en la prueba y en validación cruzada (0.738).
- La relación entre tamaño y puntadas **no es lineal** (logos de relleno o de contorno, tipo de prenda, cliente): la Regresión Lineal no la capta.
- Un solo Árbol de Decisión es **inestable** (R² 0.39 en prueba); el Random Forest promedia 300 árboles y es más estable.
- La variable más importante es el **área del logo**.
""")
    imagen("reg_04_real_vs_predicho.png", "Valores reales vs predichos")
    c1, c2 = st.columns(2)
    with c1:
        imagen("reg_05_residuos.png", "Residuos del modelo seleccionado")
    with c2:
        imagen("reg_06_importancia.png", "Variables más importantes")
