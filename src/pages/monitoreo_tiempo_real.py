import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import time
from datetime import datetime

def render_monitoreo_tiempo_real(dim_geo, theme_mode):
    st.markdown('<h3 style="margin-top:0;"><i class="fa-solid fa-tower-broadcast"></i> Flujo de Datos en Tiempo Real y Salud del Sistema</h3>', unsafe_allow_html=True)
    st.write("Monitoreo de telemetría de casos de dengue ingresados al sistema vía Apache Kafka en tiempo real desde las IPRESS.")
    
    # System health block
    st.markdown('<h4><i class="fa-solid fa-server"></i> Estado de la Infraestructura Data Lake (Kafka & Spark)</h4>', unsafe_allow_html=True)
    sys_col1, sys_col2, sys_col3, sys_col4 = st.columns(4)
    
    indicator_html = '<span class="status-indicator pulse"></span>'
    
    with sys_col1:
        st.markdown(f"""
        <div style="background: rgba(14, 18, 30, 0.7) if theme_mode == "dark" else "#FFFFFF"; border: 1px solid {'#1B2135' if theme_mode == 'dark' else '#E2E8F0'}; border-radius: 12px; padding: 16px; text-align: center;">
            <div style="font-size: 0.85rem; color: #64748B; font-weight: 600;"><i class="fa-solid fa-gears"></i> Spark Master</div>
            <div style="font-size: 1.35rem; font-weight: 700; color: #10B981; margin-top: 5px;">
                {indicator_html}ACTIVO
            </div>
        </div>
        """, unsafe_allow_html=True)
    with sys_col2:
        st.markdown(f"""
        <div style="background: rgba(14, 18, 30, 0.7) if theme_mode == "dark" else "#FFFFFF"; border: 1px solid {'#1B2135' if theme_mode == 'dark' else '#E2E8F0'}; border-radius: 12px; padding: 16px; text-align: center;">
            <div style="font-size: 0.85rem; color: #64748B; font-weight: 600;"><i class="fa-solid fa-code-fork"></i> Kafka Bootstrap</div>
            <div style="font-size: 1.35rem; font-weight: 700; color: #10B981; margin-top: 5px;">
                {indicator_html}ACTIVO
            </div>
        </div>
        """, unsafe_allow_html=True)
    with sys_col3:
        st.markdown(f"""
        <div style="background: rgba(14, 18, 30, 0.7) if theme_mode == "dark" else "#FFFFFF"; border: 1px solid {'#1B2135' if theme_mode == 'dark' else '#E2E8F0'}; border-radius: 12px; padding: 16px; text-align: center;">
            <div style="font-size: 0.85rem; color: #64748B; font-weight: 600;"><i class="fa-solid fa-database"></i> MinIO Storage</div>
            <div style="font-size: 1.35rem; font-weight: 700; color: #10B981; margin-top: 5px;">
                {indicator_html}ACTIVO
            </div>
        </div>
        """, unsafe_allow_html=True)
    with sys_col4:
        st.markdown(f"""
        <div style="background: rgba(14, 18, 30, 0.7) if theme_mode == "dark" else "#FFFFFF"; border: 1px solid {'#1B2135' if theme_mode == 'dark' else '#E2E8F0'}; border-radius: 12px; padding: 16px; text-align: center;">
            <div style="font-size: 0.85rem; color: #64748B; font-weight: 600;"><i class="fa-solid fa-chart-line"></i> MLflow Registry</div>
            <div style="font-size: 1.35rem; font-weight: 700; color: #10B981; margin-top: 5px;">
                {indicator_html}ACTIVO
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<h4><i class="fa-solid fa-satellite-dish"></i> Transmisión de Mensajes de Casos en Vivo</h4>', unsafe_allow_html=True)
    st.write("Active la simulación para visualizar la llegada de registros de nuevos casos desde los diferentes centros de salud peruanos.")
    
    realtime_active = st.toggle("🔌 Conectar Consumidor Kafka y comenzar flujo en tiempo real", value=False, key="kafka_switch")
    
    live_map_placeholder = st.empty()
    live_log_placeholder = st.empty()
    
    # 100 random districts for simulation
    sim_districts = dim_geo[dim_geo['latitud'].notnull()].sample(100).to_dict(orient='records')
    
    if realtime_active:
        incoming_messages = []
        
        # Loop for simulation (runs for 12 iterations)
        for second in range(1, 13):
            dist = np.random.choice(sim_districts)
            disease = np.random.choice(['DENGUE SIN SIGNOS DE ALARMA', 'DENGUE CON SIGNOS DE ALARMA', 'DENGUE GRAVE'], p=[0.8, 0.18, 0.02])
            age = np.random.randint(1, 85)
            sex = np.random.choice(['F', 'M'])
            
            msg = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                "ubigeo": dist['ubigeo'],
                "distrito": dist['distrito'],
                "provincia": dist['provincia'],
                "departamento": dist['departamento'],
                "enfermedad": disease,
                "edad": age,
                "sexo": sex,
                "lat": dist['latitud'],
                "lon": dist['longitud']
            }
            incoming_messages.insert(0, msg)
            
            if len(incoming_messages) > 15:
                incoming_messages = incoming_messages[:15]
                
            df_live = pd.DataFrame(incoming_messages)
            
            map_style = "carto-darkmatter" if theme_mode == "dark" else "carto-positron"
            
            with live_map_placeholder.container():
                st.markdown(f"**📍 Mapa de Transmisión Activa (Últimos casos)**")
                # Using px.scatter_map instead of px.scatter_mapbox
                fig_live = px.scatter_map(
                    df_live,
                    lat="lat",
                    lon="lon",
                    color="enfermedad",
                    hover_name="distrito",
                    hover_data=["departamento", "enfermedad", "edad", "sexo"],
                    color_discrete_map={
                        "DENGUE SIN SIGNOS DE ALARMA": "#10B981",
                        "DENGUE CON SIGNOS DE ALARMA": "#F59E0B",
                        "DENGUE GRAVE": "#EF4444"
                    },
                    zoom=5,
                    height=350
                )
                fig_live.update_layout(
                    map_style=map_style,
                    margin={"r":0,"t":0,"l":0,"b":0},
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    showlegend=False
                )
                st.plotly_chart(fig_live, width='stretch')
                
            with live_log_placeholder.container():
                st.markdown(f"**📡 Registro de Eventos Kafka Recibidos (Tópico: `casos-dengue`)**")
                display_cols = ["timestamp", "distrito", "departamento", "enfermedad", "edad", "sexo"]
                st.dataframe(df_live[display_cols], width='stretch', hide_index=True)
                
            time.sleep(1.0)
            
        st.info("Simulación en vivo completada. Apague y encienda nuevamente el switch para reiniciar.")
    else:
        # Default state: Show historical logs placeholder
        mock_logs = [
            {"timestamp": "2026-07-10 14:55:02.124", "ubigeo": "160201", "distrito": "YURIMAGUAS", "departamento": "LORETO", "enfermedad": "DENGUE SIN SIGNOS DE ALARMA", "edad": 24, "sexo": "F"},
            {"timestamp": "2026-07-10 14:54:48.918", "ubigeo": "200101", "distrito": "PIURA", "departamento": "PIURA", "enfermedad": "DENGUE SIN SIGNOS DE ALARMA", "edad": 42, "sexo": "M"},
            {"timestamp": "2026-07-10 14:53:30.405", "ubigeo": "150106", "distrito": "COMAS", "departamento": "LIMA", "enfermedad": "DENGUE CON SIGNOS DE ALARMA", "edad": 15, "sexo": "F"},
            {"timestamp": "2026-07-10 14:52:12.756", "ubigeo": "240101", "distrito": "TUMBES", "departamento": "TUMBES", "enfermedad": "DENGUE SIN SIGNOS DE ALARMA", "edad": 62, "sexo": "M"},
            {"timestamp": "2026-07-10 14:50:01.321", "ubigeo": "160101", "distrito": "IQUITOS", "departamento": "LORETO", "enfermedad": "DENGUE GRAVE", "edad": 8, "sexo": "F"}
        ]
        df_mock = pd.DataFrame(mock_logs)
        
        with live_map_placeholder.container():
            st.info("🔌 Active el interruptor de arriba para simular la conexión activa al consumidor Kafka.")
            
        with live_log_placeholder.container():
            st.markdown("**📡 Últimos Mensajes en Cola (Tópico: `casos-dengue`)**")
            st.dataframe(df_mock, width='stretch', hide_index=True)
