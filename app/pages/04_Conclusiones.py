import streamlit as st
import pandas as pd

st.set_page_config(page_title="Conclusiones", page_icon="✅", layout="wide")
st.title("✅ Conclusiones")
st.markdown("---")

@st.cache_data
def cargar_datos():
    return pd.read_csv("data/processed/dataset_clean.csv")

df = cargar_datos()

# --- Hallazgos ---
st.subheader("Hallazgos principales")

hallazgos = [
    ("🧑 Perfil etario",
     "La base de usuarios se concentra entre 25 y 45 años (mediana 33 años). "
     "La distribución es simétrica, sin sesgo hacia usuarios jóvenes ni mayores."),
    ("⏱️ Consumo típico",
     f"El usuario típico consume {df['monthly_watch_time_mins'].median():.0f} minutos/mes (~13 horas). "
     "La distribución es asimétrica: una minoría de usuarios de alto consumo eleva el promedio."),
    ("📈 Plan y consumo",
     "El plan de suscripción es el principal diferenciador del comportamiento. "
     "Los usuarios Premium consumen aproximadamente el doble que los usuarios Básico "
     f"({df[df['subscription_plan']=='Premium']['monthly_watch_time_mins'].median():.0f} vs "
     f"{df[df['subscription_plan']=='Básico']['monthly_watch_time_mins'].median():.0f} min/mes)."),
    ("🎂 Edad y plan",
     "La edad no está asociada al plan elegido. "
     "Las distribuciones de edad son prácticamente idénticas para Básico, Estándar y Premium."),
    ("🎬 Género y país",
     "Las preferencias de género son homogéneas en todos los países. "
     "No se detectaron patrones regionales marcados (variación < 2 pp entre países)."),
    ("🔬 PCA",
     "Las variables numéricas son prácticamente independientes entre sí. "
     "PC1 captura consumo+plan; PC2 captura edad+soporte. "
     "Se necesitan 3 componentes para alcanzar el 78% de varianza acumulada."),
]

for titulo, texto in hallazgos:
    with st.expander(titulo, expanded=True):
        st.write(texto)

st.markdown("---")

# --- Respuesta a preguntas ---
st.subheader("Respuesta a las preguntas de análisis")

preguntas_respuestas = {
    "¿Cómo se distribuye la edad?": "Distribución simétrica, mediana 33 años, concentrada en 25-45 años.",
    "¿Cuál es el consumo típico?": "Mediana ~770 min/mes. Distribución asimétrica con minoría de alto consumo.",
    "¿Relación plan-consumo?": "Sí, clara y progresiva. Premium consume ~2x más que Básico.",
    "¿La edad varía por plan?": "No. Distribuciones de edad casi idénticas entre los tres planes.",
    "¿Preferencias de género por país?": "No. Las preferencias son homogéneas en toda la región.",
}

for pregunta, respuesta in preguntas_respuestas.items():
    col1, col2 = st.columns([1, 2])
    col1.markdown(f"**{pregunta}**")
    col2.markdown(f"✔ {respuesta}")
    st.divider()

# --- Limitaciones ---
st.subheader("Limitaciones")
st.warning("""
1. **Variables disponibles:** El dataset no incluye variables como ingresos, antigüedad o tipo de contenido consumido, que podrían ser más determinantes del comportamiento.
2. **Causalidad:** Las relaciones identificadas son observacionales. No es posible determinar si el plan impulsa el consumo o viceversa.
3. **Calidad inicial:** El 37% de los registros presentó algún problema, lo que sugiere oportunidades de mejora en el proceso de recolección.
4. **Alcance geográfico:** Los datos cubren solo 7 países latinoamericanos; las conclusiones no son generalizables a otras regiones.
5. **PCA con baja compresión:** La independencia entre variables limita la capacidad de reducción dimensional.
""")

# --- Mejoras futuras ---
st.subheader("Mejoras futuras")
st.success("""
1. **Enriquecer el dataset** con variables como antigüedad, dispositivo, tipo de contenido consumido o nivel socioeconómico.
2. **Análisis temporal:** Construir `dias_desde_ultimo_login` para detectar patrones de abandono (churn).
3. **Clustering:** Aplicar k-means o DBSCAN sobre el espacio PCA para identificar segmentos de usuarios con comportamiento similar.
4. **Mejorar la recolección de datos:** Estandarizar formatos y validaciones en origen para reducir el esfuerzo de limpieza.
""")

st.markdown("---")

col_l, col_r = st.columns(2)
with col_l:
    st.markdown("📁 [Repositorio GitHub](https://github.com/RamonSantillan0/PI_Mineria_Datos_1)")
with col_r:
    try:
        with open("reports/informe_final.pdf", "rb") as f:
            st.download_button(
                label="📄 Descargar informe final (PDF)",
                data=f.read(),
                file_name="informe_final.pdf",
                mime="application/pdf"
            )
    except FileNotFoundError:
        st.info("El informe PDF no está disponible en este entorno.")
