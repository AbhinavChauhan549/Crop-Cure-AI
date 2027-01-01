"""
Streamlit frontend for Crop Cure AI - AI Plant Disease Diagnosis.
"""

import streamlit as st
import os
import sys
from pathlib import Path
from PIL import Image
import io

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.model.inference import load_predictor, Predictor
from src.agent.nodes import diagnose as diagnose_node, retrieve_knowledge as retrieve_knowledge_node, generate_advice as generate_advice_node, request_clearer as request_clearer_node, escalate as escalate_node
from src.agent.state import State, initial_state
from config import load_config


# Page configuration
st.set_page_config(
    page_title="Crop Cure AI - AI Plant Disease Diagnosis",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #555;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-box {
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .healthy-result {
        background-color: #E8F5E9;
        border: 2px solid #4CAF50;
    }
    .disease-result {
        background-color: #FFF3E0;
        border: 2px solid #FF9800;
    }
    .critical-result {
        background-color: #FFEBEE;
        border: 2px solid #F44336;
    }
    .low-confidence {
        background-color: #E3F2FD;
        border: 2px solid #2196F3;
    }
    .confidence-bar {
        height: 20px;
        border-radius: 10px;
        background: linear-gradient(90deg, #F44336, #FF9800, #4CAF50);
    }
    .advice-section {
        background-color: #F5F5F5;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
    .source-tag {
        display: inline-block;
        background-color: #E0E0E0;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.8rem;
        margin: 0.25rem;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_predictor():
    """Load the disease predictor (cached)."""
    try:
        return load_predictor(
            model_path="models/efficientnetb0_plantvillage.h5",
            labels_path="config/class_labels.json",
            threshold=0.7
        )
    except Exception as e:
        st.error(f"Failed to load model: {e}")
        return None


@st.cache_resource
def get_config():
    """Load configuration."""
    try:
        import yaml
        with open("config/settings.yaml", 'r') as f:
            return yaml.safe_load(f)
    except Exception:
        return {}


def display_prediction_result(prediction, meets_threshold):
    """Display the prediction result with confidence."""
    is_healthy = prediction['is_healthy']
    confidence = prediction['confidence']
    disease = prediction['disease']
    crop = prediction['crop']

    # Determine result box class
    if not meets_threshold:
        box_class = "low-confidence"
        icon = "⚠️"
        title = "Low Confidence - Need Clearer Photo"
    elif is_healthy:
        box_class = "healthy-result"
        icon = "✅"
        title = "Healthy Plant Detected"
    elif confidence > 0.9:
        box_class = "critical-result"
        icon = "🔴"
        title = "High Confidence Diagnosis"
    else:
        box_class = "disease-result"
        icon = "🟠"
        title = "Disease Detected"

    st.markdown(f"""
    <div class="result-box {box_class}">
        <h3>{icon} {title}</h3>
        <p><strong>Crop:</strong> {crop}</p>
        <p><strong>Condition:</strong> {disease}</p>
        <p><strong>Confidence:</strong> {confidence:.1%}</p>
    </div>
    """, unsafe_allow_html=True)

    # Confidence bar
    st.markdown("**Confidence Level:**")
    st.progress(confidence)

    # Show all predictions
    with st.expander("View all predictions"):
        for i, pred in enumerate(prediction.get('all_predictions', [])):
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"{pred['crop']} - {pred['disease']}")
            with col2:
                st.write(f"{pred['confidence']:.1%}")
            with col3:
                if pred['is_healthy']:
                    st.write("✅ Healthy")


def display_treatment_advice(advice):
    """Display structured treatment advice."""
    if not advice:
        return

    st.markdown("---")
    st.markdown("## 📋 Treatment Advice")

    # Severity badge
    severity_colors = {
        'low': '🟢 Low',
        'moderate': '🟡 Moderate',
        'high': '🟠 High',
        'critical': '🔴 Critical'
    }
    severity = advice.severity.value if hasattr(advice.severity, 'value') else str(advice.severity)
    st.markdown(f"**Severity:** {severity_colors.get(severity.lower(), severity)}")

    # Summary
    st.markdown(f"**Summary:** {advice.summary}")

    # Create tabs for different sections
    tabs = st.tabs(["🌿 Organic", "🧪 Chemical", "🛡️ Prevention", "📚 Sources"])

    with tabs[0]:
        if advice.organic_options:
            for opt in advice.organic_options:
                st.markdown(f"- {opt}")
        else:
            st.info("No specific organic options listed.")

    with tabs[1]:
        if advice.chemical_options:
            for opt in advice.chemical_options:
                st.markdown(f"- {opt}")
        else:
            st.info("No specific chemical options listed.")

    with tabs[2]:
        if advice.prevention:
            for prev in advice.prevention:
                st.markdown(f"- {prev}")
        else:
            st.info("No specific prevention measures listed.")

    with tabs[3]:
        if advice.sources:
            for src in advice.sources:
                st.markdown(f'<span class="source-tag">{src}</span>', unsafe_allow_html=True)
        else:
            st.info("Sources not available.")

    # When to consult expert
    st.markdown("---")
    st.markdown("### 👨‍🌾 When to Consult an Expert")
    st.warning(advice.when_to_consult_expert)


def display_low_confidence_message():
    """Display message for low confidence predictions."""
    st.markdown("""
    <div class="result-box low-confidence">
        <h3>⚠️ Low Confidence Diagnosis</h3>
        <p>The AI model is not confident enough in its prediction. This could be due to:</p>
        <ul>
            <li>Poor image quality or lighting</li>
            <li>Multiple leaves or overlapping foliage</li>
            <li>Early stage disease (subtle symptoms)</li>
            <li>Uncommon disease not well-represented in training</li>
        </ul>
        <p><strong>Please try:</strong></p>
        <ul>
            <li>Taking a clearer photo in good natural light</li>
            <li>Focusing on a single affected leaf</li>
            <li>Avoiding shadows and glare</li>
            <li>Including both healthy and affected tissue</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main Streamlit application."""
    config = get_config()
    ui_config = config.get('ui', {})

    # Header
    st.markdown(f'<h1 class="main-header">{ui_config.get("title", "Crop Cure AI")}</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Plant Disease Diagnosis & Treatment Advisory</p>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("## 📸 Upload Leaf Photo")

        uploaded_file = st.file_uploader(
            "Choose a leaf image",
            type=ui_config.get('allowed_types', ["jpg", "jpeg", "png", "webp"]),
            help="Upload a clear photo of a single leaf"
        )

        st.markdown("---")
        st.markdown("### 🌾 Optional Context")

        crop_hint = st.selectbox(
            "Crop type (optional)",
            ["Auto-detect", "Apple", "Tomato", "Potato", "Corn", "Grape", "Pepper", "Other"],
            help="Helps improve diagnosis accuracy"
        )

        location_hint = st.text_input(
            "Location (optional)",
            placeholder="e.g., California, USA",
            help="Regional disease prevalence"
        )

        confidence_threshold = st.slider(
            "Confidence Threshold",
            0.5, 0.95, 0.7, 0.05,
            help="Minimum confidence for diagnosis"
        )

        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.info(
            "Crop Cure AI uses an EfficientNetB0 model trained on PlantVillage dataset "
            "(38 crop-disease classes) combined with a RAG agent that retrieves "
            "treatment advice from trusted agricultural sources."
        )

        st.markdown("### 📊 Model Info")
        st.caption("Classes: 38 (PlantVillage)")
        st.caption("Architecture: EfficientNetB0")
        st.caption("Input: 224×224 RGB")

    # Main content area
    if uploaded_file is not None:
        # Display uploaded image
        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown("### 📷 Uploaded Image")
            image = Image.open(uploaded_file)
            st.image(image, use_container_width=True)

            # Image info
            st.caption(f"Size: {image.size[0]}×{image.size[1]} | Mode: {image.mode}")

        with col2:
            st.markdown("### 🔬 Diagnosis")

            # Convert image to bytes
            img_bytes = io.BytesIO()
            image.save(img_bytes, format=image.format or 'JPEG')
            img_bytes = img_bytes.getvalue()

            # Run diagnosis
            if st.button("🔍 Diagnose", type="primary", use_container_width=True):
                with st.spinner("Analyzing leaf image..."):
                    try:
                        predictor = get_predictor()

                        if predictor is None:
                            st.error("Model not available. Please check model files.")
                            return

                        # Get prediction
                        result = predictor.predict_top(img_bytes)
                        prediction = result['prediction']
                        meets_threshold = result['confident']

                        # Display prediction
                        display_prediction_result(prediction, meets_threshold)

                        if not meets_threshold:
                            display_low_confidence_message()
                        else:
                            # Run full agent pipeline for treatment advice
                            with st.spinner("Retrieving treatment advice..."):
                                crop_hint_val = None if crop_hint == "Auto-detect" else crop_hint
                                location_hint_val = location_hint if location_hint else None

                                # Run the 5-node LangGraph pipeline
                                state = State(
                                    image_bytes=img_bytes,
                                    crop_hint=crop_hint_val,
                                    location_hint=location_hint_val,
                                    threshold=confidence_threshold,
                                    needs_clearer=False,
                                    messages=[]
                                )

                                # Node 1: Diagnose
                                state = diagnose_node(state)
                                if state.get('error'):
                                    st.error(f"Diagnosis failed: {state['error']}")
                                elif state.get('needs_clearer'):
                                    display_low_confidence_message()
                                else:
                                    # Node 2: Retrieve knowledge
                                    state = retrieve_knowledge_node(state)
                                    # Node 3: Generate advice
                                    state = generate_advice_node(state)
                                    # Node 4: Check if escalation needed
                                    state = escalate_node(state)
                                    # Extract advice from final state
                                    advice = state.get('advice')
                                    if advice:
                                        display_treatment_advice(advice)
                                    else:
                                        st.info("Treatment advice not available for this condition.")

                    except Exception as e:
                        st.error(f"Diagnosis failed: {str(e)}")
                        st.exception(e)

    else:
        # Welcome screen
        st.markdown("""
        <div style="text-align: center; padding: 3rem;">
            <h2>🌱 Welcome to Crop Cure AI</h2>
            <p style="font-size: 1.2rem; color: #666; max-width: 600px; margin: 0 auto;">
                Upload a photo of a plant leaf to get an AI-powered disease diagnosis
                and personalized treatment recommendations.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Features
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            ### 🎯 Accurate Diagnosis
            EfficientNetB0 model trained on 38 plant disease classes from PlantVillage dataset.
            """)

        with col2:
            st.markdown("""
            ### 📚 Evidence-Based Advice
            Treatment recommendations retrieved from trusted agricultural extension sources.
            """)

        with col3:
            st.markdown("""
            ### 🛡️ Practical Solutions
            Both organic and chemical options with prevention strategies for sustainable farming.
            """)

        # Supported crops
        st.markdown("---")
        st.markdown("### 🌿 Supported Crops & Diseases")
        st.caption("The model recognizes 38 crop-disease combinations including:")

        crops = {
            "Apple": ["Apple Scab", "Black Rot", "Cedar Apple Rust", "Healthy"],
            "Tomato": ["Bacterial Spot", "Early Blight", "Late Blight", "Leaf Mold", "Septoria Leaf Spot", "Spider Mites", "Target Spot", "Yellow Leaf Curl Virus", "Mosaic Virus", "Healthy"],
            "Potato": ["Early Blight", "Late Blight", "Healthy"],
            "Corn": ["Cercospora Leaf Spot", "Common Rust", "Northern Leaf Blight", "Healthy"],
            "Grape": ["Black Rot", "Esca (Black Measles)", "Leaf Blight", "Healthy"],
            "Pepper": ["Bacterial Spot", "Healthy"]
        }

        for crop, diseases in crops.items():
            with st.expander(f"{crop} ({len(diseases)} classes)"):
                st.write(", ".join(diseases))


if __name__ == "__main__":
    main()