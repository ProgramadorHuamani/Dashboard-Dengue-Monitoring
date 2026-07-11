import streamlit as st
import pandas as pd
import numpy as np
import os

# Import custom architecture components
from src.utils.theme_manager import get_theme_css
from src.utils.helpers import load_all_data, filter_data
from src.pages.mapa_alerta import render_mapa_alerta
from src.pages.evolucion_pronostico import render_evolucion_pronostico
from src.pages.ranking_distritos import render_ranking_distritos
from src.pages.noticias_sentimiento import render_noticias_sentimiento
from src.pages.monitoreo_tiempo_real import render_monitoreo_tiempo_real

# ----------------------------------------------------
# INITIAL STREAMLIT PAGE CONFIG
# ----------------------------------------------------
st.set_page_config(
    page_title="VigiDengue Perú - Alerta Temprana",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize theme session state
if 'theme' not in st.session_state:
    st.session_state['theme'] = 'dark'

# Load the custom CSS based on selected theme
get_theme_css(st.session_state['theme'])

# ----------------------------------------------------
# DATABASE LOADING
# ----------------------------------------------------
try:
    (dim_geo, dim_enfermedad, dim_tiempo, fact_agrupado, 
     kpi_dist_semana, ranking_distritos, resumen_nacional, 
     noticias_sentimiento, predicciones_riesgo, dim_establecimiento) = load_all_data()
except Exception as e:
    st.error(f"Error crítico al cargar las tablas del almacén de datos (Data-Logic-UI Separation): {e}")
    st.stop()

# ----------------------------------------------------
# SIDEBAR NAVIGATION & THEME TOGGLE
# ----------------------------------------------------
st.sidebar.markdown('<h2 style="text-align: center; margin-bottom: 20px;"><i class="fa-solid fa-virus-covid"></i> CONFIGURACIÓN</h2>', unsafe_allow_html=True)

# Theme Toggle Switch with Sun/Moon Icons (NO EMOJIS)
st.sidebar.markdown("---")
st.sidebar.markdown("<strong>⚙️ Estilo Visual</strong>", unsafe_allow_html=True)
theme_col1, theme_col2 = st.sidebar.columns([1, 4])
with theme_col1:
    if st.session_state['theme'] == 'dark':
        st.markdown('<div style="font-size: 1.5rem; text-align: center; color: #F59E0B; margin-top:2px;"><i class="fa-solid fa-moon"></i></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size: 1.5rem; text-align: center; color: #EF4444; margin-top:2px;"><i class="fa-solid fa-sun"></i></div>', unsafe_allow_html=True)
with theme_col2:
    mode = st.toggle("Modo Oscuro", value=(st.session_state['theme'] == 'dark'), key="theme_toggle")
    st.session_state['theme'] = 'dark' if mode else 'light'

st.sidebar.markdown("---")
st.sidebar.markdown("<strong>🔍 Parámetros Epidemiológicos</strong>", unsafe_allow_html=True)

# Department Filter
departamentos = sorted(dim_geo['departamento'].unique())
departamento_seleccionado = st.sidebar.selectbox(
    "Departamento",
    ["TODOS"] + departamentos,
    index=0
)

# Year Filter
anos = sorted(dim_tiempo['ano'].unique(), reverse=True)
ano_seleccionado = st.sidebar.selectbox(
    "Año de Análisis",
    anos,
    index=0
)

# Week Range Filter
semanas_del_ano = sorted(dim_tiempo[dim_tiempo['ano'] == ano_seleccionado]['semana'].unique())
min_sem, max_sem = int(min(semanas_del_ano)), int(max(semanas_del_ano))

rango_semanas = st.sidebar.slider(
    "Rango de Semanas",
    min_value=min_sem,
    max_value=max_sem,
    value=(min_sem, max_sem),
    key="week_slider"
)

# Disease Type Filter
enfermedades = sorted(dim_enfermedad['enfermedad'].unique())
enfermedades_seleccionadas = st.sidebar.multiselect(
    "Tipos de Dengue",
    enfermedades,
    default=enfermedades,
    key="disease_filter"
)

# ----------------------------------------------------
# MAIN TITLE BLOCK (GRADIENT AND HOVER EFFECTS)
# ----------------------------------------------------
st.markdown('<h1 class="main-title">VIGIDENGUE PERÚ</h1>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Portal de Inteligencia Epidemiológica y Alerta Temprana de Brotes de Dengue</div>', unsafe_allow_html=True)

# Apply filters
df_dashboard = filter_data(
    fact_agrupado, dim_geo, dim_enfermedad, dim_tiempo,
    departamento_seleccionado, ano_seleccionado, rango_semanas, enfermedades_seleccionadas
)

# ----------------------------------------------------
# APP NAVIGATION TABS (No emojis, styled via theme_manager CSS)
# ----------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Mapa de Alerta",
    "Evolución y Pronóstico",
    "Ranking de Distritos",
    "Percepción en Medios",
    "Monitoreo en Vivo"
])

# ----------------------------------------------------
# TAB RENDERING
# ----------------------------------------------------
with tab1:
    render_mapa_alerta(
        dim_geo, dim_enfermedad, dim_tiempo, fact_agrupado, dim_establecimiento, 
        df_dashboard, departamento_seleccionado, ano_seleccionado, rango_semanas, 
        enfermedades_seleccionadas, st.session_state['theme']
    )

with tab2:
    render_evolucion_pronostico(
        df_dashboard, resumen_nacional, predicciones_riesgo, 
        departamento_seleccionado, ano_seleccionado, rango_semanas, st.session_state['theme']
    )

with tab3:
    render_ranking_distritos(
        ranking_distritos, departamento_seleccionado, st.session_state['theme']
    )

with tab4:
    render_noticias_sentimiento(
        noticias_sentimiento, st.session_state['theme']
    )

with tab5:
    render_monitoreo_tiempo_real(
        dim_geo, st.session_state['theme']
    )
