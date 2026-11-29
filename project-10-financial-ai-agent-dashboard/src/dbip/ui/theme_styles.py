# pyrefly: ignore [missing-import]
import streamlit as st

def apply_custom_theme():
    """
    DBIP Ultra-Premium Glassmorphism & Clean Typography CSS Theme.
    Fixes empty markdown container borders and ensures flawless glassmorphism cards.
    """
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

        html, body, [class*="css"], .stApp {
            font-family: 'Outfit', 'Inter', sans-serif !important;
            background: radial-gradient(circle at 10% 20%, rgba(0, 230, 118, 0.05) 0%, transparent 40%),
                        radial-gradient(circle at 90% 80%, rgba(0, 176, 255, 0.05) 0%, transparent 40%),
                        #080c14 !important;
            color: #e2e8f0 !important;
        }

        /* RESET MARKDOWN CONTAINER BORDERS & BACKGROUNDS (Fixes Empty Boxes) */
        div.stMarkdown, div.stMarkdown > div {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
        }

        /* 💎 DIRECT CLASS GLASSMORPHISM CARDS ONLY */
        .glass-card {
            background: rgba(18, 24, 38, 0.75) !important;
            backdrop-filter: blur(20px) saturate(190%) !important;
            -webkit-backdrop-filter: blur(20px) saturate(190%) !important;
            border: 1px solid rgba(0, 230, 118, 0.3) !important;
            border-radius: 16px !important;
            padding: 20px !important;
            box-shadow: 0 16px 40px 0 rgba(0, 0, 0, 0.6), inset 0 1px 1px 0 rgba(255, 255, 255, 0.15) !important;
            transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;
            margin-bottom: 16px !important;
        }

        .glass-card:hover {
            transform: translateY(-4px) scale(1.005) !important;
            border-color: #00e676 !important;
            box-shadow: 0 24px 48px -10px rgba(0, 230, 118, 0.35), inset 0 1px 1px 0 rgba(255, 255, 255, 0.25) !important;
        }

        /* Streamlit Native Metric Cards Only */
        [data-testid="stMetric"] {
            background: rgba(18, 24, 38, 0.7) !important;
            backdrop-filter: blur(16px) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 16px !important;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.5) !important;
            padding: 14px 18px !important;
            transition: all 0.3s ease !important;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-3px) !important;
            border-color: rgba(0, 230, 118, 0.5) !important;
            box-shadow: 0 18px 36px rgba(0, 230, 118, 0.3) !important;
        }

        /* 🟢 NEON BADGES & TEXT GLOWS */
        .authority-badge {
            background: linear-gradient(135deg, #00e676, #00b0ff);
            border-radius: 50%;
            padding: 3px;
            box-shadow: 0 0 20px rgba(0, 230, 118, 0.6);
            display: inline-block;
        }
        
        .authority-inner {
            background: #0d121d;
            border-radius: 50%;
            width: 44px;
            height: 44px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 18px;
            color: #00e676;
        }

        .metric-title {
            color: #94a3b8;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.8px;
        }

        .metric-value {
            color: #ffffff;
            font-size: 24px;
            font-weight: 800;
            text-shadow: 0 2px 10px rgba(0,0,0,0.5);
        }

        .metric-change-green {
            color: #00e676;
            font-weight: 700;
            font-size: 13px;
            text-shadow: 0 0 10px rgba(0, 230, 118, 0.4);
        }

        .metric-change-red {
            color: #ff1744;
            font-weight: 700;
            font-size: 13px;
            text-shadow: 0 0 10px rgba(255, 23, 68, 0.4);
        }

        /* 🔘 BUTTON STYLES & NEON SHADOWS */
        button[kind="primary"], div.stButton > button {
            background: linear-gradient(135deg, #00e676 0%, #00b0ff 100%) !important;
            color: #000000 !important;
            font-weight: 800 !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 12px 28px !important;
            box-shadow: 0 8px 25px rgba(0, 230, 118, 0.4) !important;
            transition: all 0.3s ease !important;
        }

        button[kind="primary"]:hover, div.stButton > button:hover {
            transform: translateY(-2px) scale(1.02) !important;
            box-shadow: 0 12px 35px rgba(0, 230, 118, 0.6) !important;
        }

        /* 📜 SIDEBAR GLASSMORPHISM STYLES */
        section[data-testid="stSidebar"] {
            background: rgba(11, 15, 25, 0.95) !important;
            backdrop-filter: blur(25px) !important;
            border-right: 1px solid rgba(0, 230, 118, 0.2) !important;
        }

        /* HORIZONTAL DIVIDER FIX */
        hr {
            border: none !important;
            border-top: 1px solid rgba(255, 255, 255, 0.08) !important;
            margin: 18px 0 !important;
        }

        /* Hide Streamlit Header & Footer Padding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)