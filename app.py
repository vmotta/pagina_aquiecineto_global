import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Aquecimento Global desde a Revolução Industrial",
    page_icon="🌍",
    layout="wide",
)

st.title("🌍 Aquecimento Global desde a Revolução Industrial")
st.markdown(
    """
Esta página apresenta uma visão histórica (1850–2023) da evolução do clima global
com **séries aproximadas por interpolação** entre marcos históricos amplamente
reportados por organizações como NASA, NOAA e IPCC.
"""
)


@st.cache_data
def build_dataset() -> pd.DataFrame:
    years = np.arange(1850, 2024)

    # Marcos históricos aproximados para interpolação (valores globais)
    temp_anchor = {
        1850: -0.30,
        1880: -0.20,
        1910: -0.42,
        1940: 0.05,
        1970: -0.02,
        1990: 0.45,
        2000: 0.63,
        2010: 0.85,
        2020: 1.12,
        2023: 1.28,
    }

    co2_anchor = {
        1850: 285,
        1900: 296,
        1950: 311,
        1980: 339,
        1990: 354,
        2000: 370,
        2010: 390,
        2020: 414,
        2023: 420,
    }

    sea_level_anchor = {
        1850: -80,
        1900: -65,
        1950: -40,
        1980: -20,
        2000: -5,
        2010: 20,
        2020: 45,
        2023: 55,
    }

    emissions_anchor = {
        1850: 0.2,
        1900: 2.0,
        1950: 6.0,
        1970: 15.0,
        1990: 22.0,
        2000: 25.0,
        2010: 33.0,
        2019: 36.7,
        2020: 34.8,
        2023: 37.4,
    }

    def interpolate(anchor_dict: dict[int, float]) -> np.ndarray:
        x = np.array(sorted(anchor_dict.keys()))
        y = np.array([anchor_dict[k] for k in x])
        return np.interp(years, x, y)

    df = pd.DataFrame(
        {
            "Ano": years,
            "Anomalia de temperatura (°C)": interpolate(temp_anchor),
            "CO₂ atmosférico (ppm)": interpolate(co2_anchor),
            "Nível médio do mar vs. 1900 (mm)": interpolate(sea_level_anchor),
            "Emissões globais de CO₂ (GtCO₂/ano)": interpolate(emissions_anchor),
        }
    )

    return df


df = build_dataset()

st.sidebar.header("Filtros")
start_year, end_year = st.sidebar.slider(
    "Intervalo de anos",
    min_value=int(df["Ano"].min()),
    max_value=int(df["Ano"].max()),
    value=(1850, 2023),
)

filtered = df[(df["Ano"] >= start_year) & (df["Ano"] <= end_year)]

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Aquecimento até 2023", f"{df.iloc[-1]['Anomalia de temperatura (°C)']:.2f} °C")
with col2:
    st.metric("CO₂ em 2023", f"{df.iloc[-1]['CO₂ atmosférico (ppm)']:.0f} ppm")
with col3:
    st.metric("Nível do mar em 2023", f"{df.iloc[-1]['Nível médio do mar vs. 1900 (mm)']:.0f} mm")
with col4:
    st.metric("Emissões em 2023", f"{df.iloc[-1]['Emissões globais de CO₂ (GtCO₂/ano)']:.1f} Gt")

st.divider()

left, right = st.columns(2)

with left:
    fig_temp = px.line(
        filtered,
        x="Ano",
        y="Anomalia de temperatura (°C)",
        markers=False,
        title="Anomalia de temperatura global",
    )
    fig_temp.add_hline(y=0, line_dash="dash", line_color="gray")
    st.plotly_chart(fig_temp, use_container_width=True)

    fig_co2 = px.area(
        filtered,
        x="Ano",
        y="CO₂ atmosférico (ppm)",
        title="Concentração de CO₂ na atmosfera",
    )
    st.plotly_chart(fig_co2, use_container_width=True)

with right:
    fig_sea = px.line(
        filtered,
        x="Ano",
        y="Nível médio do mar vs. 1900 (mm)",
        title="Elevação do nível médio do mar",
    )
    st.plotly_chart(fig_sea, use_container_width=True)

    fig_emissions = px.bar(
        filtered,
        x="Ano",
        y="Emissões globais de CO₂ (GtCO₂/ano)",
        title="Emissões globais de CO₂",
    )
    st.plotly_chart(fig_emissions, use_container_width=True)

st.subheader("Relação entre CO₂ e temperatura")
fig_corr = px.scatter(
    filtered,
    x="CO₂ atmosférico (ppm)",
    y="Anomalia de temperatura (°C)",
    trendline="ols",
    title="Quanto maior o CO₂, maior a anomalia de temperatura",
)
st.plotly_chart(fig_corr, use_container_width=True)

st.caption(
    ""
    "Nota: esta aplicação foi feita para fins educacionais e usa uma série histórica"
    " aproximada por interpolação para facilitar visualização em um app Streamlit."
)
