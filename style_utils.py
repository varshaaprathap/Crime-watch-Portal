import streamlit as st

def apply_custom_style():
    """
    WHAT: Injects advanced CSS to create a 'High-End' Command Center aesthetic.
    WHY: Improves visual hierarchy, professional feel, and readability.
    """
    st.markdown("""
    <style>
        /* 1. Modern Professional Font & Background */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        
        .stApp {
            background-color: #f8fafc; /* Light slate background */
        }

        /* 2. Enhanced Typography */
        html, body, [class*="st-"], .main, .stApp, p, div, label, span, button {
            font-family: 'Inter', sans-serif !important;
            color: #1e293b;
        }

        h1 {
            color: #0f172a;
            font-weight: 800 !important;
            letter-spacing: -0.05em;
            margin-bottom: 0.5rem !important;
        }

        h2, h3 {
            color: #1e3a8a !important; /* Professional Navy Blue */
            font-weight: 700 !important;
        }

        /* 3. High-End Card Styling */
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            padding: 20px !important;
            border-radius: 12px !important;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }

        /* 4. Custom Button Styling */
        .stButton>button {
            width: 100%;
            border-radius: 8px !important;
            background-color: #1e3a8a !important;
            color: white !important;
            font-weight: 600 !important;
            border: none !important;
            transition: all 0.3s ease;
        }

        .stButton>button:hover {
            background-color: #1d4ed8 !important;
            transform: translateY(-1px);
            box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1);
        }

        /* 5. Clean Sidebar */
        [data-testid="stSidebar"] {
            background-color: #0f172a !important; /* Dark Mode Sidebar */
        }
        
        [data-testid="stSidebar"] * {
            color: #f1f5f9 !important;
        }

        /* 6. Tabs Styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 24px;
            background-color: transparent;
        }

        .stTabs [data-baseweb="tab"] {
            height: 50px;
            background-color: #ffffff;
            border-radius: 8px 8px 0 0;
            padding: 0 20px;
            font-weight: 600;
        }
        
        /* 7. Dataframe Rounding */
        .stDataFrame, .stTable {
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #e2e8f0;
        }
    </style>
    """, unsafe_allow_html=True)

def format_metric_container():
    """Adds a visual border around groups of metrics."""
    st.markdown('<div style="margin-top: 2rem;"></div>', unsafe_allow_html=True)