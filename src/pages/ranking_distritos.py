import streamlit as st
import pandas as pd
import plotly.express as px

def render_ranking_distritos(ranking_distritos, departamento_seleccionado, theme_mode):
    st.markdown('<h3 style="margin-top:0;"><i class="fa-solid fa-ranking-star"></i> Ranking de Distritos con Mayor Carga de Morbilidad</h3>', unsafe_allow_html=True)
    st.write("Identificación priorizada de distritos críticos en el Perú para la focalización de brigadas sanitarias de fumigación y control vectorial.")
    
    # Filter ranking based on selected department
    ranking_filtered = ranking_distritos.copy()
    if departamento_seleccionado != "TODOS":
        ranking_filtered = ranking_filtered[ranking_filtered['departamento'] == departamento_seleccionado]
        
    slider_n = st.slider("Cantidad de distritos a mostrar", 5, 30, 15, key="ranking_slider")
    
    top_n_data = ranking_filtered.head(slider_n)
    
    text_color = '#E2E8F0' if theme_mode == 'dark' else '#1E293B'
    grid_color = '#1E293B' if theme_mode == 'dark' else '#E2E8F0'
    
    if len(top_n_data) > 0:
        fig_bar = px.bar(
            top_n_data,
            x='casos_totales',
            y='distrito',
            orientation='h',
            title=f"Top {slider_n} Distritos con Mayor Incidencia de Casos de Dengue (Acumulado Últimos 3 Años)",
            color='casos_totales',
            color_continuous_scale='Reds',
            labels={'casos_totales': 'Casos Totales Acumulados', 'distrito': 'Distrito'},
            category_orders={"distrito": top_n_data['distrito'].tolist()}
        )
        fig_bar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=text_color),
            xaxis=dict(showgrid=True, gridcolor=grid_color),
            yaxis=dict(showgrid=False),
            height=500
        )
        st.plotly_chart(fig_bar, width='stretch')
        
        # Display as styled table
        st.markdown('<h4><i class="fa-solid fa-table-list"></i> Detalle de Distritos Críticos</h4>', unsafe_allow_html=True)
        ranking_display = top_n_data.copy()
        ranking_display.columns = ['Ubigeo', 'Casos Acumulados', 'Departamento', 'Provincia', 'Distrito']
        st.dataframe(ranking_display, width='stretch', hide_index=True)
    else:
        st.warning("No hay datos que coincidan con los filtros seleccionados para este departamento.")
