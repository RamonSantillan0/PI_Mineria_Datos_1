import streamlit as st
import pandas as pd

st.set_page_config(page_title="Dataset", page_icon="📂", layout="wide")
st.title("📂 Dataset")
st.markdown("---")

@st.cache_data
def cargar_datos():
    return pd.read_csv("data/processed/dataset_clean.csv", parse_dates=["last_login_date"])

df = cargar_datos()

# --- Descripción general ---
st.subheader("Descripción general")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros", f"{len(df):,}")
col2.metric("Variables", df.shape[1])
col3.metric("Países", df["country"].nunique())
col4.metric("Planes", df["subscription_plan"].nunique())

st.markdown("""
El dataset contiene información de usuarios de una plataforma de streaming en 7 países de América Latina.
Cada fila representa un usuario con sus características demográficas y de comportamiento en la plataforma.
""")

# --- Variables ---
st.subheader("Variables del dataset")
info = pd.DataFrame({
    "Variable": ["user_id", "age", "subscription_plan", "monthly_watch_time_mins",
                 "country", "favorite_genre", "last_login_date", "customer_support_tickets"],
    "Tipo": ["Identificador", "Numérica", "Categórica ordinal", "Numérica continua",
             "Categórica nominal", "Categórica nominal", "Fecha", "Numérica discreta"],
    "Descripción": [
        "Identificador único del usuario",
        "Edad del usuario en años",
        "Plan contratado (Básico, Estándar, Premium)",
        "Minutos de contenido vistos en el último mes",
        "País de residencia del usuario",
        "Género audiovisual favorito del usuario",
        "Fecha del último inicio de sesión",
        "Tickets de soporte abiertos en el último mes"
    ]
})
st.dataframe(info, use_container_width=True, hide_index=True)

# --- Calidad de datos ---
st.subheader("Resumen de calidad y transformaciones")
st.markdown("""
El dataset original (8.160 registros) presentó los siguientes problemas, tratados con evidencia en el notebook `02_calidad_y_limpieza.ipynb`:

- **Duplicados:** 126 filas exactas eliminadas · 34 user_id duplicados resueltos conservando la fila más completa
- **Normalización:** 15 variantes de `subscription_plan` → 3 · 26 de `country` → 7 · 28 de `favorite_genre` → 7
- **Valores imposibles:** edades negativas/> 100 eliminadas · tiempos negativos y valor centinela 99999 tratados · tickets -1, 99, 150 corregidos
- **Fechas:** `last_login_date` parseada desde 3 formatos distintos; fechas imposibles y futuras → nulos
- **Nulos:** imputados con mediana por grupo (numéricos) y moda por país (género)

**Retención final:** 7.805 registros (95.6% del total original)
""")

# --- Vista previa ---
st.subheader("Vista previa del dataset procesado")
n = st.slider("Cantidad de filas a mostrar", 5, 50, 10)
st.dataframe(df.head(n), use_container_width=True)

# --- Estadísticas ---
with st.expander("Estadísticas descriptivas"):
    st.dataframe(df.describe().round(2), use_container_width=True)
