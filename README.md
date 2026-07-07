# PI_Mineria_Datos_1 — Proyecto Integrador: Minería de Datos I

## Información general

Proyecto integrador de la materia Minería de Datos I. Análisis exploratorio completo sobre un dataset de usuarios de una plataforma de streaming latinoamericana.

**Alumno:** Ramon Santillan
**Turno:** Tarde
**Sede:** Nodo
**Fecha:** Junio 2026

---

## Objetivo del proyecto

Aplicar los contenidos de Minería de Datos I para construir un análisis de datos reproducible y comunicable a partir de un dataset de usuarios de una plataforma de streaming. El proyecto incluye inspección inicial, calidad de datos, preparación, análisis exploratorio univariado, bivariado y multivariado, escalamiento y reducción de dimensionalidad mediante PCA. Las decisiones de cada etapa se justifican con evidencia observada en los datos y se documentan con trazabilidad completa del proceso.

---

## Dataset

El dataset contiene registros de usuarios de una plataforma de streaming de 7 países de América Latina (Argentina, Brasil, Chile, Colombia, México, Perú, Uruguay). Cada registro representa un usuario con las siguientes variables: identificador único, edad, plan de suscripción (Básico, Estándar, Premium), tiempo de visualización mensual en minutos, país, género favorito, fecha de último inicio de sesión y cantidad de tickets de soporte al cliente.

El dataset original contiene 8160 registros y 8 columnas. Tras el proceso de limpieza y preparación documentado en [02_calidad_y_limpieza.ipynb](notebooks/02_calidad_y_limpieza.ipynb) se retuvieron 7805 registros (retención: 95.6%). El dataset original sin modificaciones se encuentra en [data/raw/dataset.json](data/raw/dataset.json) y el procesado en [data/processed/dataset_clean.csv](data/processed/dataset_clean.csv).

---

## Estructura del repositorio

```
PI_Mineria_Datos_1/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/          # Dataset original sin modificaciones
│   └── processed/    # Dataset limpio utilizado en el análisis
├── notebooks/
│   ├── 01_inspeccion_inicial.ipynb
│   ├── 02_calidad_y_limpieza.ipynb
│   ├── 03_eda.ipynb
│   ├── 04_pca.ipynb
│   └── 05_conclusiones.ipynb
├── app/
│   ├── Home.py
│   └── pages/
│       ├── 01_Dataset.py
│       ├── 02_EDA.py
│       ├── 03_PCA.py
│       └── 04_Conclusiones.py
├── reports/
│   └── informe_final.pdf
└── logs/
    └── pipeline_log.csv
```

---

## Preparación y calidad de datos

El proceso completo se documenta en [02_calidad_y_limpieza.ipynb](notebooks/02_calidad_y_limpieza.ipynb) y cada transformación queda registrada en [logs/pipeline_log.csv](logs/pipeline_log.csv).

Los principales problemas detectados y las decisiones aplicadas fueron: eliminación de 126 filas completamente duplicadas; resolución de 34 user_id duplicados con filas distintas conservando la fila con menos nulos; normalización de `subscription_plan` (15 variantes → 3 valores canónicos), `country` (26 variantes → 7 países) y `favorite_genre` (28 variantes → 7 géneros) mediante mapeo explícito; eliminación de registros con edades fuera del rango [5, 100]; tratamiento de valores imposibles y centinela en `monthly_watch_time_mins` (-120 y 99999) y `customer_support_tickets` (-1, 99, 150); parseo de `last_login_date` desde tres formatos distintos con invalidación de fechas imposibles y futuras; e imputación de nulos residuales con mediana por grupo (variables numéricas) y moda por país (género favorito).

---

## Resumen del análisis exploratorio

El análisis completo se encuentra en [03_eda.ipynb](notebooks/03_eda.ipynb) y en la aplicación Streamlit.

La base de usuarios tiene un perfil etario joven-adulto concentrado entre 25 y 45 años (mediana 33 años), con una distribución simétrica que no presenta sesgo hacia ningún extremo. El tiempo de visualización mensual tiene una mediana de aproximadamente 770 minutos y una distribución asimétrica con una minoría de usuarios de consumo muy alto. El plan de suscripción es la variable con mayor poder diferenciador: los usuarios Premium consumen aproximadamente el doble que los usuarios Básico (1128 vs 554 min/mes de mediana). La edad no varía según el plan elegido; las distribuciones son prácticamente idénticas entre Básico, Estándar y Premium. Las preferencias de género audiovisual son homogéneas en todos los países analizados sin patrones regionales marcados, con variaciones inferiores a 2 puntos porcentuales entre países para cualquier género.

---

## Reducción de dimensionalidad

El análisis PCA se documenta en [04_pca.ipynb](notebooks/04_pca.ipynb).

Se incluyeron 4 variables: `age`, `monthly_watch_time_mins`, `customer_support_tickets` y `subscription_plan` codificada como ordinal (Básico=1, Estándar=2, Premium=3). Se aplicó StandardScaler previo al PCA para eliminar el efecto de las distintas escalas. La varianza se distribuye casi uniformemente entre los 4 componentes (~25% cada uno), consecuencia directa de las bajas correlaciones entre variables. PC1 captura la dimensión de consumo y plan (tiempo de visualización + nivel de plan), PC2 captura el perfil demográfico (edad + tickets de soporte). Para superar el 80% de varianza acumulada se necesitan 3 componentes (77.8%). La baja compresión obtenida es un resultado informativo: cada variable aporta información sustancialmente independiente de las demás.

---

## Visualización interactiva

La aplicación pública está disponible en: **[pimineriadatos1-ekz9gvfidqzjjhmxt8phr5.streamlit.app](https://pimineriadatos1-ekz9gvfidqzjjhmxt8phr5.streamlit.app)**

Incluye páginas de descripción del dataset, análisis exploratorio con las 5 visualizaciones del EDA, análisis PCA y conclusiones del proyecto.

---

## Cómo ejecutar localmente

```bash
# Clonar el repositorio
git clone https://github.com/RamonSantillan0/PI_Mineria_Datos_1.git
cd PI_Mineria_Datos_1

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar la aplicación Streamlit
streamlit run app/Home.py
```

Para reproducir el análisis completo, ejecutar los notebooks en orden (01 → 05) desde la carpeta `notebooks/`.

---

## Conclusiones

El plan de suscripción es el principal diferenciador del comportamiento de los usuarios en esta plataforma: los usuarios Premium consumen el doble de contenido que los usuarios Básico. La edad no predice el plan elegido ni varía significativamente entre segmentos. Las preferencias de género son homogéneas en toda la región latinoamericana analizada, lo que sugiere que la segmentación de contenido por país no aportaría ventajas sobre una estrategia regional uniforme. El análisis PCA revela que las variables numéricas disponibles son prácticamente independientes entre sí, lo que limita la reducción de dimensionalidad pero confirma que cada variable aporta información única al perfil del usuario. El alcance de las conclusiones está condicionado por las variables disponibles y por las decisiones documentadas durante el proceso de preparación.
