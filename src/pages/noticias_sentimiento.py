import streamlit as st
import pandas as pd
import plotly.express as px

def render_noticias_sentimiento(noticias_sentimiento, theme_mode):
    st.markdown('<h3 style="margin-top:0;"><i class="fa-solid fa-newspaper"></i> Análisis de Sentimiento de Noticias en Medios de Comunicación</h3>', unsafe_allow_html=True)
    st.write("Procesamiento de Lenguaje Natural (NLP) sobre noticias y artículos web para capturar la alarma social y percepción pública de la epidemia.")
    
    text_color = '#E2E8F0' if theme_mode == 'dark' else '#1E293B'
    grid_color = '#1E293B' if theme_mode == 'dark' else '#E2E8F0'
    
    nlp_col1, nlp_col2 = st.columns([1, 2])
    
    with nlp_col1:
        # Donut chart for sentiment proportions
        sent_counts = noticias_sentimiento['sentimiento'].value_counts().reset_index()
        sent_counts.columns = ['Sentimiento', 'Cantidad']
        
        fig_pie = px.pie(
            sent_counts,
            values='Cantidad',
            names='Sentimiento',
            hole=0.4,
            title='Percepción General de Medios',
            color='Sentimiento',
            color_discrete_map={
                'NEGATIVO': '#EF4444',
                'POSITIVO': '#10B981',
                'NEUTRO': '#6B7280'
            }
        )
        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=text_color),
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_pie, width='stretch')
        
        # Topic breakdown bar chart
        topic_counts = noticias_sentimiento['tema'].value_counts().reset_index()
        topic_counts.columns = ['Tema', 'Artículos']
        fig_topic = px.bar(
            topic_counts,
            x='Artículos',
            y='Tema',
            orientation='h',
            title='Ejes Temáticos del Debate Público',
            color='Tema',
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_topic.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=text_color),
            xaxis=dict(showgrid=True, gridcolor=grid_color),
            yaxis=dict(showgrid=False),
            showlegend=False,
            height=300
        )
        st.plotly_chart(fig_topic, width='stretch')
        
    with nlp_col2:
        st.markdown('<h4><i class="fa-solid fa-list-check"></i> Artículos Analizados por el Pipeline de NLP</h4>', unsafe_allow_html=True)
        st.write("Registros procesados mediante Spark NLP.")
        
        # Render news cards dynamically
        for idx, row in noticias_sentimiento.iterrows():
            sent = row['sentimiento']
            tag_class = "tag-neg" if sent == 'NEGATIVO' else ("tag-pos" if sent == 'POSITIVO' else "tag-neu")
            card_class = "news-card-neg" if sent == 'NEGATIVO' else ("news-card-pos" if sent == 'POSITIVO' else "news-card-neu")
            
            st.markdown(f"""
            <div class="news-card {card_class}">
                <span class="news-tag {tag_class}"><i class="fa-solid fa-circle-nodes"></i> {sent}</span>
                <span class="news-tag" style="background-color: rgba(96, 165, 250, 0.15); color: #60A5FA; margin-left: 8px;"><i class="fa-solid fa-tags"></i> {row['tema']}</span>
                <div class="news-title">{row['titulo']}</div>
                <div class="news-meta">Publicado el: {row['fecha']} | Fuente: RPP Noticias</div>
            </div>
            """, unsafe_allow_html=True)
pre_style = """
<style>
.news-title {
    font-weight: 700;
}
</style>
"""
st.markdown(pre_style, unsafe_allow_html=True)
