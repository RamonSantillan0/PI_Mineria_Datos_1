import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

st.set_page_config(page_title="PCA", page_icon="🔬", layout="wide")
st.title("🔬 Escalamiento y PCA")
st.markdown("---")

@st.cache_data
def cargar_y_procesar():
    df = pd.read_csv("data/processed/dataset_clean.csv")
    df["plan_ord"] = df["subscription_plan"].map({"Básico": 1, "Estándar": 2, "Premium": 3})
    vars_pca = ["age", "monthly_watch_time_mins", "customer_support_tickets", "plan_ord"]
    df_pca = df[vars_pca + ["subscription_plan"]].dropna().reset_index(drop=True)
    scaler = StandardScaler()
    X = scaler.fit_transform(df_pca[vars_pca])
    pca_full = PCA()
    pca_full.fit(X)
    pca2 = PCA(n_components=2)
    X_2d = pca2.fit_transform(X)
    return df_pca, vars_pca, X, X_2d, pca_full, pca2

df_pca, vars_pca, X, X_2d, pca_full, pca2 = cargar_y_procesar()

# --- Variables y escalamiento ---
st.subheader("Variables utilizadas y escalamiento")
col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    **Variables incluidas en PCA:**
    - `age` — edad del usuario
    - `monthly_watch_time_mins` — tiempo de visualización mensual
    - `customer_support_tickets` — tickets de soporte
    - `plan_ord` — plan codificado como ordinal (Básico=1, Estándar=2, Premium=3)

    **Variables excluidas:** `user_id` (identificador), `country` y `favorite_genre`
    (categóricas nominales sin orden), `last_login_date` (requiere transformación específica).
    """)
with col2:
    st.markdown("""
    **Escalamiento aplicado: StandardScaler**

    Se estandarizó cada variable a media=0 y desviación estándar=1.
    Esto es necesario porque las variables tienen escalas muy distintas
    (`monthly_watch_time_mins` puede superar 1000 mientras `plan_ord` va de 1 a 3).
    Sin escalar, las variables de mayor magnitud dominarían el PCA.

    MinMaxScaler fue descartado por su sensibilidad a los outliers extremos
    presentes en `monthly_watch_time_mins`.
    """)

st.markdown("---")

# --- Varianza explicada ---
st.subheader("Varianza explicada por componente")

varianza = pca_full.explained_variance_ratio_
varianza_acum = varianza.cumsum()
labels = [f"PC{i+1}" for i in range(len(vars_pca))]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
ax1.bar(labels, varianza*100, color="steelblue", alpha=0.8, edgecolor="white")
ax1.plot(labels, varianza*100, "o--", color="navy", markersize=7)
for i, v in enumerate(varianza):
    ax1.text(i, v*100+0.4, f"{v*100:.1f}%", ha="center", fontweight="bold")
ax1.set_title("Scree Plot — varianza por componente"); ax1.set_ylabel("Varianza (%)"); ax1.set_ylim(0, 35)

ax2.plot(labels, varianza_acum*100, "o-", color="steelblue", markersize=8, linewidth=2)
ax2.fill_between(range(len(labels)), varianza_acum*100, alpha=0.15, color="steelblue")
ax2.axhline(80, color="red", linestyle="--", linewidth=1.2, label="Umbral 80%")
for i, v in enumerate(varianza_acum):
    ax2.text(i, v*100+1.5, f"{v*100:.1f}%", ha="center")
ax2.set_title("Varianza acumulada"); ax2.set_ylabel("Varianza acumulada (%)")
ax2.set_xticks(range(len(labels))); ax2.set_xticklabels(labels)
ax2.set_ylim(0, 110); ax2.legend()
plt.tight_layout()
st.pyplot(fig)
plt.close()

st.info("""
**Interpretación:** La varianza se distribuye casi uniformemente entre los 4 componentes (~25% cada uno).
Esto refleja que las variables son prácticamente independientes entre sí.
Para superar el 80% de varianza acumulada se necesitan 3 componentes (77.8%).
Este resultado no es un error: indica que cada variable aporta información única al análisis.
""")

st.markdown("---")

# --- Loadings + Scatter ---
st.subheader("Visualización de componentes principales")

loadings = pd.DataFrame(pca_full.components_.T, index=vars_pca,
                        columns=[f"PC{i+1}" for i in range(len(vars_pca))])

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Scatter PC1 vs PC2 por plan de suscripción**")
    colores_plan = {"Básico": "#5B9BD5", "Estándar": "#70AD47", "Premium": "#ED7D31"}
    fig, ax = plt.subplots(figsize=(6, 5))
    np.random.seed(42)
    muestra = np.random.choice(len(X_2d), size=min(1200, len(X_2d)), replace=False)
    planes = df_pca["subscription_plan"].values
    for plan, color in colores_plan.items():
        mask = planes[muestra] == plan
        ax.scatter(X_2d[muestra][mask, 0], X_2d[muestra][mask, 1],
                   c=color, alpha=0.35, s=12, label=plan)
    ax.set_xlabel(f"PC1 ({pca2.explained_variance_ratio_[0]*100:.1f}%)")
    ax.set_ylabel(f"PC2 ({pca2.explained_variance_ratio_[1]*100:.1f}%)")
    ax.axhline(0, color="grey", linewidth=0.5, linestyle="--")
    ax.axvline(0, color="grey", linewidth=0.5, linestyle="--")
    ax.legend(title="Plan", markerscale=2)
    ax.set_title("Usuarios en espacio PC1-PC2\n(muestra de 1200)")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col2:
    st.markdown("**Loadings — contribución de variables a PC1 y PC2**")
    fig, ax = plt.subplots(figsize=(6, 5))
    scale = 3
    colores_var = ["#C00000", "#C00000", "#C00000", "#C00000"]
    for i, var in enumerate(vars_pca):
        ax.annotate("", xy=(pca2.components_[0,i]*scale, pca2.components_[1,i]*scale),
                    xytext=(0,0), arrowprops=dict(arrowstyle="->", color="darkred", lw=2))
        ax.text(pca2.components_[0,i]*scale + 0.1, pca2.components_[1,i]*scale + 0.1,
                var, fontsize=10, fontweight="bold", color="darkred")
    circle = plt.Circle((0,0), scale, fill=False, color="gray", linestyle="--", alpha=0.4)
    ax.add_patch(circle)
    ax.set_xlim(-scale*1.4, scale*1.4); ax.set_ylim(-scale*1.4, scale*1.4)
    ax.set_xlabel(f"PC1 ({pca2.explained_variance_ratio_[0]*100:.1f}%)")
    ax.set_ylabel(f"PC2 ({pca2.explained_variance_ratio_[1]*100:.1f}%)")
    ax.axhline(0, color="grey", linewidth=0.5); ax.axvline(0, color="grey", linewidth=0.5)
    ax.set_aspect("equal"); ax.set_title("Biplot — dirección de variables")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

st.info("""
**Interpretación:**
- **PC1** captura la dimensión de consumo y plan: `monthly_watch_time_mins` y `plan_ord` apuntan en la misma dirección.
  Los usuarios Premium se ubican hacia valores más altos de PC1.
- **PC2** captura el perfil demográfico: `age` y `customer_support_tickets` dominan este eje,
  perpendicular al anterior, confirmando su independencia de las variables de consumo.
""")

st.markdown("---")
st.subheader("Tabla de loadings completa")
st.dataframe(loadings.style.background_gradient(cmap="RdBu_r", vmin=-1, vmax=1).format("{:.3f}"),
             use_container_width=True)
