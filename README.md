# 🧵 Producción de Bordado 2026: Indicadores y Machine Learning

Proyecto final de Machine Learning con los datos reales de un taller de bordado industrial (enero a noviembre de 2026).
Responde qué clientes compraron más, cuánto se produjo, cuánto costó el hilo y qué tan eficiente fue el trabajo, y
usa Machine Learning para anticipar pedidos pequeños y estimar las puntadas de un logo.

| Tipo | Pregunta | Modelos comparados | Modelo elegido |
|---|---|---|---|
| Clasificación | ¿El pedido será pequeño (24 prendas o menos)? | Regresión Logística, Árbol de Decisión, Random Forest | **Random Forest** (F1 CV 0.747, ROC-AUC 0.791) |
| Regresión | ¿Cuántas puntadas por prenda tendrá el logo? | Regresión Lineal, Árbol de Decisión, Random Forest | **Random Forest** (MAE 919 puntadas, R² 0.769) |

🌐 **App publicada:** `https://TU-APP.streamlit.app` *(reemplazar con tu enlace)*

## 📁 Estructura

```
bordados-ml/
├── .streamlit/config.toml       # Tema visual
├── Data/
│   ├── bordados_2026.csv        # Dataset limpio y anonimizado (554 órdenes)
│   └── limpiar_excel.py         # Limpieza del Excel original (no incluido)
├── Imagenes/                    # Gráficos de los notebooks
├── Modelos/                     # 6 modelos .joblib + métricas
├── 00_Indicadores.ipynb         # Clientes, producción, costo de hilo y eficiencia
├── 01_Clasificacion.ipynb       # ¿Pedido pequeño?
├── 02_Regresion.ipynb           # Puntadas por prenda
├── main.py                      # App: menú lateral
├── inicio.py · indicadores.py · formClasificacion.py · formRegresion.py · metricas.py · utils.py
└── requirements.txt
```

## 💻 1. Ejecutar en tu computadora (VS Code, Windows)

> Se necesita **Python 3.12 o 3.13**. Para ver tu versión: `python --version`

Abre la carpeta en VS Code y en la terminal (**Terminal → Nueva terminal**):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run main.py
```

Se abrirá la app en `http://localhost:8501`.

- Para **abrir los notebooks** en VS Code, selecciona el kernel `.venv` (arriba a la derecha). Si te pide instalar
  `ipykernel`, acepta.
- Si ejecutas los notebooks de nuevo, se vuelven a generar los modelos, las métricas y las imágenes (los resultados
  salen iguales porque se usa una semilla fija).
- Si `activate` da error de permisos en PowerShell, ejecuta una vez:
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

---

## 🐙 2. Subir el proyecto a GitHub

1. Entra a <https://github.com>, inicia sesión y haz clic en **New repository**.
2. Nombre: `bordados-ml` → **Public** → **no** marques "Add a README" → **Create repository**.
3. En la terminal de VS Code, dentro de la carpeta del proyecto (cambia `TU-USUARIO` por tu usuario):

```bash
git init
git add .
git commit -m "Proyecto final: anemia infantil con Machine Learning"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/bordados-ml.git
git push -u origin main
```

> Si es la primera vez que usas git en tu PC, antes configura tu nombre y correo:
> `git config --global user.name "Tu Nombre"` y `git config --global user.email "tu@correo.com"`.
> Al hacer `push` se abrirá una ventana para iniciar sesión en GitHub.

La carpeta `.venv` **no se sube** (está en `.gitignore`).

---

## 🚀 3. Publicar en la web (Streamlit Community Cloud, gratis)

1. Entra a <https://share.streamlit.io> e inicia sesión **con tu cuenta de GitHub**.
2. Clic en **Create app** → **Deploy a public app from GitHub**.
3. Completa:
   - **Repository:** `TU-USUARIO/bordados-ml`
   - **Branch:** `main`
   - **Main file path:** `main.py`
   - **App URL:** por ejemplo `bordados-2026`
4. Abre **Advanced settings** y elige **Python 3.13** (o 3.12).
5. Clic en **Deploy** y espera unos minutos. Copia el enlace y pégalo arriba en este README.

Cada vez que hagas `git push`, la app se actualiza sola.

---

## 📊 Sobre los datos y el costo

- Fuente: Excel *SEGUIMIENTO 2026* de la empresa (11 hojas mensuales). Se unieron, limpiaron y **anonimizaron**:
  Cliente A = el cliente que más prendas pidió; Bordador 1 = el que más órdenes hizo. El Excel original no se sube.
- Costo de hilo (datos de la empresa): **1 000 puntadas = 1 metro de hilo** y **un cono cuesta S/ 5**. Se asume un
  cono de **5 000 m**; en la app se puede cambiar.
- La velocidad y los tiempos de máquina solo se registran desde septiembre.
