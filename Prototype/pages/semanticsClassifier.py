import streamlit as st
from functions.theme import apply_theme
import time
import os

# CORRECTED IMPORT: Importing from the correct function module
from functions.classify_fnd import getSemantics

# ======================================================================================
# PAGE CONFIGURATION
# ======================================================================================
st.set_page_config(
    page_title="Semantics Classifier",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ======================================================================================
# UI & MAIN APPLICATION
# ======================================================================================
def semantics_classifier_page():
    apply_theme()
    # --- Initialize session state for this page ---
    if 'sem_result' not in st.session_state:
        st.session_state.sem_result = None

    # --- Custom CSS for the Glassmorphism theme ---
    st.markdown("""
    <div class="background-aurora">
        <div class="glow glow1"></div>
        <div class="glow glow2"></div>
    </div>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');
        
        :root {
            --bg-color: #02040a;
            --glow-1: #36D1DC;
            --glow-2: #5B48D9;
            --text-color: #c9d1d9;
            --heading-color: #ffffff;
            --glass-bg: rgba(10, 15, 25, 0.6);
            --glass-border: rgba(255, 255, 255, 0.1);
            --accent-color: #a29bfe;
        }

        body { 
            font-family: 'Inter', sans-serif; 
            background-color: var(--bg-color);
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
            font-size: 2.8rem; font-weight: 900; color: var(--heading-color);
            background-image: linear-gradient(90deg, var(--glow-1), var(--heading-color));
            background-clip: text; -webkit-background-clip: text; color: transparent;
        }

        /* Targeting Streamlit's native bordered container */
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"] {
            background: var(--glass-bg); 
            backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px); 
            border: 1px solid var(--glass-border);
            border-radius: 24px; 
            padding: 2rem !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
        }
        
        .container-title { font-weight: 600; font-size: 1.25rem; color: var(--heading-color); margin-bottom: 1.5rem; }

        /* Result Container Styling */
        .result-container {
            text-align: center; padding: 2rem; border-radius: 20px;
            margin-top: 1rem; animation: popIn 0.5s ease-out;
            background: rgba(10, 15, 25, 0.8); border: 1px solid var(--glass-border);
            height: 100%; display: flex; flex-direction: column; justify-content: center;
        }
        @keyframes popIn { from { transform: scale(0.8); opacity: 0; } to { transform: scale(1); opacity: 1; } }
        
        .result-icon svg { width: 60px; height: 60px; }
        .result-text { font-size: 1.5rem; font-weight: 700; color: var(--text-color); margin-top: 1rem; }
        .result-value { font-size: 1.8rem; font-weight: 900; color: var(--accent-color); }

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
                    <path d="M9.5 2A2.5 2.5 0 0 1 12 4.5v15a2.5 2.5 0 0 1-4.96.44 2.5 2.5 0 0 1-2.04-2.04A2.5 2.5 0 0 1 9.5 2zM14 2a2.5 2.5 0 0 1 2.5 2.5v15a2.5 2.5 0 0 1-2.5 2.5 2.5 2.5 0 0 1-2.5-2.5V4.5A2.5 2.5 0 0 1 14 2z"/>
                </svg>
                <h1 class="app-title">Semantics Classifier</h1>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.divider()

    # --- Two-Column Layout ---
    col1, col2 = st.columns([1.5, 1], gap="large")

    with col1:
        with st.container(border=True):
            st.markdown('<p class="container-title">Input Data</p>', unsafe_allow_html=True)
            tweet = st.text_area("Enter Tweet Body", height=200) # Made text area a bit taller
            
            # --- MODIFICATION START: Removed URL toggle ---
            # is_malicious_test = st.toggle("Simulate Malicious URL", value=False, help="Set to True if the URL was flagged as malicious.")
            # --- MODIFICATION END ---
            
            st.write("") # Spacer
            
            if st.button("Classify Semantics", type="primary", use_container_width=True):
                if tweet:
                    with st.spinner("Running semantic analysis..."):
                        
                        # --- MODIFICATION START: Automatic Bot Score Logic ---
                        
                        # 1. Simple heuristic: Check for bot-like patterns
                        hashtag_count = tweet.count('#')
                        mention_count = tweet.count('@')
                        
                        # 2. Set bot_score automatically
                        # If > 4 hashtags or > 3 mentions, flag as high bot score (0.5)
                        if hashtag_count > 4 or mention_count > 3:
                            bot_score = 0.5 
                        else:
                            bot_score = 0.0 # Otherwise, low bot score
                        
                        # 3. Hardcode URL score to 0
                        url_report_int = 0 
                        
                        # 4. Call the function with the automatically-determined bot_score
                        st.session_state.sem_result = getSemantics(tweet, bot_score, url_report_int)
                        # --- MODIFICATION END ---
                else:
                    st.error("Please enter a tweet to classify.")

    with col2:
        with st.container(border=True):
            st.markdown('<p class="container-title">Analysis Result</p>', unsafe_allow_html=True)
            
            # --- MODIFICATION: Removed info box ---
            # st.info("ℹ️ **Note:** 'Disinformation' is automatically triggered...", icon="ℹ️")

            # --- Display Results ---
            if st.session_state.sem_result:
                # Assuming getSemantics returns a string now, not a dictionary
                result_type = st.session_state.sem_result if isinstance(st.session_state.sem_result, str) else 'N/A'
                st.markdown(f"""
                <div class="result-container">
                    <div class="result-icon">
                        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-color)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path></svg>
                    </div>
                    <p class="result-text">Classification Type:</p>
                    <p class="result-value">{result_type}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.info("Result will be displayed here after analysis.")

    # --- Back to Home Button ---
    st.markdown('<div class="home-button-container">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🏠 Back to Detector", type="primary", use_container_width=True):
            # Clear session state variables to prevent blue screen flash
            for key in list(st.session_state.keys()):
                if key.startswith('sc_'):
                    del st.session_state[key]
            
            if os.path.exists("detector.py"):
                 st.switch_page("detector.py")
            elif os.path.exists("pages/detector.py"):
                 st.switch_page("pages/detector.py")
            else:
                 st.error("Detector page not found.")

    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    semantics_classifier_page()