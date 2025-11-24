import streamlit as st
from functions.theme import apply_theme
import time
import os

# Assuming your function is in this path
from functions.fnd_model import predict_fnd

# ======================================================================================
# PAGE CONFIGURATION
# ======================================================================================
st.set_page_config(
    page_title="Tweet Body Classifier | FND Premium",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ======================================================================================
# UI & MAIN APPLICATION
# ======================================================================================
def tweet_body_classifier_page():
    apply_theme()
    
    # Add mesh background and grid overlay for consistent theme
    st.markdown("""
    <div class="mesh-bg"></div>
    <div class="grid-overlay"></div>
    """, unsafe_allow_html=True)
    
    # --- Initialize session state for this page ---
    if 'tbc_result' not in st.session_state:
        st.session_state.tbc_result = None

    # --- THEME CSS FROM THE IMAGE CLASSIFIER ---
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800;900&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700;800;900&display=swap');

/* Reset and base styles */
html, body {
    margin: 0;
    padding: 0;
    font-family: 'Inter', sans-serif;
    color: #E2E8F0;
    -webkit-font-smoothing: antialiased;
    overflow-x: hidden;
}

/* Dark background */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #000000 0%, #0F0F1F 100%);
    min-height: 100vh;
}

/* Hide Streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Main content wrapper */
.main-detector-wrapper {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    position: relative;
    z-index: 1;
}

/* Hero section */
.hero-container {
    padding-top: 2rem;
    position: relative;
    text-align: center;
}

/* Title container */
.title-container {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 2rem;
    margin-bottom: 2rem;
    flex-wrap: wrap;
    opacity: 0;
    animation: titleReveal 1.2s cubic-bezier(0.25, 0.46, 0.45, 0.94) 0.5s forwards;
}

/* Custom Icon Styling */
.custom-icon {
    width: 70px;
    height: 70px;
    filter: drop-shadow(0 0 20px rgba(29, 161, 242, 0.5));
}

/* App title */
.app-title {
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    font-weight: 900;
    line-height: 1.1;
    letter-spacing: -2px;
}

@keyframes titleReveal {
    0% {
        transform: translateY(30px) skewY(-5deg);
        opacity: 0;
        filter: blur(10px);
    }
    100% {
        transform: translateY(0) skewY(0);
        opacity: 1;
        filter: blur(0);
    }
}

/* Animated section */
.animated-section {
    opacity: 0;
    animation: fadeInUp 0.8s ease-out forwards;
}

@keyframes fadeInUp {
    from {
        transform: translateY(20px);
        opacity: 0;
    }
    to {
        transform: translateY(0);
        opacity: 1;
    }
}

/* Enhanced Glassmorphism Container Style */
[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"] {
    background: rgba(15, 23, 42, 0.7); 
    backdrop-filter: blur(20px); 
    -webkit-backdrop-filter: blur(20px); 
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 28px; 
    padding: 2.5rem !important;
    box-shadow: 
        0 25px 60px rgba(0, 0, 0, 0.3),
        inset 0 1px 0 rgba(255, 255, 255, 0.1);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}

[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"]:hover {
    border-color: #667EEA;
    transform: translateY(-8px) scale(1.02);
    box-shadow: 
        0 30px 80px rgba(0, 0, 0, 0.4),
        0 0 40px rgba(102, 126, 234, 0.2),
        inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.container-title { 
    font-weight: 800; 
    font-size: 1.6rem; 
    color: white; 
    margin-bottom: 0.8rem; 
    background: linear-gradient(90deg, #667EEA, #D65AFA);
    background-clip: text; 
    -webkit-background-clip: text; 
    color: transparent;
    text-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
}

/* Text Area Styling */
div[data-testid="stTextArea"] > div {
    background-color: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 12px;
}
div[data-testid="stTextArea"] textarea {
    background-color: transparent !important;
    color: #E2E8F0;
}
div[data-testid="stTextArea"]:focus-within > div {
    border-color: #667EEA;
    box-shadow: 0 0 8px rgba(102, 126, 234, 0.5);
}

/* Number Input Styling */
div[data-testid="stNumberInput"] > div > div {
    background-color: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 12px;
    transition: all 0.3s ease;
    overflow: hidden; 
}
div[data-testid="stNumberInput"]:focus-within > div > div {
    border-color: #667EEA;
    box-shadow: 0 0 8px rgba(102, 126, 234, 0.5);
}
div[data-testid="stNumberInput"] input {
    background-color: transparent !important;
    color: #E2E8F0;
    border: none;
    padding-left: 12px;
}
div[data-testid="stNumberInput"] button {
    background-color: #1e293b;
    color: #E2E8F0;
    border: none;
    border-left: 1px solid rgba(255, 255, 255, 0.15);
    transition: background-color 0.3s ease;
}
div[data-testid="stNumberInput"] button:hover {
    background-color: #0891b2;
    color: #FFFFFF;
}

/* --- UPDATED BUTTON STYLING --- */
.stButton button {
    /* Changed gradient angle to 90deg for a horizontal effect */
    background: linear-gradient(90deg, #D65AFA 0%, #915AFB 100%);
    border: none;
    border-radius: 9999px; /* Pill shape */
    padding-top: 12px;
    padding-bottom: 12px;
    font-size: 1.1rem;
    box-shadow: 0 8px 25px rgba(145, 90, 251, 0.3);
    animation: pulse 2s infinite;
}

.stButton button:hover {
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 15px 40px rgba(145, 90, 251, 0.4);
    filter: brightness(1.1);
}

@keyframes pulse {
    0%, 100% { box-shadow: 0 8px 25px rgba(145, 90, 251, 0.3); }
    50% { box-shadow: 0 8px 35px rgba(145, 90, 251, 0.5); }
}

/* Result Display Styling */
.result-container {
    text-align: center; padding: 2.5rem 1.5rem; border-radius: 24px;
    margin-top: 1.5rem; transition: all 0.3s;
    border-width: 2px; border-style: solid;
}
.result-real { border-color: var(--img-real); }
.result-fake { border-color: var(--img-fake); }
.result-icon svg { width: 50px; height: 50px; }
.result-text { font-size: 1.8rem; font-weight: 700; margin-top: 1rem; letter-spacing: 0.5px; }
.result-text-real { color: var(--img-real); }
.result-text-fake { color: var(--img-fake); }

.home-button-container { text-align: center; margin-top: 3rem; }
</style>
""", unsafe_allow_html=True)

    # --- Title with Icon ---
    st.markdown('<div class="main-detector-wrapper">', unsafe_allow_html=True)
    st.markdown("""
        <div class="hero-container">
            <div class="title-container">
                <svg viewBox="0 0 24 24" fill="url(#gradient)" xmlns="http://www.w3.org/2000/svg" class="custom-icon">
                    <defs>
                        <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" style="stop-color:#667EEA;stop-opacity:1" />
                            <stop offset="100%" style="stop-color:#D65AFA;stop-opacity:1" />
                        </linearGradient>
                    </defs>
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6zM6 20V4h7v5h5v11H6z"/>
                </svg>
                <h1 class="app-title">Tweet Body Classifier</h1>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.divider()
    
    # --- Two-Column Layout with Animation ---
    st.markdown('<div class="animated-section" style="animation-delay: 0.3s;">', unsafe_allow_html=True)
    col1, col2 = st.columns([1.5, 1], gap="large")

    with col1:
        with st.container(border=True):
            st.markdown('<p class="container-title">Input Data</p>', unsafe_allow_html=True)
            tweet = st.text_area("Enter Tweet Body", height=150, key="tbc_tweet_input", label_visibility="collapsed")
            
            # st.markdown('<p class="container-title" style="margin-top: 2rem;">Other Input Features</p>', unsafe_allow_html=True)
            # param_col1, param_col2 = st.columns(2)
            # with param_col1:
            #     exclusivity = st.number_input("Exclusivity", step=1, min_value=0, max_value=1, key="tbc_exclusivity")
            #     bot_score = st.number_input("Bot Score", step=1e-5, format="%.5f", key="tbc_bot_score")
            # with param_col2:
            #     cred_score = st.number_input("Credibility Score", step=1e-6, format="%.6f", key="tbc_cred_score")
            #     label_score = st.number_input("5 Label Score", step=1, min_value=0, max_value=4, key="tbc_label_score")
            exclusivity=0
            bot_score=0.5
            cred_score=0.5
            label_score=2
            
    with col2:
        with st.container(border=True):
            st.markdown('<p class="container-title">🔍 Analysis & Result</p>', unsafe_allow_html=True)
            st.write("Click the button below to classify the tweet's authenticity based on the provided data.")
            st.write("")
            
            if st.button("🚀 Classify Tweet", type="primary", use_container_width=True):
                if tweet:
                    with st.status("🔬 Running classification model...", expanded=True) as status:
                        status.update(label="🧠 Analyzing linguistic patterns...", state="running")
                        time.sleep(0.8)
                        status.update(label="📊 Cross-referencing features...", state="running")
                        st.session_state.tbc_result = predict_fnd(tweet, exclusivity, bot_score, cred_score, label_score)
                        time.sleep(0.5)
                        status.update(label="✅ Classification complete!", state="complete")
                else:
                    st.error("⚠️ Please enter a tweet to classify.", icon="🚨")

            # --- Display Results ---
            if st.session_state.tbc_result is not None:
                if st.session_state.tbc_result == 0: # Assuming 0 is REAL
                    st.markdown("""
                    <div class="result-container result-real">
                        <div class="result-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--img-real)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                                <polyline points="22 4 12 14.01 9 11.01"></polyline>
                            </svg>
                        </div>
                        <p class="result-text result-text-real">✅ Authentic Tweet</p>
                        <p style="color: var(--p-text); margin-top: 1rem; font-size: 1rem; opacity: 0.8;">The content appears to be authentic.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else: # Assuming 1 is FAKE
                    st.markdown("""
                    <div class="result-container result-fake">
                        <div class="result-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--img-fake)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                                <circle cx="12" cy="12" r="10"></circle>
                                <line x1="15" y1="9" x2="9" y2="15"></line>
                                <line x1="9" y1="9" x2="15" y2="15"></line>
                            </svg>
                        </div>
                        <p class="result-text result-text-fake">⚠️ Fake or Misleading</p>
                        <p style="color: var(--p-text); margin-top: 1rem; font-size: 1rem; opacity: 0.8;">This content shows signs of being fake news.</p>
                    </div>
                    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # --- Back to Home Button ---
    st.markdown('<div class="home-button-container animated-section" style="animation-delay: 0.7s;">', unsafe_allow_html=True)
    _, btn_col, _ = st.columns([1, 2, 1])
    with btn_col:
        # We apply the same styling by default, but you could create a secondary class if needed
        if st.button("🏠 Back to Detector", use_container_width=True):
            st.session_state.tbc_result = None
            # Clear other session state keys if needed
            st.switch_page("pages/detector.py")
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    tweet_body_classifier_page()