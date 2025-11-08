import io
import os
import time
from datetime import datetime

import streamlit as st
from PIL import Image

from model import load_model, predict, DEFAULT_LABELS
from supabase_client import init_supabase, insert_prediction, get_history

# configuration via env
MODEL_PATH = os.getenv("MODEL_PATH", "grape_disease_model.pth")
LABELS = os.getenv("LABELS_JSON", None)


@st.cache_resource
def get_model():
    import torch as _torch
    device = _torch.device("cpu")
    model, labels = load_model(MODEL_PATH, labels=None, device=device)
    return model, labels


def apply_minimal_css():
    """Apply minimal, clean CSS with simple solid colors"""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* ============================================
       GLOBAL STYLES
       ============================================ */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    html, body, [class*="css"] {
        font-size: 16px;
        line-height: 1.6;
    }
    
    /* Main Background - Simple Solid */
    .stApp {
        background: #F8F9FA;
    }
    
    .main .block-container {
        max-width: 1200px;
        padding: 3rem 2rem;
    }
    
    /* ============================================
       TYPOGRAPHY
       ============================================ */
    h1 {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1A202C;
        margin-bottom: 0.5rem;
    }
    
    h2 {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2D3748;
        margin-bottom: 1rem;
    }
    
    h3 {
        font-size: 1.125rem;
        font-weight: 600;
        color: #4A5568;
        margin-bottom: 0.75rem;
    }
    
    p, .stMarkdown {
        color: #718096;
        font-weight: 400;
    }
    
    /* ============================================
       CARDS
       ============================================ */
    .minimal-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 2rem;
        margin: 1.5rem 0;
        border: 1px solid #E2E8F0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        transition: all 0.25s ease;
    }
    
    .minimal-card:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        transform: translateY(-2px);
    }
    
    /* ============================================
       HEADER
       ============================================ */
    .minimal-header {
        text-align: center;
        margin-bottom: 3rem;
    }
    
    .minimal-logo {
        font-size: 2.5rem;
        font-weight: 700;
        color: #6B46C1;
        margin-bottom: 0.5rem;
    }
    
    .minimal-subtitle {
        font-size: 1rem;
        color: #718096;
        font-weight: 400;
    }
    
    .minimal-divider {
        width: 60px;
        height: 2px;
        background: #6B46C1;
        margin: 1rem auto;
    }
    
    /* ============================================
       UPLOAD SECTION
       ============================================ */
    .stFileUploader {
        border: 2px dashed #CBD5E0;
        border-radius: 8px;
        padding: 2rem;
        background: #F7FAFC;
        transition: all 0.25s ease;
    }
    
    .stFileUploader:hover {
        border-color: #6B46C1;
        background: #FFFFFF;
    }
    
    .upload-helper {
        text-align: center;
        font-size: 0.875rem;
        color: #A0AEC0;
        margin-top: 0.75rem;
    }
    
    /* ============================================
       IMAGE PREVIEW
       ============================================ */
    .image-preview-container {
        display: flex;
        justify-content: center;
        margin: 2rem 0;
    }
    
    .image-preview-container img {
        max-width: 480px;
        width: 100%;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    }
    
    /* ============================================
       RESULT PILLS
       ============================================ */
    .result-pill {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .result-pill.healthy {
        background: #48BB78;
        color: #FFFFFF;
    }
    
    .result-pill.disease {
        background: #F56565;
        color: #FFFFFF;
    }
    
    .result-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1A202C;
        margin: 1rem 0;
    }
    
    .result-summary {
        font-size: 1rem;
        color: #718096;
        line-height: 1.7;
        margin-bottom: 1.5rem;
    }
    
    /* ============================================
       EXPANDER
       ============================================ */
    .streamlit-expanderHeader {
        background: #F7FAFC;
        border-radius: 6px;
        border: 1px solid #E2E8F0;
        font-weight: 500;
        color: #4A5568 !important;
        padding: 0.75rem 1rem;
    }
    
    .streamlit-expanderHeader:hover {
        background: #EDF2F7;
    }
    
    /* ============================================
       SIDEBAR
       ============================================ */
    section[data-testid="stSidebar"] {
        background: #FFFFFF;
        border-left: 1px solid #E2E8F0;
        width: 320px !important;
        padding: 2rem 1rem;
    }
    
    .sidebar-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1A202C;
        margin-bottom: 1.5rem;
        padding-bottom: 0.75rem;
        border-bottom: 2px solid #E2E8F0;
    }
    
    .history-item {
        background: #F7FAFC;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid #E2E8F0;
        transition: all 0.2s ease;
    }
    
    .history-item:hover {
        background: #FFFFFF;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    }
    
    .history-item img {
        width: 100%;
        border-radius: 6px;
        margin-bottom: 0.75rem;
        border: 1px solid #E2E8F0;
    }
    
    .history-label {
        font-size: 0.875rem;
        font-weight: 600;
        color: #1A202C;
        margin-bottom: 0.25rem;
    }
    
    .history-timestamp {
        font-size: 0.75rem;
        color: #A0AEC0;
    }
    
    /* ============================================
       BUTTONS
       ============================================ */
    .stButton > button {
        background: #6B46C1;
        color: #FFFFFF;
        border: none;
        border-radius: 6px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: #553C9A;
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(107, 70, 193, 0.3);
    }
    
    /* ============================================
       ALERTS
       ============================================ */
    .stAlert {
        border-radius: 6px;
        border: 1px solid;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .stSuccess {
        background: #F0FFF4;
        border-color: #9AE6B4;
        color: #22543D;
    }
    
    .stInfo {
        background: #EBF8FF;
        border-color: #90CDF4;
        color: #2C5282;
    }
    
    .stWarning {
        background: #FFFAF0;
        border-color: #FBD38D;
        color: #7C2D12;
    }
    
    .stError {
        background: #FFF5F5;
        border-color: #FEB2B2;
        color: #742A2A;
    }
    
    /* ============================================
       SPINNER
       ============================================ */
    .stSpinner > div {
        border-color: #6B46C1 !important;
        border-right-color: transparent !important;
    }
    
    /* ============================================
       SCROLLBAR
       ============================================ */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #F7FAFC;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #CBD5E0;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #A0AEC0;
    }
    
    /* ============================================
       RESPONSIVE
       ============================================ */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 2rem 1rem;
        }
        
        h1 {
            font-size: 2rem;
        }
        
        .minimal-card {
            padding: 1.5rem;
        }
        
        section[data-testid="stSidebar"] {
            width: 100% !important;
        }
    }
    
    /* ============================================
       ACCESSIBILITY
       ============================================ */
    *:focus-visible {
        outline: 2px solid #6B46C1;
        outline-offset: 2px;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    .text-center {
        text-align: center;
    }
    
    .text-muted {
        color: #A0AEC0;
        font-size: 0.875rem;
    }
    </style>
    """, unsafe_allow_html=True)


def main():
    st.set_page_config(
        page_title="Grape Leaf Disease Detector",
        page_icon="🍇",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply minimal CSS
    apply_minimal_css()
    
    # ============================================
    # SIDEBAR - History Panel
    # ============================================
    with st.sidebar:
        st.markdown('<div class="sidebar-title">📜 History</div>', unsafe_allow_html=True)
        
        supabase = init_supabase()
        if supabase:
            rows = get_history(supabase, limit=15)
            if rows:
                for r in rows:
                    disease_name = r.get('disease', 'Unknown')
                    timestamp = r.get('timestamp', time.time())
                    dt = datetime.fromtimestamp(timestamp)
                    
                    st.markdown('<div class="history-item">', unsafe_allow_html=True)
                    
                    # Display image if available
                    if r.get("image_url"):
                        st.image(r.get("image_url"), width='stretch')
                    elif r.get("image_b64"):
                        import base64
                        b = base64.b64decode(r.get("image_b64"))
                        st.image(b, width='stretch')
                    
                    st.markdown(f'<div class="history-label">{disease_name}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="history-timestamp">{dt.strftime("%b %d, %I:%M %p")}</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<p class="text-muted text-center">No history yet</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p class="text-muted text-center">Configure Supabase to enable history</p>', unsafe_allow_html=True)
    
    # ============================================
    # MAIN CONTENT
    # ============================================
    
    # Header
    st.markdown("""
    <div class="minimal-header">
        <div class="minimal-logo">🍇 Grape Disease Detector</div>
        <div class="minimal-subtitle">AI-powered leaf analysis and treatment recommendations</div>
        <div class="minimal-divider"></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Upload Section
    st.markdown('<div class="minimal-card">', unsafe_allow_html=True)
    st.markdown("### Upload Image")
    st.markdown('<p class="text-muted">Upload a clear photo of a grape leaf for disease detection</p>', unsafe_allow_html=True)
    
    uploaded = st.file_uploader(
        "Choose an image",
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )
    
    st.markdown('<div class="upload-helper">Supported formats: PNG, JPG, JPEG • Max size: 10MB</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Image Preview and Results
    if uploaded is not None:
        image_bytes = uploaded.read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        # Image Preview Card
        st.markdown('<div class="minimal-card">', unsafe_allow_html=True)
        st.markdown("### Image Preview")
        st.markdown('<div class="image-preview-container">', unsafe_allow_html=True)
        st.image(image, width='stretch')
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Detection
        with st.spinner('Analyzing leaf...'):
            time.sleep(0.3)
            model, labels = get_model()
            res = predict(model, image_bytes, labels)
        
        name = res["disease"]
        conf = res["confidence"]
        ts = datetime.fromtimestamp(res["timestamp"]) if "timestamp" in res else datetime.now()
        
        # Results Card
        is_healthy = name.lower() == "healthy"
        pill_class = "healthy" if is_healthy else "disease"
        
        st.markdown('<div class="minimal-card">', unsafe_allow_html=True)
        st.markdown("### Detection Result")
        
        st.markdown(f'<span class="result-pill {pill_class}">{name}</span>', unsafe_allow_html=True)
        st.markdown(f'<div class="result-title">{name}</div>', unsafe_allow_html=True)
        
        if is_healthy:
            st.markdown("""
            <div class="result-summary">
                The grape leaf appears to be in good health. Continue regular monitoring 
                and maintain current care practices to ensure optimal plant health.
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("💡 Maintenance Tips"):
                st.markdown("""
                - Monitor leaves weekly for early signs of disease
                - Maintain consistent watering schedule
                - Ensure adequate sunlight exposure (6-8 hours daily)
                - Prune regularly to improve air circulation
                - Keep area clean and free of fallen debris
                """)
        else:
            st.markdown(f"""
            <div class="result-summary">
                Disease detected: <strong>{name}</strong>. Immediate attention recommended 
                to prevent spread and minimize crop damage.
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Save to Supabase
        supabase = init_supabase()
        if supabase:
            with st.spinner("Saving to history..."):
                out = insert_prediction(supabase, name, conf, int(res["timestamp"]), image_bytes, image_name=None)
                if out.get("status") == "ok":
                    st.success("✓ Saved to history")
                else:
                    error = out.get("error", "Unknown error")
                    
                    if "not found" in error.lower() or "PGRST204" in error:
                        st.error("Database setup required")
                        with st.expander("Setup Instructions"):
                            st.markdown("""
                            1. Open Supabase Dashboard → SQL Editor
                            2. Create a new query
                            3. Copy contents of `setup_supabase_table.sql`
                            4. Execute the query
                            5. Refresh this page
                            """)
                    else:
                        st.warning(f"Could not save: {error}")


if __name__ == "__main__":
    main()
