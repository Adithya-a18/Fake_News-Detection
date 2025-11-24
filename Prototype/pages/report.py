import streamlit as st
from functions.theme import apply_theme
from PIL import Image
from functions.image_model import predict_image
from functions.fnd_model import predict_fnd
from functions.url_model import predict_url
import io
import os
import re
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import time

# ======================================================================================
# HELPER FUNCTIONS
# ======================================================================================

# ======================================================================================
# PAGE CONFIGURATION
# ======================================================================================
st.set_page_config(
    page_title="Analysis Report",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="📊"
)

# ======================================================================================
# HELPER FUNCTIONS
# ======================================================================================
def get_verdict_and_color(score):
    """Determines the verdict and color based on a 0-10 score."""
    if score < 4:
        return "High Risk", "#ef4444", "🔴"
    elif score < 7:
        return "Moderate Risk", "#f59e0b", "🟡"
    else:
        return "Low Risk", "#10b981", "🟢"

def calculate_final_score(fnd_report, url_report, image_report):
    """Calculates a final credibility score out of 10."""
    score = 10.0
    if fnd_report == 1: score -= 4.0
    if url_report == 1: score -= 3.0
    if image_report == 1: score -= 3.0
    return max(0.0, score)

def create_gauge_chart(score):
    """Creates an animated gauge chart for the credibility score."""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Credibility Score"},
        delta = {'reference': 5},
        gauge = {
            'axis': {'range': [None, 10]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 4], 'color': "#ef4444"},
                {'range': [4, 7], 'color': "#f59e0b"},
                {'range': [7, 10], 'color': "#10b981"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 5
            }
        }
    ))
    
    fig.update_layout(
        font={'color': "white", 'family': "Arial"},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=300
    )
    
    return fig

def create_risk_breakdown_chart(fnd_report, url_report, image_report):
    """Creates a radar chart for risk breakdown."""
    categories = ['Text Analysis', 'URL Scan', 'Image Scan']
    values = [fnd_report, url_report, image_report]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Risk Level',
        line_color='#00d4ff',
        fillcolor='rgba(0, 212, 255, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )),
        showlegend=True,
        font={'color': "white"},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=300
    )
    
    return fig

def create_confidence_bar_chart(fnd_report, url_report, image_report):
    """Creates a confidence bar chart."""
    categories = ['Text Analysis', 'URL Scan', 'Image Scan']
    confidence_scores = [
        85 if fnd_report == 0 else 15,
        90 if url_report == 0 else 10,
        80 if image_report == 0 else 20
    ]
    
    colors = ['#10b981' if score > 50 else '#ef4444' for score in confidence_scores]
    
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=confidence_scores,
            marker_color=colors,
            text=[f"{score}%" for score in confidence_scores],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Analysis Confidence Levels",
        xaxis_title="Analysis Type",
        yaxis_title="Confidence (%)",
        font={'color': "white"},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=300
    )
    
    return fig

# ======================================================================================
# UI & MAIN APPLICATION
# ======================================================================================
def report_page():
    apply_theme()
    
    # Add mesh background and grid overlay for consistent theme
    st.markdown("""
    <div class="mesh-bg"></div>
    <div class="grid-overlay"></div>
    """, unsafe_allow_html=True)
    # --- Enhanced Custom CSS for the Glassmorphism theme ---
    st.markdown("""
    <div class="background-aurora">
        <div class="glow glow1"></div>
        <div class="glow glow2"></div>
        <div class="glow glow3"></div>
    </div>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
        
        :root {
            --bg-color: #0a0a0f;
            --glow-1: #00d4ff;
            --glow-2: #7c3aed;
            --glow-3: #f59e0b;
            --text-color: #e2e8f0;
            --heading-color: #ffffff;
            --glass-bg: rgba(15, 23, 42, 0.7);
            --glass-border: rgba(255, 255, 255, 0.15);
            --real-color: #10b981;
            --fake-color: #ef4444;
            --warning-color: #f59e0b;
            --success-color: #10b981;
        }

        body { 
            font-family: 'Space Grotesk', sans-serif; 
            background-color: var(--bg-color);
            background-image: 
                radial-gradient(circle at 20% 20%, rgba(0, 212, 255, 0.15) 0%, transparent 50%), 
                radial-gradient(circle at 80% 80%, rgba(124, 58, 237, 0.15) 0%, transparent 50%),
                radial-gradient(circle at 50% 50%, rgba(245, 158, 11, 0.1) 0%, transparent 50%);
        }
        
        [data-testid="stAppViewContainer"] > .main {
            background-color: transparent;
        }

        /* --- Advanced Animated Aurora Background --- */
        .background-aurora {
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            overflow: hidden; z-index: -1;
        }
        .glow {
            position: absolute; border-radius: 50%; filter: blur(150px); opacity: 0.6;
            animation-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
        }
        .glow1 {
            top: -60%; left: -60%; width: 140vw; height: 140vw;
            background: linear-gradient(45deg, var(--glow-1), var(--glow-2));
            animation: move1 20s ease-in-out infinite alternate;
        }
        .glow2 {
            bottom: -60%; right: -60%; width: 120vw; height: 120vw;
            background: linear-gradient(45deg, var(--glow-2), var(--glow-3));
            animation: move2 25s ease-in-out infinite alternate;
        }
        .glow3 {
            top: 20%; right: -30%; width: 80vw; height: 80vw;
            background: linear-gradient(45deg, var(--glow-3), var(--glow-1));
            animation: move3 30s ease-in-out infinite alternate;
        }
        @keyframes move1 {
            0% { transform: translate(0, 0) rotate(0deg) scale(1); }
            50% { transform: translate(30vw, 20vh) rotate(180deg) scale(1.1); }
            100% { transform: translate(20vw, 40vh) rotate(360deg) scale(1); }
        }
        @keyframes move2 {
            0% { transform: translate(0, 0) rotate(0deg) scale(1); }
            50% { transform: translate(-25vw, -20vh) rotate(-180deg) scale(1.1); }
            100% { transform: translate(-40vw, -30vh) rotate(-360deg) scale(1); }
        }
        @keyframes move3 {
            0% { transform: translate(0, 0) rotate(0deg) scale(1); }
            50% { transform: translate(-20vw, 30vh) rotate(90deg) scale(1.2); }
            100% { transform: translate(-40vw, 10vh) rotate(180deg) scale(1); }
        }

        [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stSidebar"] { display: none; }

        /* --- Enhanced Page Load Animations --- */
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(30px) scale(0.95); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes slideInLeft {
            from { opacity: 0; transform: translateX(-50px); }
            to { opacity: 1; transform: translateX(0); }
        }
        @keyframes slideInRight {
            from { opacity: 0; transform: translateX(50px); }
            to { opacity: 1; transform: translateX(0); }
        }
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        @keyframes bounce {
            0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
            40% { transform: translateY(-10px); }
            60% { transform: translateY(-5px); }
        }

        .title-container { 
            text-align: center; 
            padding: 2rem 0 1rem 0; 
            animation: fadeInUp 1s ease-out forwards;
        }
        .app-title {
            font-size: 3.2rem; 
            font-weight: 900; 
            color: var(--heading-color);
            background: linear-gradient(135deg, var(--glow-1) 0%, var(--glow-2) 50%, var(--glow-3) 100%);
            background-clip: text; 
            -webkit-background-clip: text; 
            color: transparent;
            text-shadow: 0 0 30px rgba(0, 212, 255, 0.3);
            letter-spacing: -1px;
            animation: pulse 3s ease-in-out infinite;
        }

        /* --- Enhanced Glassmorphism Container Style --- */
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"] {
            background: var(--glass-bg); 
            backdrop-filter: blur(20px); 
            -webkit-backdrop-filter: blur(20px); 
            border: 1px solid var(--glass-border);
            border-radius: 28px; 
            padding: 2.5rem !important;
            box-shadow: 
                0 25px 60px rgba(0, 0, 0, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
            position: relative;
            overflow: hidden;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"]:hover {
            border-color: var(--glow-1);
            transform: translateY(-8px) scale(1.02);
            box-shadow: 
                0 30px 80px rgba(0, 0, 0, 0.4),
                0 0 40px rgba(0, 212, 255, 0.2),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
        }
        
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.05), transparent);
            transition: 0.6s;
            animation: shimmer 8s infinite;
        }
        
        @keyframes shimmer {
            0% { left: -100%; }
            100% { left: 100%; }
        }
        
        .section-title { 
            font-weight: 700; 
            font-size: 1.4rem; 
            color: var(--heading-color); 
            margin-bottom: 2rem; 
            background: linear-gradient(90deg, var(--glow-1), var(--heading-color));
            background-clip: text; 
            -webkit-background-clip: text; 
            color: transparent;
            text-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
        }
        
        /* --- Enhanced Tweet Header --- */
        .tweet-header { 
            display: flex; 
            align-items: center; 
            margin-bottom: 1.5rem; 
            padding: 1rem;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .tweet-avatar { 
            width: 55px; 
            height: 55px; 
            border-radius: 50%; 
            border: 2px solid var(--glow-1);
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
        }
        .tweet-userinfo { margin-left: 20px; }
        .tweet-user { 
            font-size: 1.2rem; 
            font-weight: 700; 
            color: var(--heading-color); 
            margin: 0; 
            background: linear-gradient(90deg, var(--glow-1), var(--heading-color));
            background-clip: text; 
            -webkit-background-clip: text; 
            color: transparent;
        }
        .tweet-username { 
            font-size: 1rem; 
            color: var(--text-color); 
            margin: 0; 
            opacity: 0.8;
        }

        /* --- Enhanced Score Display --- */
        .score-gauge { 
            text-align: center; 
            animation: bounce 0.8s ease-out;
        }
        .score-value { 
            font-size: 5rem; 
            font-weight: 900; 
            transition: all 0.3s ease; 
            text-shadow: 0 0 30px rgba(255, 255, 255, 0.3);
            animation: pulse 2s ease-in-out infinite;
        }
        .score-label { 
            font-size: 1.3rem; 
            color: var(--text-color); 
            margin-top: -1rem; 
            opacity: 0.9; 
            font-weight: 500;
        }
        
        /* --- Enhanced Verdict Box --- */
        .verdict-box { 
            text-align: center; 
            padding: 2rem; 
            border-radius: 20px; 
            margin-top: 2rem; 
            box-shadow: 
                0 15px 40px rgba(0, 0, 0, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.2); 
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }
        .verdict-box:hover { 
            transform: translateY(-5px) scale(1.02); 
            box-shadow: 
                0 20px 50px rgba(0, 0, 0, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.3); 
        }
        .verdict-text { 
            font-weight: 800; 
            color: white; 
            font-size: 1.4rem; 
            letter-spacing: 1px; 
            text-shadow: 0 0 20px rgba(255, 255, 255, 0.3);
        }

        /* --- Enhanced Metric Styling --- */
        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.08);
            border-radius: 20px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
        }
        
        [data-testid="stMetric"]:hover {
            transform: translateY(-5px) scale(1.02);
            box-shadow: 
                0 10px 30px rgba(0, 0, 0, 0.2),
                0 0 20px rgba(0, 212, 255, 0.1);
            background: rgba(255, 255, 255, 0.12);
            border-color: var(--glow-1);
        }

        .home-button-container { 
            text-align: center; 
            margin-top: 4rem; 
            animation: fadeInUp 1.2s ease-out 0.8s forwards;
            opacity: 0;
        }
        
        /* --- Enhanced Button Styling --- */
        .stButton button {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 600;
            border-radius: 16px;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }
        
        .stButton button[kind="primary"] {
            background: linear-gradient(135deg, var(--glow-1) 0%, var(--glow-2) 100%);
            border: none;
            box-shadow: 
                0 8px 25px rgba(0, 212, 255, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
            animation: pulse 2s infinite;
        }
        
        .stButton button[kind="primary"]:hover {
            transform: translateY(-3px) scale(1.05);
            box-shadow: 
                0 15px 40px rgba(0, 212, 255, 0.4),
                0 0 30px rgba(124, 58, 237, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.3);
            filter: brightness(1.1);
        }
        
        .stButton button[kind="primary"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.6s ease;
        }
        
        .stButton button[kind="primary"]:hover::before {
            left: 100%;
        }

        /* --- Chart Container Styling --- */
        .chart-container {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            padding: 1.5rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
        }
        
        .chart-container:hover {
            border-color: var(--glow-1);
            box-shadow: 0 0 30px rgba(0, 212, 255, 0.1);
        }

    </style>
    """, unsafe_allow_html=True)

    # --- Title ---
    st.markdown('<div class="title-container"><h1 class="app-title">Analysis Report</h1></div>', unsafe_allow_html=True)
    st.divider()

    # --- Check for report data ---
    if 'fnd_report' not in st.session_state:
        st.warning("No report data found. Please run an analysis from the detector page first.")
        if st.button("Go to Detector"):
            st.switch_page("pages/detector.py")
        st.stop()

    # --- Load Data from Session State ---
    fnd_report = st.session_state.fnd_report
    url_report = st.session_state.url_report
    image_report = st.session_state.image_report
    tweet_text = st.session_state.tweet_text
    image_bytes = st.session_state.image_bytes
    semantics_report = st.session_state.get('semantics_report', None) # Use .get for safety

    # --- Background fallbacks & flags ---
    fnd_computed_bg = False
    url_computed_bg = False
    image_computed_bg = False

    # Text fallback
    if fnd_report is None and tweet_text:
        try:
            exclusivity = st.session_state.get('exclusivity_input', 0)
            bot_score = st.session_state.get('bot_score_input', 0.0)
            cred_score = st.session_state.get('cred_score_input', 0.0)
            label_score = st.session_state.get('label_score_input', 0)
            pred = predict_fnd(tweet_text, exclusivity, bot_score, cred_score, label_score)
            fnd_val = int(pred[0]) if hasattr(pred, '__len__') else int(pred)
            fnd_report = fnd_val
            st.session_state.fnd_report = fnd_val
            fnd_computed_bg = True
        except Exception as e:
            print(f"Text classification fallback failed: {e}")

    # URL fallback
    if url_report is None:
        try:
            def fetch_url_from_text(text):
                url_pattern = r'(https?://[^\s]+)'
                urls = re.findall(url_pattern, text or '')
                return urls[0] if urls else None
            url_found = st.session_state.get('url_found') or fetch_url_from_text(tweet_text)
            if url_found:
                url_features, url_pred = predict_url(url_found)
                url_val = int(url_pred[0]) if hasattr(url_pred, '__len__') else int(url_pred)
                url_report = url_val
                st.session_state.url_report = url_val
                st.session_state.url_found = url_found
                url_computed_bg = True
            else:
                url_report = 0
                st.session_state.url_report = 0
        except Exception as e:
            print(f"URL classification fallback failed: {e}")

    # Image fallback
    if image_report is None and image_bytes:
        try:
            img = Image.open(io.BytesIO(image_bytes))
            image_report = predict_image(img)
            st.session_state.image_report = image_report
            image_computed_bg = True
        except Exception as e:
            print(f"Image classification fallback failed: {e}")

    # --- Calculate Score ---
    final_score = calculate_final_score(fnd_report, url_report, image_report)
    verdict, color, emoji = get_verdict_and_color(final_score)

    # --- Main Report Layout ---
    col1, col2 = st.columns([1.5, 1], gap="large")

    with col1:
        with st.container(border=True):
            st.markdown('<p class="section-title">📝 Analyzed Content</p>', unsafe_allow_html=True)
            st.markdown('<div class="tweet-header"><img src="https://i.vgy.me/ghcFZ5.png" class="tweet-avatar" alt="Avatar"><div class="tweet-userinfo"><p class="tweet-user">TweetBot</p><p class="tweet-username">@iambot • Now</p></div></div>', unsafe_allow_html=True)
            st.text_area("Tweet Text", value=tweet_text, height=150, disabled=True)
            if image_bytes:
                st.image(Image.open(io.BytesIO(image_bytes)), caption="Analyzed Image")

    with col2:
        with st.container(border=True):
            st.markdown('<p class="section-title">📊 Credibility Score</p>', unsafe_allow_html=True)
            
            st.markdown(f'<div class="score-gauge"><p class="score-value" style="color: {color};">{final_score:.1f}<span style="font-size: 2.5rem;">/10</span></p><p class="score-label">Overall Trust Rating</p></div>', unsafe_allow_html=True)
            
            st.markdown(f'<div class="verdict-box" style="background-color: {color};"><p class="verdict-text">{emoji} {verdict}</p></div>', unsafe_allow_html=True)

            st.divider()

            st.markdown('<p class="section-title">⚠️ Risk Factor Breakdown</p>', unsafe_allow_html=True)
            
            # Enhanced metrics with better styling
            def display_metric(label, report_val, icon):
                value = "High Risk" if report_val else "Low Risk"
                delta = "Risk Detected" if report_val else "No Risk"
                delta_color = "inverse" if report_val else "normal"
                st.metric(f"{icon} {label}", value, delta=delta, delta_color=delta_color)

            display_metric("Text Analysis", fnd_report, "📝")
            if fnd_computed_bg:
                st.caption("Computed in background")
            display_metric("URL Scan", url_report, "🔗")
            if url_computed_bg:
                st.caption("Computed in background")
            display_metric("Image Scan", image_report, "🖼️")
            if image_computed_bg:
                st.caption("Computed in background")

            if semantics_report:
                sem_type = semantics_report if isinstance(semantics_report, str) else 'N/A'
                st.info(f"**🧠 Semantic Classification:** {sem_type}")

    # Detailed Analysis section removed as requested

    # --- Additional Insights Section ---
    st.markdown("---")
    with st.container(border=True):
        st.markdown('<p class="section-title">💡 Analysis Insights</p>', unsafe_allow_html=True)
        
        insights_col1, insights_col2 = st.columns(2, gap="large")
        
        with insights_col1:
            st.markdown("### 🔍 What This Means")
            if final_score >= 7:
                st.success("✅ **High Credibility**: This content appears to be trustworthy with minimal risk indicators.")
            elif final_score >= 4:
                st.warning("⚠️ **Moderate Risk**: Some concerns detected. Exercise caution and verify information from additional sources.")
            else:
                st.error("🚨 **High Risk**: Multiple risk factors detected. This content is likely unreliable or potentially harmful.")
        
        with insights_col2:
            st.markdown("### 📋 Recommendations")
            recommendations = []
            if fnd_report == 1:
                recommendations.append("• Verify text content with fact-checking websites")
            if url_report == 1:
                recommendations.append("• Avoid clicking suspicious links")
            if image_report == 1:
                recommendations.append("• Check image authenticity using reverse image search")
            if semantics_report in ['misinformation', 'disinformation', 'spam']:
                recommendations.append("• Be cautious of content type: " + semantics_report)
            
            if not recommendations:
                recommendations.append("• Content appears safe - continue with normal verification practices")
            
            for rec in recommendations:
                st.markdown(rec)

    # --- Back to Home Button ---
    st.markdown('<div class="home-button-container">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🏠 Back to Detector", type="primary", use_container_width=True):
            # Clear all session state variables except authentication_status
            auth_status = st.session_state.get('authentication_status', None)
            st.session_state.clear()
            if auth_status is not None:
                st.session_state.authentication_status = auth_status
            st.switch_page("pages/detector.py")
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    report_page()