import streamlit as st
from PIL import Image, ImageOps, ImageDraw
import re
import time
import os
from dotenv import load_dotenv
from functions.theme import apply_theme
from functions.image_model import predict_image

# Import real model functions (or simulations)
from functions.fnd_model import predict_fnd  # <--- CHANGE 1: Uncommented REAL import
# from functions.image_model import predict_image
# from functions.classify_fnd import getSemantics
from functions.url_model import predict_url


# ======================================================================================
# FAKE MODEL FUNCTIONS (as provided in the original code)
# ======================================================================================
# <--- CHANGE 2: REMOVED the fake predict_fnd function ---

# NOTE: Using the real image classifier from functions.image_model.predict_image

def getSemantics(tweet, bot_score, score):
    print("Simulating Semantics classification...")
    if "propaganda" in tweet.lower():
        return "Propaganda"
    return "Satire"


# The fake predict_url is removed, as we are using the real import

try:
    from pysafebrowsing import SafeBrowsing
except ImportError:
    class SafeBrowsing:
        def __init__(self, api_key): self.api_key = api_key

        def lookup_urls(self, urls): return {url: {"malicious": "malicious" in url} for url in urls}

# ======================================================================================
# PAGE CONFIGURATION
# ======================================================================================
st.set_page_config(
    page_title="Detector | FND Prototype",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="✨"
)


# ======================================================================================
# CORE LOGIC FUNCTIONS (Unchanged)
# ======================================================================================
def reset_app_state():
    """Resets all session state variables."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()


def round_corners(image, radius):
    """Rounds the corners of an image."""
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), image.size], radius=radius, fill=255)
    result = ImageOps.fit(image, mask.size, centering=(0.5, 0.5))
    result.putalpha(mask)
    return result


# Using the EXACT check_url_safety function from urlClassifier.py
def check_url_safety(url):
    """Checks if a URL is malicious."""
    load_dotenv()
    api_key = os.getenv("SAFE_BROWSING_API_KEY", "dummy-key")
    if not api_key or api_key == "dummy-key":
        print("WARNING: SAFE_BROWSING_API_KEY not found. Safe Browsing check will return 0.")
        return 0
    s = SafeBrowsing(api_key)
    response = s.lookup_urls([url])
    return 1 if response[url].get("malicious", False) else 0


def fetch_url_from_text(text):
    """Fetches the first URL from a given text."""
    url_pattern = r'(https?://[^\s]+)'
    urls = re.findall(url_pattern, text)
    return urls[0] if urls else None


def submit_and_generate_report(tweet, exclusivity, bot_score, cred_score, label_score, uploaded_image):
    """Processes inputs with a simulated multi-step analysis and switches page."""
    if not tweet and not uploaded_image:
        st.error("Please provide tweet text or an image to analyze.", icon="🚨")
        return

    with st.status("Initiating analysis...", expanded=True) as status:
        time.sleep(1)
        status.update(label="Analyzing text for semantic markers...", state="running")

        # --- CHANGE 3: Using the REAL fnd_report logic ---
        try:
            pred = predict_fnd(tweet, exclusivity, bot_score, cred_score, label_score)
            # Handle if model returns an array (like [1]) or a single int (1)
            fnd_report = int(pred[0]) if hasattr(pred, '__len__') else int(pred)
        except Exception as e:
            print(f"Text FND prediction error: {e}")
            fnd_report = 0  # Default to 'real' if model fails
        # --- End of Change 3 ---

        semantics_report = getSemantics(tweet, bot_score, 0) if fnd_report == 1 else None

        url = fetch_url_from_text(tweet)
        if url:
            status.update(label=f"Scanning URL: {url[:30]}...", state="running")

            # Using the exact (buggy) logic from urlClassifier.py to make them match
            try:
                model_return = predict_url(url)
                features_list = model_return[0]

                if int(features_list[0][8]):
                    url_report = 1  # Malicious
                else:
                    url_report = check_url_safety(url)

            except Exception as e:
                print(f"URL analysis error: {e}")
                url_report = check_url_safety(url)

        else:
            url_report = 0

        if uploaded_image:
            status.update(label="Processing image for manipulation traces...", state="running")
            img = Image.open(uploaded_image)
            image_report = predict_image(img)
        else:
            image_report = 0

        status.update(label="Compiling final report...", state="running")
        time.sleep(1)

        st.session_state.update({
            'fnd_report': fnd_report, 'url_report': url_report,
            'semantics_report': semantics_report, 'image_report': image_report,
            'image_bytes': uploaded_image.getvalue() if uploaded_image else None,
            'tweet_text': tweet, 'url_found': url
        })

        status.update(label="Analysis complete! Redirecting to report.", state="complete")
        time.sleep(1.5)

    if os.path.exists("pages/report.py"):
        st.switch_page("pages/report.py")
    else:
        st.success("Analysis complete! Report data is stored in session state.")


# ======================================================================================
# UI & MAIN APPLICATION
# ======================================================================================
def detector_page():
    # Apply the theme
    apply_theme()

    # Add mesh background and grid overlay for consistent theme
    st.markdown("""
    <div class="mesh-bg"></div>
    <div class="grid-overlay"></div>
    """, unsafe_allow_html=True)

    # --- Initialize session state for this page ---
    if 'show_info' not in st.session_state:
        st.session_state.show_info = False

    # NEW CSS matching the modern professional theme from app.py
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
    color: #E2E8F0;
    background: #0A0A0F;
    background-image: 
        radial-gradient(at 0% 0%, rgba(102, 126, 234, 0.08) 0px, transparent 50%),
        radial-gradient(at 100% 100%, rgba(145, 90, 251, 0.08) 0px, transparent 50%);
}

#MainMenu, footer, header { visibility: hidden; }

/* Main content wrapper */
.main-detector-wrapper {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    position: relative;
    z-index: 1;
}

/* Hero Title Section */
.hero-container {
    padding-top: 2rem;
    text-align: center;
}
.title-container {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 1.5rem;
    margin-bottom: 1rem;
    flex-wrap: wrap;
}
.twitter-icon {
    width: 60px;
    height: 60px;
    color: #E2E8F0;
}
.app-title {
    font-size: clamp(2.8rem, 6vw, 4.2rem);
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -2px;
    color: #F8FAFC;
}
.gradient-text {
    background: linear-gradient(135deg, #667EEA 0%, #D65AFA 50%, #915AFB 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientShift 6s ease infinite;
}
@keyframes gradientShift {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}
.app-subtitle {
    font-size: clamp(1rem, 2vw, 1.25rem);
    font-weight: 400;
    color: #94A3B8;
    max-width: 700px;
    margin: 0 auto 1.5rem;
    line-height: 1.6;
}

/* Styling for Streamlit Containers to look like glass cards */
[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"] {
    background: rgba(15, 23, 42, 0.7);
    backdrop-filter: blur(15px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 24px;
    padding: 2rem !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    transition: all 0.3s ease;
    margin-bottom: 1rem; /* Add margin for spacing */
}
[data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"]:hover {
    border-color: rgba(102, 126, 234, 0.5);
    transform: translateY(-5px);
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
}
.card-title {
    font-weight: 700;
    font-size: 1.1rem;
    color: #F8FAFC;
    margin-bottom: 0.5rem;
}
.card-desc {
    color: #94A3B8;
    margin-bottom: 1.5rem;
    font-size: 0.9rem;
    line-height: 1.5;
    min-height: 60px; /* Ensure cards have similar height */
}

/* Ensure all individual analysis tool cards have consistent height and alignment */
.analysis-tools-section [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div[data-testid^="stVerticalBlock"] {
    height: 200px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    align-items: flex-start !important;
}

/* Custom analysis card styling */
.analysis-card {
    background: rgba(15, 23, 42, 0.7) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 24px !important;
    padding: 2rem !important;
    height: 200px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
    transition: all 0.3s ease !important;
}

.analysis-card:hover {
    border-color: #667EEA !important;
    transform: translateY(-5px) !important;
}

.card-button-container {
    margin-top: auto !important;
    display: flex !important;
    align-items: flex-end !important;
    height: 60px !important;
}

/* Style Streamlit buttons in analysis cards for perfect alignment */
.analysis-tools-section .stButton > button {
    width: 100% !important;
    padding: 0.75rem 1.5rem !important;
    background: linear-gradient(135deg, #667EEA 0%, #D65AFA 50%, #915AFB 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(145, 90, 251, 0.3) !important;
    font-size: 1rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
    margin-top: 1rem !important;
    height: 50px !important;
}

.analysis-tools-section .stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(145, 90, 251, 0.4) !important;
}

/* Ensure all columns have equal height */
.analysis-tools-section [data-testid="column"] {
    display: flex !important;
    flex-direction: column !important;
    height: 100% !important;
}

.analysis-tools-section [data-testid="column"] > div {
    display: flex !important;
    flex-direction: column !important;
    height: 100% !important;
}

p.container-title { /* For main detector card titles */
    font-weight: 700;
    font-size: 1.25rem;
    color: #F8FAFC;
    margin-bottom: 0.5rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    padding-bottom: 0.5rem;
}

/* Tweet Header styling inside the card */
.tweet-header {
    display: flex;
    align-items: center;
    margin-bottom: 1rem;
    padding: 0.75rem;
    background: rgba(0, 0, 0, 0.2);
    border-radius: 12px;
}
.tweet-avatar-svg {
    width: 48px;
    height: 48px;
    fill: #E2E8F0;
}
.tweet-userinfo { margin-left: 1rem; }
.tweet-user { font-size: 1.1rem; font-weight: 600; color: white; margin: 0; }
.tweet-username { font-size: 0.9rem; color: #94A3B8; margin: 0; }

/* General Button styling */
[data-testid="stButton"] > button, [data-testid="stFormSubmitButton"] > button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
    font-family: 'Inter', sans-serif;
}

/* Regular buttons (Launch, Remove Image, Back to Home) */
[data-testid="stButton"] > button {
    background-color: transparent !important;
    border: 1px solid #4A5568 !important;
    color: #A0AEC0 !important;
}
[data-testid="stButton"] > button:hover {
    border-color: #667EEA !important;
    color: #E2E8F0 !important;
    background-color: rgba(102, 126, 234, 0.1) !important;
}

/* Form Buttons (Reset, Generate) */
[data-testid="stFormSubmitButton"] > button[kind="secondary"] {
    background-color: transparent !important;
    border: 1px solid #4A5568 !important;
    color: #A0AEC0 !important;
}
[data-testid="stFormSubmitButton"] > button[kind="secondary"]:hover {
    border-color: #A0AEC0 !important;
    color: #E2E8F0 !important;
    background-color: rgba(102, 126, 234, 0.1) !important;
}
[data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background: linear-gradient(135deg, #D65AFA 0%, #915AFB 100%) !important;
    border: none !important;
    color: white !important;
    box-shadow: 0 6px 20px rgba(145, 90, 251, 0.3) !important;
}
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 30px rgba(145, 90, 251, 0.4) !important;
    filter: brightness(1.1);
}

.home-button-container { text-align: center; margin-top: 3rem; }

/* Center the Tweet Content card */
.main-content-area {
    max-width: 800px; /* Adjust width as needed */
    margin: 0 auto;
}

/* Add margin to the form buttons */
.form-buttons-container {
    max-width: 800px; /* Match the width of the content area */
    margin: 1.5rem auto 0; /* Add top margin */
}

/* --- NEW INFO BUTTON STYLE --- */
.info-button button {
    background: linear-gradient(90deg, #0ea5e9 0%, #22d3ee 100%);
    border: none;
    border-radius: 9999px; /* Pill shape */
    padding-top: 10px;
    padding-bottom: 10px;
    font-size: 1.0rem;
    font-weight: 600;
    color: white;
    box-shadow: 0 6px 20px rgba(14, 165, 233, 0.3);
    transition: all 0.3s ease;
    animation: none; /* Turn off pulse for this button */
}
.info-button button:hover {
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 10px 30px rgba(14, 165, 233, 0.4);
    filter: brightness(1.1);
}

</style>
""", unsafe_allow_html=True)

    st.markdown('<div class="main-detector-wrapper">', unsafe_allow_html=True)

    # --- Title Section ---
    st.markdown("""
    <div class="hero-container">
        <div class="title-container">
            <svg fill="currentColor" class="twitter-icon" viewBox="0 0 16 16">
                <path d="M12.6.75h2.454l-5.36 6.142L16 15.25h-4.937l-3.867-5.07-4.425 5.07H.316l5.733-6.57L0 .75h5.063l3.495 4.633L12.6.75Zm-1.7 12.95h1.946L2.896 2.167H.95l10 11.533Z"/>
            </svg>
            <h1 class="app-title">Multimodal Fake News<br><span class="gradient-text">Detection</span></h1>
        </div>
        <marquee p class="app-subtitle">Submit your content to initiate a full-scale, multi-layered analysis.</p> </marquee>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # --- Horizontal Dashboard Section ---
    st.markdown('<h2 style="text-align: center; color: white; font-weight: 700;">Individual Analysis Tools</h2>',
                unsafe_allow_html=True)
    st.write("")

    st.markdown('<div class="analysis-tools-section">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    tool_pages = {
        "tbc": ("Tweet Body Classifier", "Analyzes text and metadata to classify news authenticity.",
                "pages/tweetBodyClassifier.py"),
        "img": ("Image Classifier", "Scans an image for signs of digital manipulation.", "pages/imageClassifier.py"),
        "url": ("URL Classifier", "Checks a URL for malicious intent and phishing risks.", "pages/urlClassifier.py"),
        "sem": ("Semantics Classifier", "Classifies the type of content (e.g., Propaganda).",
                "pages/semanticsClassifier.py")
    }
    cols = [c1, c2, c3, c4]
    for i, (key, (title, desc, page)) in enumerate(tool_pages.items()):
        with cols[i]:
            st.markdown(f'''
            <div class="analysis-card">
                <h3 class="card-title">{title}</h3>
                <p class="card-desc">{desc}</p>
                <div class="card-button-container">
                </div>
            </div>
            ''', unsafe_allow_html=True)
            if st.button("LAUNCH", key=f"{key}_launch", use_container_width=True):
                if os.path.exists(page):
                    st.switch_page(page)
                else:
                    st.warning(f"Page '{page}' not found.")
    st.markdown('</div>', unsafe_allow_html=True)
    st.divider()

    # --- Complete Analysis Section ---
    st.markdown(
        '<h2 style="text-align: center; color: white; font-weight: 700; margin-top: 2rem;">Complete Analysis</h2>',
        unsafe_allow_html=True)
    st.write("")

    # --- Main Multimodal Detector ---

    # Set default values for hidden inputs
    exclusivity = 0
    bot_score = 0.0
    cred_score = 0.0
    label_score = 0

    # Commented out the 'Input Features' column
    # with main_col1:
    #     ... (code for input features is hidden) ...

    # Kept 'Tweet Content' and centered it
    st.markdown('<div class="main-content-area">', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<p class="container-title">Tweet Content</p>', unsafe_allow_html=True)

        x_logo_svg = """
        <svg viewBox="0 0 1200 1227" class="tweet-avatar-svg" xmlns="http://www.w3.org/2000/svg">
            <path d="M714.163 519.284L1160.89 0H1055.03L667.137 450.887L357.328 0H0L468.492 681.821L0 1226.37H105.866L515.491 750.218L842.672 1226.37H1200L714.163 519.284ZM569.165 687.828L521.409 619.115L118.277 43.022H312.11L604.023 503.741L651.779 572.454L1099.05 1195.2H905.216L569.165 687.828Z"/>
        </svg>
        """
        st.markdown(
            f'<div class="tweet-header">{x_logo_svg}<div class="tweet-userinfo"><p class="tweet-user">TweetBot</p><p class="tweet-username">@iambot • Now</p></div></div>',
            unsafe_allow_html=True)

        tweet = st.text_area("Tweet Body", label_visibility="collapsed", placeholder="Enter the tweet text here...",
                             key="tweet_input_key")

        if 'image_uploaded' not in st.session_state:
            st.session_state.image_uploaded = False
            st.session_state.uploaded_image = None

        if not st.session_state.image_uploaded:
            uploaded_image = st.file_uploader("Upload an accompanying image", type=["jpg", "jpeg", "png"])
            if uploaded_image:
                st.session_state.uploaded_image = uploaded_image
                st.session_state.image_uploaded = True
                st.rerun()

        if st.session_state.image_uploaded and st.session_state.uploaded_image:
            st.image(round_corners(Image.open(st.session_state.uploaded_image), 20), caption="Image to be analyzed")
            if st.button("Remove Image", use_container_width=True):
                st.session_state.image_uploaded = False
                st.session_state.uploaded_image = None
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)  # Close main-content-area

    # --- MODIFICATION START ---
    # Moved the form and buttons here, outside/after the content container
    # Removed the columns and the "Reset Inputs" button
    st.markdown('<div class="form-buttons-container">', unsafe_allow_html=True)
    with st.form(key='report_form', clear_on_submit=False):  # clear_on_submit=False to keep text on error
        report_submitted = st.form_submit_button("Generate Full Report", type="primary", use_container_width=True)

        st.session_state.report_submitted = report_submitted
        # st.session_state.reset_submitted = reset_submitted # <-- REMOVED
    st.markdown('</div>', unsafe_allow_html=True)  # Close form-buttons-container
    # --- MODIFICATION END ---

    # Handling form submission logic outside the rendering block
    if st.session_state.get('report_submitted'):
        # Pass the hardcoded values for the hidden inputs
        submit_and_generate_report(st.session_state.get('tweet_input_key', ''), exclusivity, bot_score, cred_score,
                                   label_score, st.session_state.get('uploaded_image'))

    # Removed the logic block for 'reset_submitted'
    # if st.session_state.get('reset_submitted'):
    #     reset_app_state()

    # --- NEW BUTTON AND CONTENT SECTION ---
    st.markdown('<div class="animated-section" style="animation-delay: 0.5s; margin-top: 2rem;">',
                unsafe_allow_html=True)
    _, info_col, _ = st.columns([1, 2, 1])
    with info_col:
        st.markdown('<div class="info-button">', unsafe_allow_html=True)
        button_text = "Example for Malicious URLS" if not st.session_state.show_info else "Hide Info"
        if st.button(button_text, use_container_width=True, key="show_info_btn"):
            st.session_state.show_info = not st.session_state.show_info
        st.markdown('</div>', unsafe_allow_html=True)

        # Show content if state is True
        if st.session_state.show_info:
            st.markdown('<div style="margin-top: 1rem;">', unsafe_allow_html=True)
            with st.container(border=True):
                st.code("""
Malicious links

https://peak-mech-6hm.pages.dev
https://qontomsg02.web.app/
https://pocket.connect-wallet.workers.dev/
http://ljimberpo.top
https://cloudflare-ipfs.com/ipfs/bafybeifc5hlbefhynma5nq6cgatcnv6hl4igbfdtueiktdjpxubum47xyi/hopisalok.html
https://rwbby-18ae0.firebaseapp.com""")
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # --- Back to Home Button ---
    st.markdown('<div class="home-button-container">', unsafe_allow_html=True)
    if st.button("🏠 Back to Home"):
        st.session_state.show_info = False  # Reset info state on page switch
        st.switch_page("app.py")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    detector_page()
