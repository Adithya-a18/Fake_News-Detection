import streamlit as st
from PIL import Image, ImageOps, ImageDraw
import time
import os

# Import model functions and premium theming
from functions.image_model import predict_image
from functions.theme import apply_theme

# ======================================================================================
# PAGE CONFIGURATION
# ======================================================================================
st.set_page_config(
    page_title="Image Classifier | FND Premium",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ======================================================================================
# UI & MAIN APPLICATION
# ======================================================================================
def round_corners(image, radius):
    """Rounds the corners of an image."""
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), image.size], radius=radius, fill=255)
    result = ImageOps.fit(image, mask.size, centering=(0.5, 0.5))
    result.putalpha(mask)
    return result

def image_classifier_page():
    # Apply the theme
    apply_theme()
    
    # Add mesh background and grid overlay for consistent theme
    st.markdown("""
    <div class="mesh-bg"></div>
    <div class="grid-overlay"></div>
    """, unsafe_allow_html=True)
    
    # --- Initialize session state for this page ---
    if 'img_result' not in st.session_state:
        st.session_state.img_result = None
    if 'img_file' not in st.session_state:
        st.session_state.img_file = None

    # --- Apply theme (integrated CSS) ---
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

/* Animated background particles */
.particles-bg {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    overflow: hidden;
    z-index: 0;
}

.particle {
    position: absolute;
    width: 4px;
    height: 4px;
    background: linear-gradient(45deg, #D65AFA, #915AFB);
    border-radius: 50%;
    opacity: 0;
    animation: float 20s infinite linear;
}

@keyframes float {
    0% {
        transform: translateY(100vh) translateX(0);
        opacity: 0;
    }
    10% {
        opacity: 0.6;
    }
    90% {
        opacity: 0.6;
    }
    100% {
        transform: translateY(-100vh) translateX(100px);
        opacity: 0;
    }
}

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

/* Glow effect behind title */
.title-glow {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 600px;
    height: 300px;
    background: radial-gradient(ellipse at center, rgba(145, 90, 251, 0.15) 0%, transparent 70%);
    filter: blur(60px);
    animation: pulse 4s ease-in-out infinite;
    z-index: -1;
}

@keyframes pulse {
    0%, 100% { transform: translate(-50%, -50%) scale(1); opacity: 0.5; }
    50% { transform: translate(-50%, -50%) scale(1.1); opacity: 0.8; }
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

/* Twitter/X icon */
.twitter-icon {
    width: 70px;
    height: 70px;
    color: #1DA1F2;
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

/* Gradient text effect */
.gradient-text {
    background: linear-gradient(135deg, #667EEA 0%, #D65AFA 25%, #915AFB 50%, #667EEA 75%, #D65AFA 100%);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientShift 8s ease infinite;
}

@keyframes gradientShift {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

/* Subtitle */
.app-subtitle {
    font-size: clamp(1rem, 2vw, 1.35rem);
    font-weight: 400;
    color: #94A3B8;
    max-width: 700px;
    margin: 1.5rem auto;
    line-height: 1.6;
    opacity: 0;
    animation: fadeInUp 1s ease-out 0.8s forwards;
    text-align: center;
}

/* Shimmering effect */
@keyframes shimmer-animation {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}

.shimmer {
    position: relative;
    overflow: hidden;
    display: inline-block;
}

.shimmer::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    height: 100%;
    width: 50%;
    background: rgba(255, 255, 255, 0.1);
    transform: skewX(-20deg);
    animation: shimmer-animation 3s infinite linear;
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

/* Horizontal Dashboard Section styling */
.animated-section {
    opacity: 0;
    animation: fadeInUp 0.8s ease-out forwards;
}

.card-title { 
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

.card-desc { 
    color: #94A3B8; 
    margin-bottom: 2rem; 
    min-height: 70px; 
    line-height: 1.6;
    font-size: 1rem;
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

/* Back to Home button */
.home-button-container { text-align: center; margin-top: 3rem; }

/* Enhanced Tweet Header */
.tweet-header { 
    display: flex; 
    align-items: center; 
    margin-bottom: 1.5rem; 
    padding: 1rem;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

.tweet-avatar-svg {
    width: 55px;
    height: 55px;
    fill: #E2E8F0;
    padding: 10px;
    background: #000000;
    border-radius: 50%;
    border: 2px solid #D65AFA;
    box-shadow: 0 0 20px rgba(214, 90, 250, 0.3);
}

.tweet-userinfo { margin-left: 20px; }
.tweet-user { 
    font-size: 1.2rem; 
    font-weight: 700; 
    color: white; 
    margin: 0; 
    background: linear-gradient(90deg, #D65AFA, white);
    background-clip: text; 
    -webkit-background-clip: text; 
    color: transparent;
}
.tweet-username { 
    font-size: 1rem; 
    color: #94A3B8; 
    margin: 0; 
    opacity: 0.8;
}

/* Custom button styling */
[data-testid="stForm"] button[kind="primary"] {
    background: linear-gradient(135deg, #D65AFA 0%, #915AFB 100%);
    border: none;
    box-shadow: 0 8px 25px rgba(145, 90, 251, 0.3);
    animation: pulse 2s infinite;
}

[data-testid="stForm"] button[kind="primary"]:hover {
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 15px 40px rgba(145, 90, 251, 0.4);
    background-position: 100% 50%;
    filter: brightness(1.1);
}

[data-testid="stForm"] button[kind="secondary"] {
    background: rgba(145, 90, 251, 0.05);
    border: 2px solid rgba(145, 90, 251, 0.5);
    color: #D65AFA;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 15px rgba(145, 90, 251, 0.1);
}

[data-testid="stForm"] button[kind="secondary"]:hover {
    background: rgba(145, 90, 251, 0.15);
    border-color: #D65AFA;
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 8px 25px rgba(214, 90, 250, 0.3);
}
</style>
""", unsafe_allow_html=True)

    # --- Title with Icon ---
    st.markdown('<div class="main-detector-wrapper">', unsafe_allow_html=True)
    st.markdown("""
        <div class="hero-container">
            <div class="title-container">
                <svg viewBox="0 0 24 24" fill="url(#gradient)" xmlns="http://www.w3.org/2000/svg" class="twitter-icon">
                    <defs>
                        <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" style="stop-color:#667EEA;stop-opacity:1" />
                            <stop offset="100%" style="stop-color:#D65AFA;stop-opacity:1" />
                        </linearGradient>
                    </defs>
                    <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/>
                </svg>
                <h1 class="app-title">Image Classifier</h1>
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
            st.markdown('<p class="container-title">Image Upload</p>', unsafe_allow_html=True)
            image_file = st.file_uploader("Upload an image to scan for manipulation.", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
            
            if image_file:
                st.session_state.img_file = image_file
            
            if st.session_state.img_file:
                # Display image with rounded corners
                image = Image.open(st.session_state.img_file)
                rounded_image = round_corners(image, 20)
                st.image(rounded_image, caption="📸 Image Preview", use_column_width=True)

    with col2:
        with st.container(border=True):
            st.markdown('<p class="container-title">🔍 Analysis & Result</p>', unsafe_allow_html=True)
            st.write("🧠 Click the button below to begin advanced AI-powered forensic analysis on your uploaded image.")
            st.write("⚡ Our neural network will detect digital manipulation, deepfakes, and other tampering signs.")
            st.write("")
            
            if st.button("🚀 Start AI Analysis", type="primary", use_container_width=True):
                if st.session_state.img_file:
                    with st.status("🔬 Executing advanced forensic scan...", expanded=True) as status:
                        status.update(label="📊 Loading neural network models...", state="running")
                        time.sleep(0.8)
                        status.update(label="🔍 Analyzing pixel-level patterns...", state="running")
                        image = Image.open(st.session_state.img_file)
                        st.session_state.img_result = predict_image(image)
                        time.sleep(0.5)
                        status.update(label="✅ Analysis complete!", state="complete")
                else:
                    st.error("⚠️ Please upload an image file first.", icon="🚨")

            # --- Display Results ---
            if st.session_state.img_result is not None:
                if st.session_state.img_result == 0: # Inverted: 0 is REAL/Authentic
                    st.markdown("""
                    <div class="result-container result-real">
                        <div class="result-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--img-real)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                                <polyline points="22 4 12 14.01 9 11.01"></polyline>
                            </svg>
                        </div>
                        <p class="result-text result-text-real">✅ Authentic Image</p>
                        <p style="color: var(--p-text); margin-top: 1rem; font-size: 1rem; opacity: 0.8;">No signs of digital manipulation detected.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else: # Assuming 0 is FAKE/Altered
                    st.markdown("""
                    <div class="result-container result-fake">
                        <div class="result-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--img-fake)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                                <circle cx="12" cy="12" r="10"></circle>
                                <line x1="15" y1="9" x2="9" y2="15"></line>
                                <line x1="9" y1="9" x2="15" y2="15"></line>
                            </svg>
                        </div>
                        <p class="result-text result-text-fake">⚠️ Manipulated Image</p>
                        <p style="color: var(--p-text); margin-top: 1rem; font-size: 1rem; opacity: 0.8;">Digital tampering or deepfake patterns detected.</p>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    
    # --- Back to Home Button ---
    st.markdown('<div class="home-button-container animated-section" style="animation-delay: 0.7s;">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🏠 Back to Detector", type="primary", use_container_width=True):
            st.session_state.img_result = None
            st.session_state.img_file = None
            st.switch_page("pages/detector.py")
    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    image_classifier_page()
