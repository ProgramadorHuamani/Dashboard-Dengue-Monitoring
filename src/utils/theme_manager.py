import streamlit as st

def get_theme_css(theme_mode):
    """Generates complete theme-specific CSS styling, including hover effects, FontAwesome pseudo-elements, and transitions."""
    
    font_awesome_cdn = '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">'
    
    # CSS shared by both themes (transitions, hover animations, font imports, and icon injections)
    common_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    /* Transitions & Smooth Rendering */
    * {
        transition: background-color 0.3s ease, border-color 0.3s ease, color 0.3s ease, transform 0.2s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s ease;
    }

    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        font-family: 'Outfit', sans-serif;
    }

    /* Tab Layout & Injected Icons (No Emojis!) */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        padding: 10px;
        border-radius: 16px;
        margin-bottom: 20px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 12px;
        font-weight: 600;
        font-size: 1rem;
        border: none;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(59, 130, 246, 0.08);
        transform: translateY(-1px);
    }

    .stTabs [aria-selected="true"] {
        color: white !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.2);
    }

    /* Tab Icon Pseudo-elements using FontAwesome Unicode glyphs */
    .stTabs [data-baseweb="tab"]:nth-child(1)::before {
        font-family: "Font Awesome 6 Free";
        font-weight: 900;
        content: "\\f3c5  "; /* map-marker-alt */
        margin-right: 8px;
    }
    .stTabs [data-baseweb="tab"]:nth-child(2)::before {
        font-family: "Font Awesome 6 Free";
        font-weight: 900;
        content: "\\e4e6  "; /* chart-line */
        margin-right: 8px;
    }
    .stTabs [data-baseweb="tab"]:nth-child(3)::before {
        font-family: "Font Awesome 6 Free";
        font-weight: 900;
        content: "\\f080  "; /* chart-bar */
        margin-right: 8px;
    }
    .stTabs [data-baseweb="tab"]:nth-child(4)::before {
        font-family: "Font Awesome 6 Free";
        font-weight: 900;
        content: "\\f1ea  "; /* newspaper */
        margin-right: 8px;
    }
    .stTabs [data-baseweb="tab"]:nth-child(5)::before {
        font-family: "Font Awesome 6 Free";
        font-weight: 900;
        content: "\\f012  "; /* signal */
        margin-right: 8px;
    }

    /* Modern Glassmorphic Cards */
    .kpi-card {
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
    }

    .kpi-card:hover {
        transform: translateY(-4px) scale(1.01);
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
    }

    .kpi-title {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        transition: color 0.3s ease;
    }
    
    .kpi-card:hover .kpi-title {
        color: #3B82F6 !important;
    }

    .kpi-value {
        font-size: 2.5rem;
        font-weight: 800;
        margin-top: 5px;
        margin-bottom: 5px;
        letter-spacing: -0.02em;
    }

    .kpi-trend {
        font-size: 0.85rem;
        font-weight: 600;
    }

    /* Titles, Subtitles, and Interactive Hover Effects */
    h1.main-title {
        font-size: 2.85rem;
        font-weight: 800;
        margin-bottom: 3px;
        letter-spacing: -0.03em;
        cursor: default;
    }
    
    h1.main-title:hover {
        background: linear-gradient(135deg, #F59E0B, #C084FC) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        transform: scale(1.005);
    }

    .sub-title {
        font-size: 1.1rem;
        margin-bottom: 25px;
        cursor: default;
    }
    
    .sub-title:hover {
        color: #60A5FA !important;
    }

    /* News Cards */
    .news-card {
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.02);
    }

    .news-card:hover {
        transform: translateX(4px);
    }

    .news-card-neg { border-left: 6px solid #EF4444; }
    .news-card-pos { border-left: 6px solid #10B981; }
    .news-card-neu { border-left: 6px solid #6B7280; }

    .news-tag {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
        margin-bottom: 8px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .tag-neg { background-color: rgba(239, 68, 68, 0.15); color: #F87171; }
    .tag-pos { background-color: rgba(16, 185, 129, 0.15); color: #34D399; }
    .tag-neu { background-color: rgba(107, 114, 128, 0.15); color: #9CA3AF; }

    .news-title {
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 6px;
    }

    .news-meta {
        font-size: 0.8rem;
    }

    /* Real-time Indicator Pulse */
    .status-indicator {
        height: 10px;
        width: 10px;
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
    }

    .pulse {
        animation: pulse-animation 1.5s infinite;
    }

    @keyframes pulse-animation {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.6); }
        70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    
    /* Scrollbars customization */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: transparent;
    }
    ::-webkit-scrollbar-thumb {
        border-radius: 4px;
    }
    </style>
    """
    
    # Theme-specific details
    if theme_mode == "dark":
        # DARK MODE STYLE
        theme_css = """
        <style>
        /* Base Colors */
        html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #0A0D16;
            color: #E2E8F0;
        }

        [data-testid="stSidebar"] {
            background-color: #0E121E;
            border-right: 1px solid #1A2135;
        }
        
        [data-testid="stSidebar"] .stMarkdown h1, [data-testid="stSidebar"] .stMarkdown h2, [data-testid="stSidebar"] .stMarkdown h3 {
            color: #60A5FA;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #0E121E;
            border: 1px solid #1A2135;
        }

        .stTabs [data-baseweb="tab"] {
            color: #8892B0;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #1E40AF, #3B82F6) !important;
        }

        /* Cards */
        .kpi-card {
            background: rgba(14, 18, 30, 0.7);
            border: 1px solid #1B2135;
        }

        .kpi-card:hover {
            border-color: #3B82F6;
        }

        .kpi-title {
            color: #8892B0;
        }

        .kpi-value {
            color: #FFFFFF;
        }

        /* Titles */
        h1.main-title {
            background: linear-gradient(135deg, #3B82F6, #A78BFA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .sub-title {
            color: #8892B0;
        }

        /* News Cards */
        .news-card {
            background: rgba(22, 28, 45, 0.4);
            border-top: 1px solid #1B2135;
            border-right: 1px solid #1B2135;
            border-bottom: 1px solid #1B2135;
        }
        
        .news-card:hover {
            background: rgba(22, 28, 45, 0.6);
            border-color: #3B82F6;
        }

        .news-title {
            color: #F1F5F9;
        }

        .news-meta {
            color: #64748B;
        }

        .status-indicator {
            background-color: #10B981;
            box-shadow: 0 0 8px #10B981;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #232D48;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #3B82F6;
        }
        </style>
        """
    else:
        # LIGHT MODE STYLE
        theme_css = """
        <style>
        /* Base Colors */
        html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #F4F6F9;
            color: #1E293B;
        }

        [data-testid="stSidebar"] {
            background-color: #E2E8F0;
            border-right: 1px solid #CBD5E1;
        }
        
        [data-testid="stSidebar"] .stMarkdown h1, [data-testid="stSidebar"] .stMarkdown h2, [data-testid="stSidebar"] .stMarkdown h3 {
            color: #1E3A8A;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #E2E8F0;
            border: 1px solid #CBD5E1;
        }

        .stTabs [data-baseweb="tab"] {
            color: #475569;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #2563EB, #1D4ED8) !important;
        }

        /* Cards */
        .kpi-card {
            background: rgba(255, 255, 255, 0.95);
            border: 1px solid #E2E8F0;
        }

        .kpi-card:hover {
            border-color: #2563EB;
        }

        .kpi-title {
            color: #475569;
        }

        .kpi-value {
            color: #0F172A;
        }

        /* Titles */
        h1.main-title {
            background: linear-gradient(135deg, #1D4ED8, #7C3AED);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .sub-title {
            color: #475569;
        }

        /* News Cards */
        .news-card {
            background: rgba(255, 255, 255, 0.9);
            border-top: 1px solid #E2E8F0;
            border-right: 1px solid #E2E8F0;
            border-bottom: 1px solid #E2E8F0;
        }
        
        .news-card:hover {
            background: #FFFFFF;
            border-color: #2563EB;
        }

        .news-title {
            color: #0F172A;
        }

        .news-meta {
            color: #64748B;
        }

        .status-indicator {
            background-color: #059669;
            box-shadow: 0 0 8px #059669;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #CBD5E1;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #2563EB;
        }
        </style>
        """
        
    st.markdown(font_awesome_cdn + common_css + theme_css, unsafe_allow_html=True)
