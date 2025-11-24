import streamlit as st

# Page configuration (must be the first Streamlit command)
st.set_page_config(
    page_title="Welcome | FND Prototype",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="🔎"
)

def main_page():
    # Professional CSS with modern design
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

html, body {
    font-family: 'Inter', sans-serif;
    color: #E2E8F0;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    overflow-x: hidden;
}

[data-testid="stAppViewContainer"] {
    background: #0A0A0F;
    background-image: 
        radial-gradient(at 0% 0%, rgba(102, 126, 234, 0.08) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(214, 90, 250, 0.08) 0px, transparent 50%),
        radial-gradient(at 100% 100%, rgba(145, 90, 251, 0.08) 0px, transparent 50%);
    min-height: 100vh;
}

/* Hide Streamlit's default components */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
[data-testid="stToolbar"] {visibility: hidden;}

/* Mesh gradient background animation */
.mesh-bg {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    pointer-events: none; z-index: -2; opacity: 0.4;
}
.mesh-bg::before {
    content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
    background: 
        radial-gradient(circle at 20% 50%, rgba(102, 126, 234, 0.15) 0%, transparent 50%),
        radial-gradient(circle at 80% 80%, rgba(214, 90, 250, 0.15) 0%, transparent 50%),
        radial-gradient(circle at 40% 20%, rgba(145, 90, 251, 0.1) 0%, transparent 50%);
    animation: meshMove 30s ease-in-out infinite;
}
@keyframes meshMove {
    0%, 100% { transform: translate(0, 0) rotate(0deg); }
    33% { transform: translate(5%, 5%) rotate(2deg); }
    66% { transform: translate(-5%, 3%) rotate(-2deg); }
}

/* Grid pattern overlay */
.grid-overlay {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    background-image: 
        linear-gradient(rgba(145, 90, 251, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(145, 90, 251, 0.03) 1px, transparent 1px);
    background-size: 50px 50px;
    pointer-events: none; z-index: -1;
}

.main-content {
    max-width: 1400px; margin: 0 auto;
    padding: 4rem 2rem; position: relative; z-index: 1;
}

/* Navigation bar - Centered */
.nav-bar {
    display: flex; 
    justify-content: center; /* Center the content */
    align-items: center;
    padding: 1.5rem 0; 
    margin-bottom: 4rem; /* Increased margin for spacing */
    opacity: 0;
    animation: fadeInDown 0.8s ease-out 0.2s forwards;
}
@keyframes fadeInDown {
    from { transform: translateY(-20px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

/* Main heading section */
.main-heading-section {
    display: flex; 
    align-items: center; 
    gap: 1.5rem; /* Adjust gap between logo and text */
}

/* Placeholder for the X-style logo */
.main-heading-logo {
    width: 52px; /* Slightly larger icon */
    height: 52px;
    background: linear-gradient(135deg, #4EE4DF, #915AFB);
    -webkit-mask: url("data:image/svg+xml,%3Csvg viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z'/%3E%3C/svg%3E") no-repeat 50% 50%;
    mask: url("data:image/svg+xml,%3Csvg viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z'/%3E%3C/svg%3E") no-repeat 50% 50%;
    -webkit-mask-size: contain;
    mask-size: contain;
}

.main-heading-text {
    font-size: clamp(2.2rem, 4vw, 3.2rem); /* Made bigger */
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -1.5px;
    line-height: 1.2;
}

.main-heading-text .gradient-part {
    background: linear-gradient(135deg, #667EEA 0%, #D65AFA 50%, #915AFB 100%);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientFlow 6s ease infinite;
    display: inline-block;
    padding-left: 0.5rem; /* Space before "Detection" */
}

/* Hero Section for Project Introduction */
.hero-section {
    text-align: center;
    padding: 0 1rem 5rem;
    max-width: 900px;
    margin: 0 auto;
    opacity: 0;
    animation: fadeInUp 1s ease-out 0.6s forwards;
}

.hero-title {
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -2.5px;
    margin-bottom: 1.5rem;
    color: #F8FAFC;
}

.gradient-text {
    background: linear-gradient(135deg, #667EEA 0%, #D65AFA 50%, #915AFB 100%);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientFlow 6s ease infinite;
}

@keyframes gradientFlow {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

.hero-description {
    font-size: clamp(1.125rem, 2vw, 1.35rem);
    line-height: 1.7;
    color: #94A3B8;
    margin: 0 auto 2.5rem;
    font-weight: 400;
}

/* General fadeInUp animation */
@keyframes fadeInUp {
    from { transform: translateY(30px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
}

/* Feature cards */
.features-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 1.5rem; margin: 4rem 0; opacity: 0;
    animation: fadeInUp 1s ease-out 0.8s forwards;
}
.feature-card {
    background: rgba(15, 15, 31, 0.6);
    border: 1px solid rgba(145, 90, 251, 0.2);
    border-radius: 16px; padding: 2rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    backdrop-filter: blur(10px); position: relative; overflow: hidden;
}
.feature-card:hover {
    transform: translateY(-4px); border-color: rgba(145, 90, 251, 0.4);
    box-shadow: 0 20px 40px rgba(145, 90, 251, 0.15);
}
.feature-icon {
    width: 48px; height: 48px;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(214, 90, 250, 0.2));
    border-radius: 12px; display: flex; align-items: center; justify-content: center;
    font-size: 1.5rem; margin-bottom: 1.25rem;
}
.feature-title {
    font-size: 1.25rem; font-weight: 700; color: #F8FAFC;
    margin-bottom: 0.75rem;
}
.feature-description {
    font-size: 0.9375rem; line-height: 1.6; color: #94A3B8;
}

/* Stats section */
.stats-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 2rem; margin: 4rem 0; padding: 3rem;
    background: rgba(15, 15, 31, 0.4);
    border: 1px solid rgba(145, 90, 251, 0.15);
    border-radius: 20px; backdrop-filter: blur(10px);
    opacity: 0; animation: fadeInUp 1s ease-out 1.0s forwards;
}
.stat-item { text-align: center; }
.stat-value {
    font-size: 2.5rem; font-weight: 800;
    background: linear-gradient(135deg, #667EEA, #D65AFA);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; margin-bottom: 0.5rem;
}
.stat-label { font-size: 0.9375rem; color: #94A3B8; font-weight: 500; }

/* Final Call to Action Section */
.cta-section {
    text-align: center;
    margin: 5rem 0 2rem;
    opacity: 0;
    animation: fadeInUp 1s ease-out 1.2s forwards;
}

/* Streamlit button override for PRIMARY button */
.stButton > button {
    background: linear-gradient(135deg, #667EEA 0%, #D65AFA 50%, #915AFB 100%) !important;
    background-size: 200% 200% !important;
    color: white !important;
    border: none !important;
    padding: 1rem 2.5rem !important;
    font-size: 1.0625rem !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    cursor: pointer !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 20px rgba(145, 90, 251, 0.3) !important;
    position: relative !important;
    overflow: hidden !important;
    animation: gradientSlide 3s ease infinite !important;
}
@keyframes gradientSlide {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(145, 90, 251, 0.4) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* Responsive design */
@media (max-width: 768px) {
    .main-content { padding: 2rem 1rem; }
    .nav-bar { flex-direction: column; gap: 1rem; margin-bottom: 2rem; }
    .main-heading-text { font-size: 2rem; text-align: center; }
    .hero-title { font-size: 2.5rem; letter-spacing: -1.5px; }
    .features-grid, .stats-grid { grid-template-columns: 1fr; }
    .stats-grid { padding: 2rem; gap: 1.5rem; }
}
</style>
""", unsafe_allow_html=True)

    # Background elements
    st.markdown('<div class="mesh-bg"></div>', unsafe_allow_html=True)
    st.markdown('<div class="grid-overlay"></div>', unsafe_allow_html=True)

    # Main container for all content
    st.markdown('<div class="main-content">', unsafe_allow_html=True)

    # --- Centered Main Heading ---
    st.markdown("""
    <div class="nav-bar">
        <div class="main-heading-section">
            <div class="main-heading-logo"></div>
            <div class="main-heading-text">
                Multimodal Fake News<span class="gradient-part">Detection</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Exciting Hero Section ---
    st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">
            Uncover the Truth, <br>Beyond the <span class="gradient-text">Headlines.</span>
        </h1>
        <p class="hero-description">
            In an age of digital noise, our AI-powered engine goes deeper. We analyze not just the words, but the images, sources, and context behind them to bring you clarity. See the full picture and navigate the information landscape with confidence.
        </p>
    </div>
    """, unsafe_allow_html=True)


    # --- Feature Cards ---
    st.markdown("""
    <div class="features-grid">
        <div class="feature-card">
            <div class="feature-icon">📝</div>
            <h3 class="feature-title">Text Analysis</h3>
            <p class="feature-description">Deep linguistic analysis using NLP to detect manipulation patterns, biased language, and contextual inconsistencies.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🖼️</div>
            <h3 class="feature-title">Image Verification</h3>
            <p class="feature-description">Computer vision algorithms identify manipulated images, deepfakes, and visual misrepresentations.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <h3 class="feature-title">Semantic Classifier</h3>
            <p class="feature-description">Advanced semantic understanding to identify context mismatches and logical fallacies.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🔗</div>
            <h3 class="feature-title">URL Validation</h3>
            <p class="feature-description">Real-time source credibility assessment and domain reputation analysis.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Stats Section ---
    st.markdown("""
    <div class="stats-grid">
        <div class="stat-item">
            <div class="stat-value">95%</div>
            <div class="stat-label">Accuracy Rate</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">&lt;2s</div>
            <div class="stat-label">Analysis Speed</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">4</div>
            <div class="stat-label">Detection Layers</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">24/7</div>
            <div class="stat-label">Availability</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- Final Call to Action Button (at the bottom) ---
    st.markdown('<div class="cta-section">', unsafe_allow_html=True)
    
    if st.button("🚀 Launch Detector", key="launch_detector"):
        st.switch_page("pages/detector.py")
        
    st.markdown('</div>', unsafe_allow_html=True)

    # Close the main content container
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main_page()