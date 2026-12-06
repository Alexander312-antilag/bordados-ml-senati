"""Funciones compartidas por todas las páginas de la app."""

from pathlib import Path

import pandas as pd
import streamlit as st
from joblib import load

BASE = Path(__file__).parent
CARPETA_MODELOS = BASE / "Modelos"
CARPETA_IMAGENES = BASE / "Imagenes"

NARANJA = "#F28C28"
AZUL = "#4EA8DE"
VERDE = "#30A46C"
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


@st.cache_data
def cargar_datos():
    df = pd.read_csv(BASE / "Data" / "bordados_2026.csv", parse_dates=["Fecha"])
    return df

@st.cache_resource
def cargar_modelos(tipo: str):
    """Devuelve (modelos, tabla de métricas, nombre del modelo seleccionado)."""
    metricas = pd.read_csv(CARPETA_MODELOS / f"metricas_{tipo}.csv")
    modelos = {f.Modelo: load(CARPETA_MODELOS / f.Archivo) for f in metricas.itertuples()}
    mejor = metricas.loc[metricas["Seleccionado"], "Modelo"].iloc[0]
    return modelos, metricas, mejor


def opciones(columna: str):
    valores = cargar_datos()[columna].dropna().unique().tolist()
    return sorted(valores, key=lambda v: (len(str(v)), str(v)))


def moda(columna: str):
    """Posición del valor más frecuente dentro de opciones(columna), para usarlo como valor inicial."""
    v = cargar_datos()[columna].mode().iloc[0]
    return opciones(columna).index(v)


def parametros_costo(prefijo: str):
    """Campos para los supuestos de costo de hilo. Devuelve (puntadas por metro, metros por cono, precio cono)."""
    c1, c2, c3 = st.columns(3)
    ppm = c1.number_input("Puntadas por metro de hilo", 100, 10000, 1000, 100, key=f"{prefijo}_ppm")
    mpc = c2.number_input("Metros de hilo por cono", 100, 20000, 5000, 100, key=f"{prefijo}_mpc",
                          help="Supuesto: cono estándar de 5 000 m. Cámbialo si tus conos traen otra cantidad.")
    pc = c3.number_input("Precio del cono (S/)", 0.5, 100.0, 5.0, 0.5, key=f"{prefijo}_pc")
    return ppm, mpc, pc


def costo_hilo(puntadas, ppm, mpc, pc):
    metros = puntadas / ppm
    conos = metros / mpc
    return metros, conos, conos * pc


def estilos():
    st.markdown(
        """
        <style>
        .tarjeta {padding: 1.3rem 1.5rem; border-radius: 14px; margin: 0.4rem 0 1rem 0;
                  border: 1px solid rgba(255,255,255,0.08);}
        .tarjeta h2 {margin: 0 0 0.4rem 0; font-size: 1.7rem;}
        .tarjeta p {margin: 0; font-size: 1.02rem; line-height: 1.5;}
        .kpi {background: #1D2028; border-radius: 14px; padding: 1rem 1.2rem;
              border: 1px solid rgba(255,255,255,0.06); height: 100%;}
        .kpi .valor {font-size: 1.9rem; font-weight: 700; color: #F28C28; line-height: 1.1;}
        .kpi .texto {font-size: 0.92rem; opacity: 0.85;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def tarjeta(titulo, texto, color):
    st.markdown(f"""<div class="tarjeta" style="background:{color}22; border-left: 6px solid {color};">
                <h2 style="color:{color};">{titulo}</h2><p>{texto}</p></div>""", unsafe_allow_html=True)


def kpi(valor, texto):
    st.markdown(f'<div class="kpi"><div class="valor">{valor}</div><div class="texto">{texto}</div></div>',
                unsafe_allow_html=True)


def miles(x, dec=0):
    """Formato peruano: 48 156 / 154,4"""
    s = f"{x:,.{dec}f}"
    return s.replace(",", " ").replace(".", ",")
