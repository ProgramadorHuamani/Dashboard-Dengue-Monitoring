import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from src.utils.helpers import filter_data

def render_mapa_alerta(dim_geo, dim_enfermedad, dim_tiempo, fact_agrupado, dim_establecimiento, df_dashboard, departamento_seleccionado, ano_seleccionado, rango_semanas, enfermedades_seleccionadas, theme_mode):
    st.markdown('<h3 style="margin-top:0;"><i class="fa-solid fa-map-location-dot"></i> Distribución Geográfica y Nivel de Riesgo por Distrito</h3>', unsafe_allow_html=True)
    st.write("Identificación rápida de zonas críticas con base en la incidencia acumulada de casos y establecimientos de salud disponibles en cada región.")
    
    # 1. KPI Metrics Row
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    
    total_casos_filtro = df_dashboard['num_casos'].sum()
    
    # Compare with same range in previous year if exists
    prev_year = ano_seleccionado - 1
    prev_times = dim_tiempo[
        (dim_tiempo['ano'] == prev_year) & 
        (dim_tiempo['semana'].between(rango_semanas[0], rango_semanas[1]))
    ]['id_tiempo'].tolist()
    
    if departamento_seleccionado != "TODOS":
        prev_ubigeos = dim_geo[dim_geo['departamento'] == departamento_seleccionado]['ubigeo'].tolist()
    else:
        prev_ubigeos = dim_geo['ubigeo'].tolist()
        
    filtered_disease_ids = dim_enfermedad[dim_enfermedad['enfermedad'].isin(enfermedades_seleccionadas)]['id_enfermedad'].tolist()
    
    prev_cases_df = fact_agrupado[
        fact_agrupado['id_tiempo'].isin(prev_times) &
        fact_agrupado['id_enfermedad'].isin(filtered_disease_ids) &
        fact_agrupado['ubigeo'].isin(prev_ubigeos)
    ]
    total_casos_prev = prev_cases_df['num_casos'].sum()
    
    # Calculate percentage change
    if total_casos_prev > 0:
        pct_change = ((total_casos_filtro - total_casos_prev) / total_casos_prev) * 100
        trend_text = f"{pct_change:+.1f}% vs año anterior"
        trend_class = "trend-up" if pct_change > 0 else "trend-down"
    else:
        trend_text = "Sin datos de año anterior"
        trend_class = ""

    # Metric 1: Total Cases
    with kpi_col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-virus"></i> Casos Reportados</div>
            <div class="kpi-value">{total_casos_filtro:,}</div>
            <div class="kpi-trend {trend_class}">{trend_text}</div>
        </div>
        """, unsafe_allow_html=True)
        
    # Metric 2: Active Health Centers
    if departamento_seleccionado != "TODOS":
        total_est = dim_establecimiento[dim_establecimiento['ubigeo'].isin(dim_geo[dim_geo['departamento'] == departamento_seleccionado]['ubigeo'])]['id_ipress'].count()
    else:
        total_est = dim_establecimiento['id_ipress'].count()
        
    with kpi_col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-hospital"></i> IPRESS Activas</div>
            <div class="kpi-value">{total_est:,}</div>
            <div class="kpi-trend" style="color: #60A5FA;">Establecimientos de salud</div>
        </div>
        """, unsafe_allow_html=True)
        
    # Metric 3: Districts in High Risk (ALTO)
    dist_cases_sum = df_dashboard.groupby('ubigeo')['num_casos'].sum().reset_index()
    
    def calc_period_risk(c):
        if c > 50: return 'ALTO'
        elif c > 10: return 'MEDIO'
        elif c > 0: return 'BAJO'
        return 'SIN_CASOS'
        
    dist_cases_sum['riesgo'] = dist_cases_sum['num_casos'].apply(calc_period_risk)
    
    total_distritos_activos = len(dist_cases_sum)
    alto_riesgo_count = len(dist_cases_sum[dist_cases_sum['riesgo'] == 'ALTO'])
    alto_riesgo_pct = (alto_riesgo_count / total_distritos_activos * 100) if total_distritos_activos > 0 else 0
    
    with kpi_col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-triangle-exclamation"></i> Distritos Riesgo Alto</div>
            <div class="kpi-value">{alto_riesgo_count}</div>
            <div class="kpi-trend trend-up">{alto_riesgo_pct:.1f}% de distritos activos</div>
        </div>
        """, unsafe_allow_html=True)
        
    # Metric 4: Severe Cases (Dengue Grave)
    grave_cases = df_dashboard[df_dashboard['enfermedad'] == 'DENGUE GRAVE']['num_casos'].sum()
    grave_pct = (grave_cases / total_casos_filtro * 100) if total_casos_filtro > 0 else 0
    
    with kpi_col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-skull-crossbones"></i> Dengue Grave</div>
            <div class="kpi-value">{grave_cases:,}</div>
            <div class="kpi-trend" style="color: {'#EF4444' if grave_pct > 1.0 else '#F59E0B'}">{grave_pct:.2f}% del total de casos</div>
        </div>
        """, unsafe_allow_html=True)

    # 2. Map Visualizations
    map_col1, map_col2 = st.columns([3, 1])
    
    with map_col1:
        map_df = df_dashboard.groupby(['ubigeo', 'distrito', 'provincia', 'departamento', 'latitud', 'longitud'])['num_casos'].sum().reset_index()
        
        def map_risk_level(cases):
            if cases > 100: return 'ALTO'
            elif cases > 20: return 'MEDIO'
            else: return 'BAJO'
            
        map_df['nivel_riesgo'] = map_df['num_casos'].apply(map_risk_level)
        
        if len(map_df) > 0:
            color_map = {
                "ALTO": "#EF4444",
                "MEDIO": "#F59E0B",
                "BAJO": "#10B981"
            }
            
            lat_center = map_df['latitud'].mean()
            lon_center = map_df['longitud'].mean()
            
            map_style = "carto-darkmatter" if theme_mode == "dark" else "carto-positron"
            
            # Using px.scatter_map instead of px.scatter_mapbox
            fig_map = px.scatter_map(
                map_df,
                lat="latitud",
                lon="longitud",
                color="nivel_riesgo",
                size="num_casos",
                color_discrete_map=color_map,
                hover_name="distrito",
                hover_data={
                    "provincia": True,
                    "departamento": True,
                    "num_casos": ":,",
                    "nivel_riesgo": True,
                    "latitud": False,
                    "longitud": False
                },
                zoom=5 if departamento_seleccionado == "TODOS" else 7,
                center={"lat": lat_center, "lon": lon_center},
                height=600,
                size_max=30
            )
            
            fig_map.update_layout(
                map_style=map_style,
                margin={"r":0,"t":0,"l":0,"b":0},
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                legend=dict(
                    title="Nivel de Riesgo",
                    yanchor="top",
                    y=0.95,
                    xanchor="left",
                    x=0.05,
                    font=dict(color="#E2E8F0" if theme_mode == "dark" else "#1E293B"),
                    bgcolor="rgba(15, 23, 42, 0.85)" if theme_mode == "dark" else "rgba(255, 255, 255, 0.95)",
                    bordercolor="#1E293B" if theme_mode == "dark" else "#E2E8F0",
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_map, width='stretch')
        else:
            st.warning("No hay casos georreferenciados para los filtros seleccionados.")
            
    with map_col2:
        st.markdown('<h4><i class="fa-solid fa-list-ol"></i> Carga por Distrito</h4>', unsafe_allow_html=True)
        st.write("Acumulado para el período y filtros activos.")
        
        if len(map_df) > 0:
            top_districts = map_df.sort_values(by='num_casos', ascending=False).head(10)[['distrito', 'departamento', 'num_casos']]
            top_districts.columns = ['Distrito', 'Dpto.', 'Casos']
            st.dataframe(
                top_districts,
                width='stretch',
                hide_index=True
            )
            
            st.markdown("---")
            search_district = st.text_input("🔍 Buscar establecimiento de salud", "", key="search_health_center")
            if search_district:
                match_est = dim_establecimiento[
                    dim_establecimiento['nombre'].str.contains(search_district.upper()) |
                    dim_establecimiento['ubigeo'].str.contains(search_district)
                ].head(5)[['nombre', 'categoria', 'clasificacion']]
                
                if len(match_est) > 0:
                    st.dataframe(match_est, width='stretch', hide_index=True)
                else:
                    st.write("No se encontraron establecimientos activos.")
        else:
            st.write("Cargando datos distritales...")
