import streamlit as st

st.set_page_config(page_title="Streaming Analytics", page_icon="🎬", layout="wide")

st.title("🎬 Análisis de Usuarios — Plataforma de Streaming")
st.markdown("---")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Contexto del proyecto")
    st.write("""
    Este proyecto analiza el comportamiento de usuarios de una plataforma de streaming
    en 7 países de América Latina. A partir de datos sobre edad, plan de suscripción,
    tiempo de visualización, género favorito y otros indicadores, se busca comprender
    qué factores caracterizan y diferencian a los distintos segmentos de usuarios.

    El análisis incluye inspección inicial, limpieza y preparación de datos,
    análisis exploratorio (univariado, bivariado y multivariado), y reducción de
    dimensionalidad mediante PCA.
    """)

    st.subheader("Preguntas que guían el análisis")
    preguntas = [
        "¿Cómo se distribuye la edad de los usuarios de la plataforma?",
        "¿Cuál es el comportamiento típico de tiempo de visualización mensual?",
        "¿Existe relación entre el plan de suscripción y el tiempo de visualización?",
        "¿La edad varía según el plan de suscripción elegido?",
        "¿Hay preferencias de género audiovisual que varíen según el país?",
    ]
    for i, p in enumerate(preguntas, 1):
        st.markdown(f"**{i}.** {p}")

with col2:
    st.subheader("Información del alumno")
    st.info("""
    **Alumno:** Ramon Santillan

    **Turno:** Tarde

    **Sede:** Nodo

    **Materia:** Minería de Datos I

    **Fecha:** Junio 2026
    """)

    st.subheader("Dataset")
    st.metric("Registros originales", "8.160")
    st.metric("Registros tras limpieza", "7.805")
    st.metric("Retención", "95.6%")
    st.metric("Países", "7")

st.markdown("---")
st.markdown(
    "📁 [Repositorio GitHub](https://github.com/RamonSantillan0/PI_Mineria_Datos_1) &nbsp;|&nbsp; "
    "📊 Navegá por las secciones usando el menú lateral",
    unsafe_allow_html=True
)
