import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats

st.set_page_config(page_title="EDA", page_icon="📊", layout="wide")
st.title("📊 Análisis Exploratorio (EDA)")
st.markdown("---")

@st.cache_data
def cargar_datos():
    return pd.read_csv("data/processed/dataset_clean.csv", parse_dates=["last_login_date"])

df = cargar_datos()
orden_plan = ["Básico", "Estándar", "Premium"]
colores_plan = {"Básico": "#5B9BD5", "Estándar": "#70AD47", "Premium": "#ED7D31"}
sns.set_theme(style="whitegrid")

# VIZ 1: Distribución de edad
st.subheader("Visualización 1 — Distribución de edad (Univariado)")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
ax1.hist(df["age"], bins=30, color="#5B9BD5", edgecolor="white", alpha=0.85)
ax1.axvline(df["age"].median(), color="red", linestyle="--", linewidth=1.5,
            label="Mediana: %d años" % df["age"].median())
ax1.set_title("Histograma de edad"); ax1.set_xlabel("Edad"); ax1.legend()
ax2.boxplot(df["age"].dropna(), vert=False, patch_artist=True,
            boxprops=dict(facecolor="#5B9BD5", alpha=0.6))
ax2.set_title("Boxplot de edad"); ax2.set_xlabel("Edad"); ax2.set_yticks([])
plt.tight_layout()
st.pyplot(fig); plt.close()
st.info("**Interpretación:** La distribución de edad es simétrica y unimodal, concentrada entre 25 y 45 años (mediana 33 años). "
        "El perfil etario predominante es el adulto joven. La edad no presenta sesgo fuerte hacia ningún extremo, "
        "lo que indica una base de usuarios relativamente homogénea en términos etarios.")
st.markdown("---")

# VIZ 2: Tiempo de visualización mensual
st.subheader("Visualización 2 — Tiempo de visualización mensual (Univariado)")
col_data = df["monthly_watch_time_mins"].dropna()
p99 = col_data.quantile(0.99)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
ax1.hist(col_data[col_data <= p99], bins=40, color="teal", edgecolor="white", alpha=0.85)
ax1.axvline(col_data.median(), color="red", linestyle="--", linewidth=1.5,
            label="Mediana: %d min" % col_data.median())
ax1.set_title("Distribución del tiempo de visualización\n(sin top 1%)")
ax1.set_xlabel("Minutos/mes"); ax1.legend()
segmentos = ["< 400 min\n(bajo)", "400–1200 min\n(medio)", "> 1200 min\n(alto)"]
vals = [(col_data < 400).mean()*100,
        ((col_data >= 400) & (col_data <= 1200)).mean()*100,
        (col_data > 1200).mean()*100]
bars = ax2.bar(segmentos, vals, color=["#AED6F1","#2E86C1","#1A5276"], edgecolor="white")
for b, v in zip(bars, vals):
    ax2.text(b.get_x()+b.get_width()/2, v+0.5, "%.1f%%" % v, ha="center", fontweight="bold")
ax2.set_title("Segmentos de consumo"); ax2.set_ylabel("% usuarios"); ax2.set_ylim(0, 70)
plt.tight_layout()
st.pyplot(fig); plt.close()
st.info("**Interpretación:** La distribución es asimétrica hacia la derecha (media > mediana). "
        "La mediana es %d minutos/mes (~%d horas/mes). "
        "La mayoría de los usuarios tiene consumo moderado. Un grupo minoritario de alto consumo "
        "tracciona el promedio hacia arriba, lo que justificó usar la mediana para imputación." % (col_data.median(), col_data.median()/60))
st.markdown("---")

# VIZ 3: Tiempo x Plan
st.subheader("Visualización 3 — Tiempo de visualización por plan (Bivariado)")
medianas = df.groupby("subscription_plan")["monthly_watch_time_mins"].median().reindex(orden_plan)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
data_box = [df[df["subscription_plan"]==p]["monthly_watch_time_mins"].dropna() for p in orden_plan]
bp = ax1.boxplot(data_box, tick_labels=orden_plan, patch_artist=True, showfliers=False)
for patch, c in zip(bp["boxes"], colores_plan.values()):
    patch.set_facecolor(c); patch.set_alpha(0.7)
ax1.set_title("Distribución por plan (sin outliers)"); ax1.set_ylabel("Minutos/mes")
bars = ax2.bar(orden_plan, medianas, color=list(colores_plan.values()), alpha=0.85, edgecolor="white")
for b, v in zip(bars, medianas):
    ax2.text(b.get_x()+b.get_width()/2, v+15, "%.0f" % v, ha="center", fontweight="bold")
ax2.set_title("Mediana por plan"); ax2.set_ylabel("Minutos/mes")
plt.tight_layout()
st.pyplot(fig); plt.close()
ratio = medianas["Premium"] / medianas["Básico"]
st.info("**Interpretación:** Existe una relación progresiva y clara entre plan y tiempo de visualización. "
        "Los usuarios Premium consumen aproximadamente **%.1fx más** que los usuarios Básico "
        "(%.0f vs %.0f min/mes de mediana). "
        "Esta es la variable con mayor poder diferenciador del comportamiento de visualización." % (ratio, medianas["Premium"], medianas["Básico"]))
st.markdown("---")

# VIZ 4: Edad x Plan — MEJORADA
st.subheader("Visualización 4 — Edad por plan de suscripción (Bivariado)")
grupos_edad = [df[df["subscription_plan"]==p]["age"].dropna() for p in orden_plan]
h_stat, p_val = stats.kruskal(*grupos_edad)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

partes = ax1.violinplot(grupos_edad, positions=[1, 2, 3], showmedians=True, showextrema=True)
for pc, color in zip(partes["bodies"], colores_plan.values()):
    pc.set_facecolor(color); pc.set_alpha(0.6)
partes["cmedians"].set_color("black"); partes["cmedians"].set_linewidth(2)
ax1.set_xticks([1, 2, 3]); ax1.set_xticklabels(orden_plan)
ax1.set_title("Distribución de edad por plan\n(violin plot)"); ax1.set_ylabel("Edad")

for plan, color in colores_plan.items():
    data = df[df["subscription_plan"] == plan]["age"].dropna()
    ax2.hist(data, bins=25, alpha=0.45, color=color, edgecolor="none", label=plan, density=True)
    ax2.axvline(data.median(), color=color, linestyle="--", linewidth=1.5, alpha=0.9)
ax2.set_title("Histogramas superpuestos por plan\n(densidad, línea = mediana)")
ax2.set_xlabel("Edad"); ax2.set_ylabel("Densidad"); ax2.legend()

plt.tight_layout()
st.pyplot(fig); plt.close()

stats_edad = df.groupby("subscription_plan")["age"].agg(
    Media="mean", Mediana="median", Std="std", Min="min", Max="max"
).reindex(orden_plan).round(1)
st.dataframe(stats_edad, use_container_width=True)

resultado_kw = "No hay diferencia significativa" if p_val > 0.05 else "Diferencia significativa detectada"
st.info("**Interpretación:** Las distribuciones de edad son prácticamente idénticas en los tres planes. "
        "El violin plot y los histogramas superpuestos confirman la superposición total entre grupos. "
        "La tabla muestra medianas de 33-34 años sin variación relevante entre planes.\n\n"
        "**Test de Kruskal-Wallis:** %s (H=%.3f, p=%.4f). "
        "No existe evidencia estadística de que la edad difiera según el plan.\n\n"
        "**Conclusión:** La edad no es un predictor del plan elegido por el usuario." % (resultado_kw, h_stat, p_val))
st.markdown("---")

# VIZ 5: Multivariado REAL — Género x País x Watch Time
st.subheader("Visualización 5 — Género, país y tiempo de visualización (Multivariado)")
tabla_pct = pd.crosstab(df["country"], df["favorite_genre"], normalize="index") * 100
orden_genero = df["favorite_genre"].value_counts().index.tolist()
tabla_pct = tabla_pct[orden_genero]
tabla_wt = df.pivot_table(
    values="monthly_watch_time_mins", index="country", columns="favorite_genre", aggfunc="median"
)[orden_genero]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 5))
sns.heatmap(tabla_pct, annot=True, fmt=".1f", cmap="YlOrRd",
            linewidths=0.5, linecolor="white",
            cbar_kws={"label": "% usuarios"}, ax=ax1)
ax1.set_title("% de usuarios por género favorito\n(dentro de cada país)", fontweight="bold")
ax1.set_xlabel("Género"); ax1.set_ylabel("País")
ax1.tick_params(axis="x", rotation=30)

sns.heatmap(tabla_wt, annot=True, fmt=".0f", cmap="Blues",
            linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Minutos/mes (mediana)"}, ax=ax2)
ax2.set_title("Tiempo de visualización mediano\npor país y género (min/mes)", fontweight="bold")
ax2.set_xlabel("Género"); ax2.set_ylabel("")
ax2.tick_params(axis="x", rotation=30)
plt.tight_layout()
st.pyplot(fig); plt.close()

rango_pct = tabla_pct.values.max() - tabla_pct.values.min()
rango_wt = int(tabla_wt.values.max() - tabla_wt.values.min())
st.info("**Interpretación:** El mapa izquierdo confirma que las preferencias de género son homogéneas "
        "entre países (variación máxima: %.1f puntos porcentuales). Ningún país domina un género.\n\n"
        "El mapa derecho agrega una tercera variable: el tiempo de visualización mediano por combinación país-género. "
        "Aquí aparece más variación (%d min de rango entre celdas), lo que indica que la combinación "
        "género-país sí influye levemente en el consumo, sin un patrón geográfico claro.\n\n"
        "**Conclusión multivariada:** El comportamiento de consumo depende principalmente del plan (VIZ 3), "
        "no del género ni del país de forma individual." % (rango_pct, rango_wt))
st.markdown("---")

# VIZ 6: Tickets de soporte — NUEVA
st.subheader("Visualización 6 — Tickets de soporte al cliente (Univariado + Bivariado)")
tickets = df["customer_support_tickets"].dropna()
vc = tickets.value_counts().sort_index()
vc_display = vc[vc.index <= 4].copy()
vc_display[5] = vc[vc.index >= 5].sum()
vc_labels = [str(i) for i in vc_display.index[:-1]] + ["5+"]
pct_cero = (tickets == 0).mean() * 100

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
colores_bar = ["#1A5276","#2E86C1","#5DADE2","#AED6F1","#D6EAF8","#EAECEE"]
bars = ax1.bar(vc_labels, vc_display.values, color=colores_bar[:len(vc_display)], edgecolor="white")
for b, v in zip(bars, vc_display.values):
    ax1.text(b.get_x()+b.get_width()/2, v+30, "%d" % v, ha="center", fontsize=9, fontweight="bold")
ax1.set_title("Distribución de tickets de soporte")
ax1.set_xlabel("Cantidad de tickets"); ax1.set_ylabel("Número de usuarios")
ax1.text(0.97, 0.97, "%.1f%% sin tickets" % pct_cero, transform=ax1.transAxes,
         ha="right", va="top", fontsize=10,
         bbox=dict(boxstyle="round,pad=0.3", facecolor="#D5F5E3", edgecolor="#27AE60"))

media_tickets = df.groupby("subscription_plan")["customer_support_tickets"].mean().reindex(orden_plan)
bars2 = ax2.bar(orden_plan, media_tickets, color=list(colores_plan.values()), alpha=0.85, edgecolor="white")
for b, v in zip(bars2, media_tickets):
    ax2.text(b.get_x()+b.get_width()/2, v+0.01, "%.2f" % v, ha="center", fontweight="bold")
ax2.set_title("Promedio de tickets por plan")
ax2.set_ylabel("Tickets promedio")
ax2.set_ylim(0, media_tickets.max() * 1.3)
plt.tight_layout()
st.pyplot(fig); plt.close()

grupos_tk = [df[df["subscription_plan"]==p]["customer_support_tickets"].dropna() for p in orden_plan]
h_tk, p_tk = stats.kruskal(*grupos_tk)
resultado_tk = "No hay diferencia significativa" if p_tk > 0.05 else "Diferencia significativa"
mb = media_tickets["Básico"]; me = media_tickets["Estándar"]; mp = media_tickets["Premium"]
st.info("**Interpretación:** La mayoría de los usuarios (%.1f%%) no generó ningún ticket de soporte. "
        "La distribución es fuertemente asimétrica: el 98+ de los usuarios tiene 3 tickets o menos.\n\n"
        "El panel derecho muestra que el promedio de tickets es prácticamente idéntico entre planes "
        "(Básico: %.2f, Estándar: %.2f, Premium: %.2f).\n\n"
        "**Test de Kruskal-Wallis:** %s entre planes (H=%.3f, p=%.4f).\n\n"
        "**Conclusión:** Los tickets de soporte no están asociados al tipo de plan contratado. "
        "La experiencia de soporte es homogénea en todos los segmentos." % (pct_cero, mb, me, mp, resultado_tk, h_tk, p_tk))
