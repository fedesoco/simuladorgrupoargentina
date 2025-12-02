import pandas as pd
import streamlit as st

# ---------------------------
# Configuración básica página
# ---------------------------
st.set_page_config(
    page_title="Simulador de Grupo - Argentina",
    layout="wide"
)

st.title("🧮 Simulador de grupos de Argentina - Mundial")

st.markdown(
    """
    Subí el archivo **de grupos posibles** (el `grupos.xlsx` que generaste antes)
    y elegí qué rivales ya le tocaron a Argentina en cada bombo.

    La página te va a mostrar:
    - Cuántos grupos posibles quedan.
    - Qué tan duro es el grupo **en promedio por partido**.
    - Los 10 grupos más difíciles y los 10 más accesibles.
    - La probabilidad actual de que te toque cada equipo de cada bombo.
    """
)

# ---------------------------
# Subida de archivo
# ---------------------------
uploaded_file = st.file_uploader(
    "📂 Subí tu archivo de grupos (`grupos.xlsx`)",
    type=["xlsx", "csv"]
)

if uploaded_file is None:
    st.info("Esperando que subas el archivo de grupos...")
    st.stop()

# Leer archivo
if uploaded_file.name.lower().endswith(".csv"):
    df_all = pd.read_csv(uploaded_file)
else:
    df_all = pd.read_excel(uploaded_file)

# Columnas esperadas (las que genera el script de grupos)
required_cols = [
    "Rival_B2", "Confed_B2", "P_lose_%_B2",
    "Rival_B3", "Confed_B3", "P_lose_%_B3",
    "Rival_B4", "Confed_B4", "P_lose_%_B4",
    "Grupo_P_lose_sum_%", "Grupo_P_lose_avg_%"
]

missing = [c for c in required_cols if c not in df_all.columns]
if missing:
    st.error(
        "⚠️ Tu archivo no tiene las columnas esperadas.\n\n"
        f"Faltan estas columnas: {missing}"
    )
    st.stop()

# ---------------------------
# Sidebar: selección de rivales ya sorteados
# ---------------------------
st.sidebar.header("⚽ Estado del sorteo")

# Opciones para cada bombo (incluyendo "ninguno")
b2_opts = ["(ninguno)"] + sorted(df_all["Rival_B2"].dropna().unique().tolist())
b3_opts = ["(ninguno)"] + sorted(df_all["Rival_B3"].dropna().unique().tolist())
b4_opts = ["(ninguno)"] + sorted(df_all["Rival_B4"].dropna().unique().tolist())

sel_b2 = st.sidebar.selectbox("Rival del Bombo 2", b2_opts)
sel_b3 = st.sidebar.selectbox("Rival del Bombo 3", b3_opts)
sel_b4 = st.sidebar.selectbox("Rival del Bombo 4", b4_opts)

fixed_teams = [t for t in [sel_b2, sel_b3, sel_b4] if t != "(ninguno)"]

# ---------------------------
# Filtrado según lo sorteado
# ---------------------------
df_actual = df_all.copy()

for team in fixed_teams:
    mask = (
        (df_actual["Rival_B2"] == team) |
        (df_actual["Rival_B3"] == team) |
        (df_actual["Rival_B4"] == team)
    )
    df_actual = df_actual[mask]

# ---------------------------
# Resumen general
# ---------------------------
st.subheader("📊 Resumen del escenario actual")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Grupos posibles restantes",
        len(df_actual)
    )

if len(df_actual) == 0:
    st.warning("Con esta combinación de rivales no queda ningún grupo posible.")
    st.stop()

# usamos el promedio por partido (Grupo_P_lose_avg_%)
with col2:
    avg_avg = df_actual["Grupo_P_lose_avg_%"].mean()
    st.metric(
        "Dureza promedio (por partido, % derrota)",
        f"{avg_avg:.1f}"
    )

with col3:
    min_avg = df_actual["Grupo_P_lose_avg_%"].min()
    max_avg = df_actual["Grupo_P_lose_avg_%"].max()
    st.metric(
        "Dureza mínima / máxima (por partido)",
        f"{min_avg:.1f} / {max_avg:.1f}"
    )

st.markdown(
    f"""
    **Rivales ya fijos en el grupo de Argentina:**  
    {", ".join(fixed_teams) if fixed_teams else "_Ninguno todavía_"}
    """
)

# ---------------------------
# Tablas de grupos (difíciles / accesibles)
# ---------------------------
st.subheader("🔍 Grupos más difíciles y más accesibles")

col_left, col_right = st.columns(2)

cols_to_show = [
    "Rival_B2", "Confed_B2", "P_lose_%_B2",
    "Rival_B3", "Confed_B3", "P_lose_%_B3",
    "Rival_B4", "Confed_B4", "P_lose_%_B4",
    "Grupo_P_lose_sum_%", "Grupo_P_lose_avg_%"
]

with col_left:
    st.markdown("#### 🟥 Top 10 grupos más difíciles")
    st.dataframe(
        df_actual.sort_values("Grupo_P_lose_avg_%", ascending=False)
                 .head(10)[cols_to_show],
        use_container_width=True
    )

with col_right:
    st.markdown("#### 🟩 Top 10 grupos más accesibles")
    st.dataframe(
        df_actual.sort_values("Grupo_P_lose_avg_%", ascending=True)
                 .head(10)[cols_to_show],
        use_container_width=True
    )

# ---------------------------
# Probabilidades por bombo
# ---------------------------
st.subheader("📈 Probabilidades por bombo (entre los grupos que quedan)")

for col_name, label in [
    ("Rival_B2", "Bombo 2"),
    ("Rival_B3", "Bombo 3"),
    ("Rival_B4", "Bombo 4"),
]:
    st.markdown(f"#### {label}")
    probs = (df_actual[col_name].value_counts(normalize=True) * 100).round(1)
    probs_df = probs.reset_index()
    probs_df.columns = ["Equipo", "Probabilidad %"]
    st.dataframe(probs_df, use_container_width=True)
