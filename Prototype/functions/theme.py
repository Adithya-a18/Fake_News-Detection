import streamlit as st
import os

def apply_theme():
    """Loads the central CSS file and applies it to the page."""
    css_file_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'style.css')
    with open(css_file_path) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
