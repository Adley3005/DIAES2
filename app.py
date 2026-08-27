"""
Dashboard interactivo de Ventas de Vehículos - Streamlit
Curso: Diseño e Implementación en Ambientes Emergentes - USIL
Actividad: Introducción a Docker y Uso de Contenedores
Dataset: Car Sales (car_data.csv) - 23,906 transacciones reales de venta de vehículos
"""

import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

st.set_page_config(
    page_title="Dashboard de Ventas de Vehículos",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta: str) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    df["Date"] = pd.to_datetime(df["Date"], format="mixed")
    df = df.rename(columns={
        "Price ($)": "Precio",
        "Annual Income": "Ingreso_Anual",
        "Company": "Marca",
        "Model": "Modelo",
        "Body Style": "Tipo_Vehiculo",
        "Dealer_Region": "Region",
        "Dealer_Name": "Concesionario",
        "Transmission": "Transmision",
        "Engine": "Motor",
        "Color": "Color",
        "Gender": "Genero",
    })
    df["Motor"] = df["Motor"].str.replace("Â", " ", regex=False).str.strip()
    df["Anio_venta"] = df["Date"].dt.year
    df["Mes_venta"] = df["Date"].dt.to_period("M").astype(str)
    return df

DATA_PATH = "data/car_data.csv"
df = cargar_datos(DATA_PATH)

# ---------------------------------------------------------------------------
# Sidebar - Filtros interactivos
# ---------------------------------------------------------------------------
st.sidebar.title("🔎 Filtros")

fecha_min, fecha_max = df["Date"].min(), df["Date"].max()
rango_fechas = st.sidebar.date_input(
    "Rango de fechas",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max,
)

marcas_sel = st.sidebar.multiselect(
    "Marca", sorted(df["Marca"].unique()), default=list(df["Marca"].unique())
)
tipos_sel = st.sidebar.multiselect(
    "Tipo de vehículo (Body Style)", sorted(df["Tipo_Vehiculo"].unique()), default=list(df["Tipo_Vehiculo"].unique())
)
regiones_sel = st.sidebar.multiselect(
    "Región del concesionario", sorted(df["Region"].unique()), default=list(df["Region"].unique())
)
transmision_sel = st.sidebar.multiselect(
    "Transmisión", sorted(df["Transmision"].unique()), default=list(df["Transmision"].unique())
)
genero_sel = st.sidebar.multiselect(
    "Género del cliente", sorted(df["Genero"].unique()), default=list(df["Genero"].unique())
)

if len(rango_fechas) == 2:
    fecha_ini, fecha_fin = pd.to_datetime(rango_fechas[0]), pd.to_datetime(rango_fechas[1])
else:
    fecha_ini, fecha_fin = fecha_min, fecha_max

df_f = df[
    (df["Date"] >= fecha_ini)
    & (df["Date"] <= fecha_fin)
    & (df["Marca"].isin(marcas_sel))
    & (df["Tipo_Vehiculo"].isin(tipos_sel))
    & (df["Region"].isin(regiones_sel))
    & (df["Transmision"].isin(transmision_sel))
    & (df["Genero"].isin(genero_sel))
].copy()

st.sidebar.markdown("---")
st.sidebar.download_button(
    "⬇️ Descargar datos filtrados (CSV)",
    data=df_f.to_csv(index=False).encode("utf-8"),
    file_name="ventas_filtradas.csv",
    mime="text/csv",
)

# ---------------------------------------------------------------------------
# Encabezado y KPIs
# ---------------------------------------------------------------------------
st.title("🚗 Dashboard de Ventas de Vehículos")
st.caption("Dataset: Car Sales (car_data.csv) · 23,906 transacciones · Actividad Docker + Streamlit")

if df_f.empty:
    st.warning("No hay datos para los filtros seleccionados. Ajusta los filtros del panel lateral.")
    st.stop()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Unidades vendidas", f"{len(df_f):,}")
col2.metric("Ingresos totales", f"US$ {df_f['Precio'].sum():,.0f}")
col3.metric("Ticket promedio", f"US$ {df_f['Precio'].mean():,.0f}")
col4.metric("Ingreso anual promedio cliente", f"US$ {df_f['Ingreso_Anual'].mean():,.0f}")
col5.metric("Concesionarios activos", f"{df_f['Concesionario'].nunique():,}")

st.markdown("---")

# ---------------------------------------------------------------------------
# Tabs de análisis
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Tendencias", "🏆 Ranking", "🗺️ Regiones y concesionarios", "🔬 Exploración", "🤖 Predicción de precio"]
)

with tab1:
    st.subheader("Evolución mensual de ventas")
    serie_mensual = (
        df_f.groupby("Mes_venta")
        .agg(unidades=("Precio", "count"), ingresos=("Precio", "sum"))
        .reset_index()
    )
    fig_line = px.line(
        serie_mensual, x="Mes_venta", y="ingresos",
        markers=True, labels={"ingresos": "Ingresos (US$)", "Mes_venta": "Mes"},
        title="Ingresos por mes",
    )
    st.plotly_chart(fig_line, use_container_width=True)

    fig_unidades = px.bar(
        serie_mensual, x="Mes_venta", y="unidades",
        labels={"unidades": "Unidades vendidas", "Mes_venta": "Mes"},
        title="Unidades vendidas por mes",
    )
    st.plotly_chart(fig_unidades, use_container_width=True)

with tab2:
    st.subheader("Ranking de marcas y modelos")
    c1, c2 = st.columns(2)
    with c1:
        top_marcas = df_f.groupby("Marca")["Precio"].sum().sort_values(ascending=False).head(15).reset_index()
        fig_marcas = px.bar(
            top_marcas, x="Precio", y="Marca", orientation="h",
            labels={"Precio": "Ingresos (US$)", "Marca": "Marca"},
            title="Top 15 marcas por ingresos",
        )
        fig_marcas.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_marcas, use_container_width=True)
    with c2:
        top_modelos = (
            df_f.groupby("Modelo")["Precio"].count().sort_values(ascending=False).head(10).reset_index()
        )
        top_modelos.columns = ["Modelo", "unidades"]
        fig_modelos = px.bar(
            top_modelos, x="unidades", y="Modelo", orientation="h",
            title="Top 10 modelos más vendidos",
        )
        fig_modelos.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_modelos, use_container_width=True)

    fig_tipo = px.pie(
        df_f, names="Tipo_Vehiculo", title="Participación por tipo de vehículo (Body Style)", hole=0.4
    )
    st.plotly_chart(fig_tipo, use_container_width=True)

with tab3:
    st.subheader("Desempeño por región y concesionario")
    c1, c2 = st.columns(2)
    with c1:
        por_region = df_f.groupby("Region")["Precio"].sum().reset_index()
        fig_region = px.bar(
            por_region.sort_values("Precio", ascending=False),
            x="Region", y="Precio", title="Ingresos por región",
            labels={"Precio": "Ingresos (US$)"},
        )
        st.plotly_chart(fig_region, use_container_width=True)
    with c2:
        top_concesionarios = (
            df_f.groupby("Concesionario")["Precio"].sum().sort_values(ascending=False).head(10).reset_index()
        )
        fig_conc = px.bar(
            top_concesionarios, x="Precio", y="Concesionario", orientation="h",
            title="Top 10 concesionarios por ingresos",
        )
        fig_conc.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_conc, use_container_width=True)

    st.markdown("**Mapa de calor: Región x Mes (unidades vendidas)**")
    heat = df_f.groupby(["Region", "Mes_venta"]).size().reset_index(name="unidades")
    heat_pivot = heat.pivot(index="Region", columns="Mes_venta", values="unidades").fillna(0)
    fig_heat = px.imshow(
        heat_pivot, aspect="auto", color_continuous_scale="Blues",
        labels=dict(x="Mes", y="Región", color="Unidades"),
    )
    st.plotly_chart(fig_heat, use_container_width=True)

with tab4:
    st.subheader("Exploración de relaciones entre variables")
    c1, c2 = st.columns(2)
    with c1:
        fig_scatter = px.scatter(
            df_f, x="Ingreso_Anual", y="Precio", color="Tipo_Vehiculo",
            hover_data=["Marca", "Modelo"],
            title="Precio del vehículo vs. ingreso anual del cliente",
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    with c2:
        fig_box = px.box(
            df_f, x="Transmision", y="Precio", color="Transmision",
            title="Distribución de precio por tipo de transmisión",
        )
        st.plotly_chart(fig_box, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig_color = px.pie(df_f, names="Color", title="Distribución por color de vehículo")
        st.plotly_chart(fig_color, use_container_width=True)
    with c4:
        fig_genero = px.histogram(
            df_f, x="Genero", y="Precio", histfunc="avg",
            title="Precio promedio por género del cliente",
        )
        st.plotly_chart(fig_genero, use_container_width=True)

    st.markdown("**Tabla de datos filtrados**")
    st.dataframe(df_f.sort_values("Date", ascending=False), use_container_width=True, height=300)

with tab5:
    st.subheader("Estimación de precio de venta con Machine Learning")
    st.caption(
        "Modelo de regresión lineal entrenado en vivo sobre los datos filtrados, "
        "para estimar el precio de venta esperado según las características del vehículo y del cliente."
    )

    if len(df_f) < 50:
        st.info("Se necesitan al menos 50 registros filtrados para entrenar el modelo de forma confiable.")
    else:
        features_cat = ["Marca", "Tipo_Vehiculo", "Region", "Transmision", "Color"]
        features_num = ["Ingreso_Anual"]
        X = df_f[features_cat + features_num]
        y = df_f["Precio"]

        preprocesador = ColumnTransformer(
            transformers=[("cat", OneHotEncoder(handle_unknown="ignore"), features_cat)],
            remainder="passthrough",
        )
        modelo = Pipeline([("prep", preprocesador), ("reg", LinearRegression())])

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        modelo.fit(X_train, y_train)
        y_pred = modelo.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        c1, c2 = st.columns(2)
        c1.metric("Error absoluto medio (MAE)", f"US$ {mae:,.0f}")
        c2.metric("R² del modelo", f"{r2:.2f}")

        st.markdown("#### Simulador: estima el precio de un vehículo")
        s1, s2, s3 = st.columns(3)
        with s1:
            in_marca = st.selectbox("Marca", sorted(df_f["Marca"].unique()))
            in_tipo = st.selectbox("Tipo de vehículo", sorted(df_f["Tipo_Vehiculo"].unique()))
        with s2:
            in_region = st.selectbox("Región", sorted(df_f["Region"].unique()))
            in_transmision = st.selectbox("Transmisión", sorted(df_f["Transmision"].unique()))
        with s3:
            in_color = st.selectbox("Color", sorted(df_f["Color"].unique()))
            in_ingreso = st.slider(
                "Ingreso anual del cliente (US$)",
                int(df_f["Ingreso_Anual"].min()), int(df_f["Ingreso_Anual"].max()),
                int(df_f["Ingreso_Anual"].median()),
            )

        entrada = pd.DataFrame([{
            "Marca": in_marca, "Tipo_Vehiculo": in_tipo, "Region": in_region,
            "Transmision": in_transmision, "Color": in_color, "Ingreso_Anual": in_ingreso,
        }])
        precio_estimado = modelo.predict(entrada)[0]
        st.success(f"💰 Precio de venta estimado: **US$ {precio_estimado:,.0f}**")

st.markdown("---")
st.caption(
    "Dashboard desarrollado con Streamlit · Contenedorizado con Docker · "
    "Actividad de Aprendizaje Semana 02 - Diseño e Implementación en Ambientes Emergentes - USIL"
)
