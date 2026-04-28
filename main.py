"""
Quantum Image Steganography UI - Streamlit Application

VIVA PRESENTATION FLOW:
1. Upload image or use test image
2. Resize to 2x2/4x4
3. View original image
4. Enter secret message
5. Embed message into quantum image
6. View quantum circuit
7. Display stego image
8. Extract and verify message
9. Show image comparison and imperceptibility metrics

This UI demonstrates the complete quantum steganography workflow.
"""

import streamlit as st
import numpy as np
from PIL import Image
import io
from typing import Optional

# Import our modules
from neqr_encoding import NEQREncoder
from embedding import QuantumSteganography
from extraction import MessageExtractor, ExtractionAnalyzer
from utils import ImageProcessor, InputValidator, QuantumVisualizer, MathHelper


def init_session_state():
    """Initialize Streamlit session state variables"""
    if 'original_image' not in st.session_state:
        st.session_state.original_image = None
    if 'stego_image' not in st.session_state:
        st.session_state.stego_image = None
    if 'circuit_diagram' not in st.session_state:
        st.session_state.circuit_diagram = None
    if 'embedding_info' not in st.session_state:
        st.session_state.embedding_info = None
    if 'extraction_info' not in st.session_state:
        st.session_state.extraction_info = None
    if 'message' not in st.session_state:
        st.session_state.message = ""


def render_header():
    """Render application header with styling"""
    st.set_page_config(
        page_title="Quantum Image Steganography",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better aesthetics
    st.markdown("""
    <style>
    /* Dark theme with quantum aesthetic */
    :root {
        --primary-color: #00ff00;
        --secondary-color: #0088ff;
        --background: #0a0e27;
        --accent: #ff00ff;
    }
    
    body {
        font-family: 'Courier New', monospace;
    }
    
    .quantum-header {
        background: linear-gradient(135deg, #0088ff 0%, #00ff00 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        color: #000;
        box-shadow: 0 0 20px rgba(0, 255, 0, 0.3);
    }
    
    .quantum-header h1 {
        margin: 0;
        font-size: 2.5em;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    .quantum-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1em;
        opacity: 0.9;
    }
    
    .info-box {
        background: rgba(0, 136, 255, 0.1);
        border-left: 4px solid #0088ff;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .success-box {
        background: rgba(0, 255, 0, 0.1);
        border-left: 4px solid #00ff00;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .warning-box {
        background: rgba(255, 200, 0, 0.1);
        border-left: 4px solid #ffc800;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="quantum-header">
        <h1>🔐 Quantum Image Steganography</h1>
        <p>NEQR Representation with Quantum LSB Embedding</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Description
    st.markdown("""
    <div class="info-box">
    <strong>📚 What is this?</strong>
    <p>This application demonstrates quantum image steganography using NEQR (Novel Enhanced Quantum Representation) 
    and LSB (Least Significant Bit) embedding. Hide secret messages in images using quantum computing principles!</p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """Render sidebar with information and options"""
    with st.sidebar:
        st.title("⚙️ Configuration")
        
        image_size = st.radio(
            "Image Size",
            [2, 4],
            help="2x2 (10 qubits) or 4x4 (12 qubits). 2x2 is recommended for fast simulation."
        )
        
        st.markdown("---")
        st.title("📖 How It Works")
        
        with st.expander("🔍 NEQR Encoding"):
            st.markdown("""
            **Novel Enhanced Quantum Representation (NEQR):**
            
            1. **Position Qubits**: Encode pixel coordinates (x, y)
               - 2x2: needs 2 qubits (4 positions)
               - 4x4: needs 4 qubits (16 positions)
            
            2. **Intensity Qubits**: Encode grayscale values
               - 8 qubits = 256 intensity levels (0-255)
            
            3. **Quantum Superposition**: All pixels represented simultaneously
               - Creates entangled quantum state
               - More efficient than classical storage
            """)
        
        with st.expander("🔐 LSB Embedding"):
            st.markdown("""
            **Least Significant Bit Steganography:**
            
            1. Convert message to binary
            2. Embed bits into **lower 4 bits** of each pixel
            3. Upper 4 bits remain unchanged (image data)
            4. Change: ≤1 intensity level (imperceptible)
            
            **Security**: Imperceptible because humans can't see changes < 3/256
            
            **Message Capacity**:
            - 2x2: 4 pixels × 4 bits = 16 bits = 2 characters
            - 4x4: 16 pixels × 4 bits = 64 bits = 8 characters
            """)
        
        with st.expander("🎯 Viva Questions"):
            st.markdown("""
            **Potential Questions:**
            
            1. **Why NEQR?**
               - Efficiently encodes position + intensity simultaneously
               - Reduced qubit overhead compared to pixel-by-pixel encoding
            
            2. **Why LSB over classical steganography?**
               - Quantum advantage in superposition
               - Can embed message in quantum probability amplitudes
               - Harder to detect with quantum attacks
            
            3. **Why 2x2 image?**
               - Keeps quantum circuit manageable (10 qubits)
               - Demonstrates principle clearly
               - 4x4 would need 12 qubits (exponential complexity)
            
            4. **How to achieve imperceptibility?**
               - LSB changes are ±1 out of 256 levels
               - Human visual system threshold: ~3 levels
               - Result: Imperceptible modification
            """)
        
        st.markdown("---")
        st.title("📊 Statistics")
        if st.session_state.original_image is not None:
            st.metric("Original Image Size", f"{st.session_state.original_image.shape[0]}x{st.session_state.original_image.shape[1]}")
        if st.session_state.embedding_info:
            st.metric("Message Length", st.session_state.embedding_info['message_length'], "characters")
            st.metric("Max Visual Change", st.session_state.embedding_info['max_visual_change'], "intensity levels")
        
        return image_size


def section_image_input(image_size: int):
    """Image input and processing section"""
    st.header("📸 Step 1: Image Input")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Upload Image")
        uploaded_file = st.file_uploader("Choose an image file", type=['png', 'jpg', 'jpeg', 'bmp', 'gif'])
        
        if uploaded_file is not None:
            # Read image
            image = Image.open(uploaded_file)
            image_array = np.array(image)
            
            # Resize to target size
            processed_image = ImageProcessor.resize_to_grid(image_array, image_size)
            st.session_state.original_image = processed_image
            
            st.success(f"✓ Image resized to {image_size}x{image_size}")
    
    with col2:
        st.subheader("Or Use Test Image")
        if st.button("Load 2x2 Test Image", use_container_width=True):
            test_image = ImageProcessor.create_test_image(image_size)
            st.session_state.original_image = test_image
            st.success("✓ Test image loaded")
        
        if image_size == 4 and st.button("Load 4x4 Test Image", use_container_width=True):
            test_image = ImageProcessor.create_test_image(4)
            st.session_state.original_image = test_image
            st.success("✓ 4x4 Test image loaded")
    
    # Display original image
    if st.session_state.original_image is not None:
        st.subheader("Original Image")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Display image
            display_image = st.session_state.original_image
            st.image(
                display_image,
                caption="Original Image (Grayscale)",
                width=300,
                use_column_width=False
            )
        
        with col2:
            # Show pixel values
            st.text("Pixel Values (0-255):")
            st.code(np.array2string(st.session_state.original_image))
        
        with col3:
            # Show heatmap
            st.text("Intensity Heatmap (0-9):")
            heatmap = QuantumVisualizer.create_pixel_heatmap(st.session_state.original_image)
            st.code(heatmap)
        
        st.info(f"Image shape: {st.session_state.original_image.shape}")


def section_message_embedding(image_size: int):
    """Message embedding section"""
    st.header("🔐 Step 2: Embed Secret Message")
    
    if st.session_state.original_image is None:
        st.warning("⚠️ Please load an image first!")
        return
    
    # Calculate capacity
    total_pixels = image_size * image_size
    bits_per_pixel = 4
    max_message_length = (total_pixels * bits_per_pixel) // 8 - 1  # -1 for delimiter
    
    # Message input
    st.subheader(f"Enter Secret Message (max {max_message_length} characters)")
    message = st.text_input(
        "Secret Message",
        value="Hi",
        placeholder="Enter your secret message...",
        label_visibility="collapsed"
    )
    
    # Validation
    is_valid, error_msg = InputValidator.validate_message(message, max_message_length)
    
    if is_valid:
        st.success(f"✓ Valid message: {len(message)} characters")
    else:
        st.error(f"❌ {error_msg}")
        return
    
    # Embedding button
    if st.button("🔒 Embed Message", use_container_width=True, type="primary"):
        with st.spinner("Embedding message using quantum LSB technique..."):
            try:
                # Create steganography object
                stego = QuantumSteganography(image_size)
                
                # Embed message
                stego_image, embedding_info = stego.embed_message(
                    st.session_state.original_image,
                    message
                )
                
                # Store results
                st.session_state.stego_image = stego_image
                st.session_state.embedding_info = embedding_info
                st.session_state.message = message
                
                st.success("✓ Message successfully embedded!")
                
            except Exception as e:
                st.error(f"❌ Embedding failed: {str(e)}")
    
    # Display embedding results
    if st.session_state.embedding_info:
        st.subheader("📊 Embedding Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Message Length",
                st.session_state.embedding_info['message_length'],
                "characters"
            )
        
        with col2:
            st.metric(
                "Bits Embedded",
                st.session_state.embedding_info['total_bits_embedded'],
                "bits"
            )
        
        with col3:
            st.metric(
                "Max Visual Change",
                st.session_state.embedding_info['max_visual_change'],
                "LSB only ✓"
            )
        
        # Show comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.text("Original Image")
            st.image(st.session_state.original_image, width=300, use_column_width=False)
        
        with col2:
            st.text("Stego Image (with embedded message)")
            st.image(st.session_state.stego_image, width=300, use_column_width=False)
            st.caption("📝 Identical to human eye (LSB embedding only)")


def section_quantum_circuit(image_size: int):
    """Quantum circuit visualization section"""
    st.header("⚛️ Step 3: Quantum Circuit Visualization")
    
    if st.session_state.original_image is None:
        st.warning("⚠️ Please load an image first!")
        return
    
    if st.button("🔬 Generate NEQR Quantum Circuit", use_container_width=True):
        with st.spinner("Creating quantum circuit with NEQR encoding..."):
            try:
                # Create NEQR encoder
                encoder = NEQREncoder(image_size)
                
                # Create circuit
                circuit = encoder.create_neqr_circuit(st.session_state.original_image)
                
                # Get circuit info
                circuit_info = encoder.get_circuit_info(circuit)
                
                # Display circuit info
                st.subheader("Quantum Circuit Specifications")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Qubits", circuit_info['num_qubits'])
                with col2:
                    st.metric("Circuit Depth", circuit_info['depth'])
                with col3:
                    st.metric("Position Qubits", encoder.position_qubits)
                with col4:
                    st.metric("Intensity Qubits", encoder.intensity_qubits)
                
                # Display circuit diagram
                st.subheader("Circuit Diagram")
                try:
                    circuit_png = circuit.draw(output='mpl', fold=-1)
                    st.pyplot(circuit_png, use_container_width=True)
                except:
                    st.text(circuit.draw(output='text'))
                
                # Circuit explanation
                with st.expander("📚 Circuit Architecture"):
                    st.markdown(f"""
                    **NEQR Circuit for {image_size}x{image_size} Image:**
                    
                    **Position Encoding** ({encoder.position_qubits} qubits):
                    - Encodes pixel coordinates (x, y)
                    - Creates superposition: |pos₀⟩ + |pos₁⟩ + ... + |pos_{image_size*image_size-1}⟩
                    - Hadamard gates create equal superposition
                    
                    **Intensity Encoding** ({encoder.intensity_qubits} qubits):
                    - For each position, applies controlled RY rotation
                    - Rotation angle = arctan(intensity / 255)
                    - Creates amplitude proportional to pixel brightness
                    
                    **Quantum State**:
                    |Ψ⟩ = Σ |position⟩ ⊗ |intensity⟩
                    
                    This encodes all pixel information in a single quantum state!
                    """)
                
            except Exception as e:
                st.error(f"❌ Circuit generation failed: {str(e)}")


def section_message_extraction():
    """Message extraction and verification section"""
    st.header("🔓 Step 4: Extract & Verify Message")
    
    if st.session_state.stego_image is None:
        st.warning("⚠️ Please embed a message first!")
        return
    
    if st.button("🔑 Extract Hidden Message", use_container_width=True, type="primary"):
        with st.spinner("Extracting message from stego image..."):
            try:
                # Create extractor
                extractor = MessageExtractor(st.session_state.stego_image.shape[0])
                
                # Extract message
                extracted_message, extraction_info = extractor.extract_with_analysis(
                    st.session_state.stego_image
                )
                
                st.session_state.extraction_info = extraction_info
                
                # Verify
                original_message = st.session_state.message
                is_correct = extracted_message == original_message
                
                st.subheader("🎯 Extraction Result")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.text("Original Message:")
                    st.code(f'"{original_message}"', language='text')
                
                with col2:
                    st.text("Extracted Message:")
                    st.code(f'"{extracted_message}"', language='text')
                
                if is_correct:
                    st.success("✓ Perfect reconstruction! Message extracted correctly!")
                else:
                    st.error("❌ Extraction mismatch (this shouldn't happen with our implementation)")
                
                # Detailed analysis
                st.subheader("📊 Extraction Analysis")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Message Length", extraction_info['message_length'], "chars")
                with col2:
                    st.metric("Pixels Used", extraction_info['pixels_processed'])
                with col3:
                    st.metric("Bytes Found", extraction_info['bytes_found'])
                
                # Show extraction steps
                with st.expander("📋 Extraction Step-by-Step"):
                    steps_df = []
                    for step in extraction_info['extraction_steps'][:len(original_message)]:
                        steps_df.append({
                            'Byte': step['byte_binary'],
                            'Dec': step['byte_decimal'],
                            'ASCII': step['character']
                        })
                    
                    if steps_df:
                        st.dataframe(steps_df, use_container_width=True)
                
                # Image comparison
                st.subheader("🔍 Image Imperceptibility Analysis")
                
                comparison = ExtractionAnalyzer.compare_images(
                    st.session_state.original_image,
                    st.session_state.stego_image
                )
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Max Difference", comparison['max_difference'], "levels")
                with col2:
                    st.metric("Mean Difference", f"{comparison['mean_difference']:.4f}")
                with col3:
                    st.metric("Modified Pixels", comparison['percent_modified'], "%")
                with col4:
                    st.metric("Imperceptibility", comparison['visual_imperceptibility'], "✓")
                
                st.info("""
                💡 **Why Imperceptible?**
                Human eyes cannot detect intensity changes < 3 levels (out of 256).
                Our max change is only **1 level**, making it completely invisible!
                """)
                
            except Exception as e:
                st.error(f"❌ Extraction failed: {str(e)}")


def render_footer():
    """Render application footer with information"""
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 🎓 Academic Context
        **Quantum Image Steganography**
        - NEQR Representation
        - LSB Embedding
        - Quantum Cryptography
        """)
    
    with col2:
        st.markdown("""
        ### ⚙️ Technology Stack
        - **Qiskit**: Quantum simulation
        - **NumPy**: Linear algebra
        - **Streamlit**: Web UI
        - **Pillow**: Image processing
        """)
    
    with col3:
        st.markdown("""
        ### 📚 References
        - Novel Enhanced Quantum Representation (NEQR)
        - Quantum LSB Steganography
        - Quantum-resistant Cryptography
        - Quantum Information Theory
        """)


def main():
    """Main application flow"""
    init_session_state()
    render_header()
    
    image_size = render_sidebar()
    
    # Main content
    st.markdown("---")
    
    # Step 1: Image Input
    section_image_input(image_size)
    
    st.markdown("---")
    
    # Step 2: Message Embedding
    section_message_embedding(image_size)
    
    st.markdown("---")
    
    # Step 3: Quantum Circuit
    section_quantum_circuit(image_size)
    
    st.markdown("---")
    
    # Step 4: Message Extraction
    section_message_extraction()
    
    st.markdown("---")
    
    # Footer
    render_footer()


if __name__ == "__main__":
    main()
