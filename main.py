import streamlit as st
import numpy as np
from PIL import Image

from neqr_encoding import NEQREncoder
from embedding import QuantumSteganography
from extraction import MessageExtractor
from utils import ImageProcessor

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Quantum Steganography", layout="wide")

# ---------------- STYLES ----------------
st.markdown("""
<style>
.hero {
  background: linear-gradient(135deg, #00e5ff 0%, #00ff9c 100%);
  color: #001018;
  border-radius: 16px;
  padding: 1.5rem;
  margin-bottom: 1rem;
}

.glass {
  background: rgba(255,255,255,0.05);
  border-radius: 12px;
  padding: 1rem;
  margin-bottom: 1rem;
}

.section-title {
  font-size: 1.4rem;
  margin-bottom: 0.5rem;
}

.sub-title {
  font-size: 1.1rem;
  margin-top: 0.8rem;
  margin-bottom: 0.3rem;
  font-weight: 600;
}
</style>

<div class="hero">
<h1>🔐 Quantum Image Steganography</h1>
<p>NEQR Representation • LSB Embedding • Visualization</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------
if "original_image" not in st.session_state:
    st.session_state.original_image = None
if "stego_image" not in st.session_state:
    st.session_state.stego_image = None
if "message" not in st.session_state:
    st.session_state.message = ""

# ---------------- SIDEBAR ----------------
image_size = st.sidebar.radio("Image Size", [2, 4])

# ---------------- STEP 1 ----------------
st.markdown('<div class="glass">', unsafe_allow_html=True)
st.markdown('<div class="section-title">📸 Step 1: Image Input</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    uploaded = st.file_uploader("Upload Image")
    if uploaded:
        img = Image.open(uploaded)
        arr = np.array(img)
        arr = ImageProcessor.resize_to_grid(arr, image_size)
        st.session_state.original_image = arr

with col2:
    if st.button("Use Test Image"):
        st.session_state.original_image = ImageProcessor.create_test_image(image_size)

if st.session_state.original_image is not None:
    st.markdown('<div class="sub-title">Original Image</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.image(st.session_state.original_image, width=260)

    with c2:
        st.code(np.array2string(st.session_state.original_image))

st.markdown('</div>', unsafe_allow_html=True)

# ---------------- STEP 2 ----------------
st.markdown('<div class="glass">', unsafe_allow_html=True)
st.markdown('<div class="section-title">🔐 Step 2: Embed Message</div>', unsafe_allow_html=True)

if st.session_state.original_image is not None:

    msg = st.text_input("Enter message", value="Hi")

    if st.button("Embed"):
        stego = QuantumSteganography(image_size)
        stego_img, info = stego.embed_message(st.session_state.original_image, msg)

        st.session_state.stego_image = stego_img
        st.session_state.message = msg
        st.session_state.embedding_info = info

    if st.session_state.stego_image is not None:

        st.markdown('<div class="sub-title">Embedding Result</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)

        with c1:
            st.image(st.session_state.original_image, width=260)
            st.caption("Original")

        with c2:
            st.image(st.session_state.stego_image, width=260)
            st.caption("Stego (LSB modified)")

st.markdown('</div>', unsafe_allow_html=True)

# ---------------- STEP 3 ----------------
st.markdown('<div class="glass">', unsafe_allow_html=True)
st.markdown('<div class="section-title">⚛️ Step 3: Quantum Circuit</div>', unsafe_allow_html=True)

if st.session_state.original_image is not None:

    if st.button("Generate Circuit"):
        encoder = NEQREncoder(image_size)
        qc = encoder.create_neqr_circuit(st.session_state.original_image)

        st.markdown('<div class="sub-title">Circuit Diagram</div>', unsafe_allow_html=True)

        try:
            fig = qc.draw(output='mpl')
            st.pyplot(fig)
        except:
            st.code(qc.draw())

st.markdown('</div>', unsafe_allow_html=True)

# ---------------- STEP 4 ----------------
st.markdown('<div class="glass">', unsafe_allow_html=True)
st.markdown('<div class="section-title">🔓 Step 4: Extract Message</div>', unsafe_allow_html=True)

if st.session_state.stego_image is not None:

    if st.button("Extract"):
        extractor = MessageExtractor(image_size)
        result = extractor.extract_with_analysis(st.session_state.stego_image)

        st.markdown('<div class="sub-title">Extraction Result</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("**Original Message**")
            st.code(st.session_state.message)

        with c2:
            st.markdown("**Extracted Message**")
            st.code(result['message'])

        if result['message'] == st.session_state.message:
            st.success("✔ Perfect Match")
        else:
            st.error("❌ Mismatch")

st.markdown('</div>', unsafe_allow_html=True)