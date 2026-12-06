"""
Limpieza del Excel "SEGUIMIENTO 2026.xlsx" -> Data/bordados_2026.csv

- Une las 11 hojas mensuales (enero a noviembre de 2026).
- Normaliza textos (mayúsculas, saltos de línea, espacios) y agrupa nombres repetidos.
- Agrupa el tipo de prenda y la ubicación del bordado en categorías.
- Separa la dimensión del logo ("201 X 69") en ancho y alto (mm).
- ANONIMIZA clientes (Cliente A, B, ...) y bordadores (Bordador 1, 2, ...).

El Excel original NO se incluye en el proyecto porque contiene nombres reales.
Uso:  python Data/limpiar_excel.py "ruta/SEGUIMIENTO 2026.xlsx"
"""

import re
import string
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

MESES = ["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO",
         "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"]


def texto(v):
    if pd.isna(v):
        return np.nan
    s = unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode()
    s = re.sub(r"\s+", " ", s.upper()).strip()
    return s or np.nan


def numero(v):
    if pd.isna(v):
        return np.nan
    if isinstance(v, (int, float)):
        return float(v)
    m = re.search(r"\d+(?:[.,]\d+)?", str(v))
    return float(m.group().replace(",", ".")) if m else np.nan


def dimension(v):
    nums = re.findall(r"\d+(?:[.,]\d+)?", str(v)) if not pd.isna(v) else []
    if len(nums) < 2:
        return np.nan, np.nan
    return float(nums[0].replace(",", ".")), float(nums[1].replace(",", "."))


def tipo_prenda(s):
    if pd.isna(s):
        return "OTRO"
    reglas = [("SOMBRERO", "SOMBRERO"), ("GORR", "GORRO"), ("POLERA", "POLERA"), ("POLO", "POLO"),
              ("CAMISA", "CAMISA"), ("BLUSA", "BLUSA"), ("CASACA", "CASACA"), ("CHALECO", "CHALECO"),
              ("FORTEQUIN", "FORTEQUIN"), ("CHOMPA", "CHOMPA"), ("PANTALON", "PANTALON"),
              ("MANDIL", "MANDIL"), ("BUZO", "BUZO"), ("CORTAVIENTO", "CASACA")]
    for clave, cat in reglas:
        if clave in s:
            return cat
    return "OTRO"


def ubicacion(s):
    if pd.isna(s):
        return "OTRO"
    if "BOLSILLO" in s or "BOLS" in s:
        return "BOLSILLO"
    if "DELANTERO" in s or "PECHO" in s:
        return "DELANTERO DERECHO" if "DER" in s else "DELANTERO IZQUIERDO"
    if "ESPALDA" in s:
        return "ESPALDA"
    if "MANGA" in s:
        return "MANGA"
    if "CUELLO" in s:
        return "CUELLO"
    if "CENTR" in s or "FRONT" in s or "FRENTE" in s:
        return "CENTRADO / FRONTAL"
    if "LATERAL" in s or "LADO" in s:
        return "LATERAL"
    return "OTRO"


def letras(n):
    """0 -> A, 25 -> Z, 26 -> AA ..."""
    s = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = string.ascii_uppercase[r] + s
    return s


def main(ruta_excel):
    x = pd.ExcelFile(ruta_excel)
    partes = []
    for hoja in x.sheet_names:
        if not any(m in hoja.upper() for m in MESES):
            continue
        d = pd.read_excel(x, hoja, header=0)
        if "FECHA INGRESO DE CORTE" not in d.columns:  # enero-agosto tienen 4 filas de título
            d = pd.read_excel(x, hoja, header=4)
        d.columns = [str(c).strip() for c in d.columns]
        d = d.rename(columns={"N° SEMANA": "SEM", "CANT. PRENDAS": "TOT PDAS"})
        d["FECHA"] = pd.to_datetime(d["FECHA INGRESO DE CORTE"], errors="coerce")
        d = d[d["FECHA"].notna()]
        partes.append(d)
    raw = pd.concat(partes, ignore_index=True)

    df = pd.DataFrame({
        "fecha": raw["FECHA"].dt.date,
        "semana": raw["FECHA"].dt.isocalendar().week.astype(int),
        "mes": raw["FECHA"].dt.month,
        "bordador_real": raw["BORDADOR"].map(texto),
        "cliente_real": raw["CLIENTE"].map(texto),
        "tipo_prenda": raw["TIPO PRENDA"].map(texto).map(tipo_prenda),
        "tipo_alt": raw.get("CODIGO DISEÑO", pd.Series(np.nan, index=raw.index)).map(texto).map(tipo_prenda),
        "ubicacion": raw["UBICACIÓN"].map(texto).map(ubicacion),
        "cantidad_prendas": raw["TOT PDAS"].map(numero),
        "puntadas_por_prenda": raw["NUM PUNTADAS"].map(numero),
        "puntadas_totales": raw["N° TOTAL DE PUNTADAS"].map(numero),
        "velocidad_ptdas_min": raw.get("PTDAS/MIN", pd.Series(np.nan, index=raw.index)).map(numero),
        "tiempo_maquina_min": raw.get("T. TOT. MAQ", pd.Series(np.nan, index=raw.index)).map(numero),
        "tiempo_manual_min": raw.get("T. TOT. MAN.", pd.Series(np.nan, index=raw.index)).map(numero),
    })
    dims = raw["DIMENSION"].map(dimension)
    df["ancho_mm"] = [a for a, _ in dims]
    df["alto_mm"] = [b for _, b in dims]

    # Nombres de clientes escritos de varias formas
    df["cliente_real"] = df["cliente_real"].replace({
        "INKASBERRIES": "INKABERRIES", "INTERNANDINA": "INTERANDINA", "AGROMIGIVA": "AGROMIVA",
        "ATLAS": "ATLAS COPCO", "EMERGENT COLD": "EMERGENT", "EMERGENTCOLD": "EMERGENT",
        "FRUNCHICHA": "FRUCHINCHA", "FRUITS": "GREEN FRUITS", "GREEN": "GREEN FRUITS",
        "MOLINO TRUJILLO": "MOLINO", "PARQUE ALAYA": "EL PARQUE ALAYA", "PERUFRESH": "PERU FRESH",
        "T&T": "TYT", "CHALECO BICOLOR CON BOLSILLOS C/CINTA": np.nan})
    df["cliente_real"] = df["cliente_real"].fillna("SIN REGISTRO")
    df["bordador_real"] = df["bordador_real"].fillna("SIN REGISTRO")

    # En algunas hojas (enero) las columnas están corridas: la prenda quedó en "CODIGO DISEÑO"
    # y la cantidad en "TELA / COLOR". La cantidad real = puntadas totales / puntadas por prenda.
    df["tipo_prenda"] = np.where((df["tipo_prenda"] == "OTRO") & (df["tipo_alt"] != "OTRO"), df["tipo_alt"], df["tipo_prenda"])
    df = df.drop(columns=["tipo_alt"])
    calc = df["puntadas_totales"] / df["puntadas_por_prenda"]
    exacta = (calc.round() - calc).abs() < 0.02
    df.loc[exacta, "cantidad_prendas"] = calc[exacta].round()

    # Puntadas totales faltantes = cantidad x puntadas por prenda
    falta = df["puntadas_totales"].isna()
    df.loc[falta, "puntadas_totales"] = df.loc[falta, "cantidad_prendas"] * df.loc[falta, "puntadas_por_prenda"]

    # Anonimización, ordenada por volumen (Cliente A = el que más prendas pidió)
    orden_cli = (df[df["cliente_real"] != "SIN REGISTRO"].groupby("cliente_real")["cantidad_prendas"]
                 .sum().sort_values(ascending=False).index)
    mapa_cli = {c: f"Cliente {letras(i)}" for i, c in enumerate(orden_cli)}
    mapa_cli["SIN REGISTRO"] = "Sin registro"
    orden_bor = df[df["bordador_real"] != "SIN REGISTRO"]["bordador_real"].value_counts().index
    mapa_bor = {b: f"Bordador {i + 1}" for i, b in enumerate(orden_bor)}
    mapa_bor["SIN REGISTRO"] = "Sin registro"
    df.insert(3, "bordador", df["bordador_real"].map(mapa_bor))
    df.insert(4, "cliente", df["cliente_real"].map(mapa_cli))
    df = df.drop(columns=["bordador_real", "cliente_real"])

    salida = Path(__file__).parent / "bordados_2026.csv"
    df.to_csv(salida, index=False, encoding="utf-8")
    print(f"Guardado {salida} con {len(df)} órdenes")
    return df


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "SEGUIMIENTO 2026.xlsx")
