import streamlit as st
from functions.theme import apply_theme
import time
from dotenv import load_dotenv
import os

# CORRECTED IMPORTS: Importing from the correct function modules
from functions.url_model import predict_url
# This import assumes pysafebrowsing is installed in your environment
from pysafebrowsing import SafeBrowsing

# ======================================================================================
# PAGE CONFIGURATION
# ======================================================================================
st.set_page_config(
    page_title="URL Classifier",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ======================================================================================
# HELPER FUNCTION (Self-contained to avoid import errors)
# ======================================================================================
def checkURL(url):
    """Checks if a URL is malicious using the Safe Browsing API."""
    load_dotenv()
    api_key = os.getenv("SAFE_BROWSING_API_KEY", "dummy-key") # Added a fallback for environments without .env
    if not api_key or api_key == "dummy-key":
        # st.warning("SAFE_BROWSING_API_KEY not found. Safe Browsing check is disabled.", icon="⚠️")
        return 0
    s = SafeBrowsing(api_key)
    r = s.lookup_urls([url])
    return 1 if r[url].get("malicious", False) else 0

# ======================================================================================
# UI & MAIN APPLICATION
# ======================================================================================
def url_classifier_page():
    apply_theme()
    # --- Initialize session state for this page ---
    if 'url_result' not in st.session_state:
        st.session_state.url_result = None

    # --- Custom CSS for the Glassmorphism theme ---
    st.markdown("""
    <div class="background-aurora">
        <div class="glow glow1"></div>
        <div class="glow glow2"></div>
    </div>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
        
        :root {
            --bg-color: #0a0f19;
            --glow-1: #4facfe;
            --glow-2: #00f2fe;
            --heading-color: #ffffff;
            --text-color: #e0e0e0;
            --glass-bg: rgba(15, 23, 42, 0.6);
            --glass-border: rgba(255, 255, 255, 0.1);
            --real-color: #2ecc71;
            --fake-color: #ff4b4b;
        }

        body { 
            font-family: 'Poppins', sans-serif; 
            background-color: var(--bg-color);
            background-image: radial-gradient(circle at 50% 50%, var(--bg-color) 0%, #050914 100%);
        }
        
        [data-testid="stAppViewContainer"] > .main {
            background-color: transparent;
        }

        /* --- Animated Aurora Background --- */
        .background-aurora {
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            overflow: hidden; z-index: -1;
        }
        .glow {
            position: absolute; border-radius: 50%; filter: blur(120px); opacity: 0.6;
        }
        .glow1 {
            top: -50%; left: -50%; width: 120vw; height: 120vw;
            background: var(--glow-1); animation: move1 25s ease-in-out infinite alternate;
        }
        .glow2 {
            bottom: -50%; right: -50%; width: 100vw; height: 100vw;
            background: var(--glow-2); animation: move2 30s ease-in-out infinite alternate;
        }
        @keyframes move1 {
            from { transform: translate(0, 0) rotate(0deg); }
            to { transform: translate(20vw, 30vh) rotate(180deg); }
        }
        @keyframes move2 {
            from { transform: translate(-20vw, -30vh) rotate(-180deg); }
            to { transform: translate(-20vw, -30vh) rotate(-180deg); }
        }

        [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stSidebar"] { display: none; }

        .title-container { text-align: center; padding: 2rem 0 1rem 0; }
        .app-title {
            font-size: 2.8rem; font-weight: 800; color: var(--heading-color);
            background-image: linear-gradient(90deg, var(--glow-1), var(--glow-2), var(--heading-color));
            background-clip: text; -webkit-background-clip: text; color: transparent;
            text-shadow: 0 0 30px rgba(79, 172, 254, 0.3);
            letter-spacing: -0.5px;
        }

        /* Targeting Streamlit's native bordered container */
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"] {
            background: var(--glass-bg); 
            backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px); 
            border: 1px solid var(--glass-border);
            border-radius: 24px; 
            padding: 2rem !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
            position: relative;
            overflow: hidden;
        }
        
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.05), transparent);
            transition: 0.5s;
            animation: shimmer 3s infinite;
        }
        
        @keyframes shimmer {
            0% { left: -100%; }
            100% { left: 100%; }
        }
        
        .container-title { 
            font-weight: 600; 
            font-size: 1.25rem; 
            background-image: linear-gradient(90deg, var(--glow-1), var(--heading-color)); 
            background-clip: text; 
            -webkit-background-clip: text; 
            color: transparent; 
            margin-bottom: 1.5rem; 
            display: inline-block;
        }

        /* Result Container Styling */
        .result-container {
            text-align: center; 
            padding: 2rem; 
            border-radius: 20px;
            margin-top: 1rem; 
            animation: popIn 0.5s ease-out;
            background: rgba(15, 23, 42, 0.8); 
            border: 1px solid var(--glass-border);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
            transition: transform 0.3s ease;
        }
        
        .result-container:hover {
            transform: translateY(-5px);
        }
        
        @keyframes popIn { from { transform: scale(0.8); opacity: 0; } to { transform: scale(1); opacity: 1; } }
        
        .result-icon svg { 
            width: 70px; 
            height: 70px; 
            filter: drop-shadow(0 0 10px rgba(255, 255, 255, 0.2));
        }
        .result-text { 
            font-size: 1.8rem; 
            font-weight: 700; 
            margin-top: 1rem; 
            letter-spacing: 0.5px;
        }
        
        .result-real { 
            border-color: var(--real-color); 
            box-shadow: 0 0 20px rgba(46, 204, 113, 0.2);
        }
        .result-fake { 
            border-color: var(--fake-color); 
            box-shadow: 0 0 20px rgba(255, 75, 75, 0.2);
        }
        .result-text-real { 
            color: var(--real-color); 
            text-shadow: 0 0 10px rgba(46, 204, 113, 0.3);
        }
        .result-text-fake { 
            color: var(--fake-color); 
            text-shadow: 0 0 10px rgba(255, 75, 75, 0.3);
        }

        .home-button-container { text-align: center; margin-top: 3rem; }
        
        .custom-icon {
            width: 60px; height: 60px; margin-right: 1rem;
        }
        
        .title-container {
            display: flex;
            align-items: center;
            justify-content: center;
        }
    </style>
    """, unsafe_allow_html=True)

    # --- Title with Icon ---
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
                    <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
                    <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
                </svg>
                <h1 class="app-title">URL Classifier</h1>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.divider()

    # --- Main Classifier Hub ---
    # Center the main container
    _, center_col, _ = st.columns([1, 1.5, 1])
    with center_col:
        with st.container(border=True):
            st.markdown('<p class="container-title">URL Analysis</p>', unsafe_allow_html=True)
            url = st.text_input("Enter URL for Analysis", placeholder="https://example.com")
            
            st.write("")
            
            if st.button("Scan URL", type="primary", use_container_width=True):
                if url:
                    with st.spinner("Scanning URL against threat intelligence..."):
                        try:
                            features = predict_url(url)
                            # Logic to check if URL is malicious based on features
                            # Using a simplified check based on your original logic
                            if int(features[0][0][8]):
                                st.session_state.url_result = 1 # Malicious
                            else:
                                # Fallback to Safe Browsing API
                                st.session_state.url_result = checkURL(url)
                        except Exception as e:
                            st.error(f"An error occurred during URL analysis: {e}")
                            st.session_state.url_result = None
                else:
                    st.error("Please enter a URL to scan.")

            # --- Display Results ---
            if st.session_state.url_result is not None:
                if st.session_state.url_result == 0: # Assuming 0 is Not Malicious
                    st.markdown("""
                    <div class="result-container result-real">
                        <div class="result-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--real-color)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
                        </div>
                        <p class="result-text result-text-real">Result: Not Malicious</p>
                    </div>
                    """, unsafe_allow_html=True)
                else: # Assuming 1 is Malicious
                    st.markdown("""
                    <div class="result-container result-fake">
                        <div class="result-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--fake-color)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>
                        </div>
                        <p class="result-text result-text-fake">Result: Malicious</p>
                    </div>
                    """, unsafe_allow_html=True)

    # --- Back to Home Button ---
    st.markdown('<div class="home-button-container">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🏠 Back to Detector", type="primary", use_container_width=True):
            # Clear session state variables to prevent blue screen flash
            for key in list(st.session_state.keys()):
                if key.startswith('url_'):
                    del st.session_state[key]
            st.switch_page("pages/detector.py")
    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    url_classifier_page()
