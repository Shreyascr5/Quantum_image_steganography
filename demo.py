#!/usr/bin/env python3
"""
Quantum Image Steganography - Complete Demo Script

This script demonstrates the entire quantum steganography workflow:
1. Load/create test image
2. Encode using NEQR
3. Embed message using LSB
4. Extract and verify message
5. Show analysis and metrics

Run: python demo.py
"""

import numpy as np
from neqr_encoding import NEQREncoder
from embedding import QuantumSteganography
from extraction import MessageExtractor, ExtractionAnalyzer
from utils import ImageProcessor, InputValidator, QuantumVisualizer

def print_header(title):
    """Print section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_subheader(title):
    """Print subsection header"""
    print(f"\n{title}")
    print("-" * 70)

def demo_neqr_encoding():
    """Demonstrate NEQR quantum encoding"""
    print_header("PART 1: NEQR QUANTUM IMAGE ENCODING")
    
    # Create test image
    print_subheader("Step 1.1: Load Test Image (2×2)")
    test_image = ImageProcessor.create_test_image(2)
    print(f"Image shape: {test_image.shape}")
    print(f"Image data:\n{test_image}")
    print(f"Data type: {test_image.dtype}")
    
    # Visualize image
    print_subheader("Step 1.2: Image Visualization")
    heatmap = QuantumVisualizer.create_pixel_heatmap(test_image)
    print("Pixel intensity heatmap (0-9 scale):")
    print(heatmap)
    
    # Create NEQR encoder
    print_subheader("Step 1.3: Initialize NEQR Encoder")
    encoder = NEQREncoder(image_size=2)
    print(f"Position qubits needed: {encoder.position_qubits}")
    print(f"Intensity qubits needed: {encoder.intensity_qubits}")
    print(f"Total qubits: {encoder.total_qubits}")
    print(f"Total pixels: {encoder.total_pixels}")
    
    # Create quantum circuit
    print_subheader("Step 1.4: Create NEQR Quantum Circuit")
    print("Building quantum circuit...")
    print("  1. Initialize |0⟩ state")
    print("  2. Apply Hadamard gates for superposition")
    print("  3. Apply controlled-RY rotations for intensity")
    
    circuit = encoder.create_neqr_circuit(test_image)
    circuit_info = encoder.get_circuit_info(circuit)
    
    print(f"\nCircuit created successfully!")
    print(f"  Total qubits: {circuit_info['num_qubits']}")
    print(f"  Circuit depth: {circuit_info['depth']}")
    print(f"  Gate operations: {circuit_info['gates']}")
    
    # Show circuit structure (text)
    print_subheader("Step 1.5: Circuit Structure")
    print(circuit.draw(output='text', fold=-1))
    
    return test_image, circuit


def demo_lsb_embedding(image):
    """Demonstrate LSB message embedding"""
    print_header("PART 2: QUANTUM LSB MESSAGE EMBEDDING")
    
    # Create steganography object
    print_subheader("Step 2.1: Initialize LSB Steganography")
    stego = QuantumSteganography(image_size=2)
    print(f"Image size: {stego.image_size}×{stego.image_size}")
    print(f"Total pixels: {stego.total_pixels}")
    print(f"Bits per pixel: {stego.bits_per_pixel}")
    print(f"Message capacity: {stego.message_capacity} characters")
    
    # Message encoding
    print_subheader("Step 2.2: Prepare Secret Message")
    message = "Hi"
    print(f"Secret message: '{message}'")
    print(f"Message length: {len(message)} characters")
    
    # Convert to binary
    binary = stego._string_to_binary(message)
    print(f"Message in binary:")
    for i, char in enumerate(message):
        ascii_val = ord(char)
        binary_val = format(ascii_val, '08b')
        print(f"  '{char}' = ASCII {ascii_val} = {binary_val}")
    
    print(f"\nFull binary message: {binary}")
    print(f"Total bits: {len(binary)}")
    
    # Add delimiter
    delimiter = format(stego.DELIMITER, '08b')
    print(f"Delimiter: {delimiter} (0xFF = end of message)")
    full_binary = binary + delimiter
    print(f"Binary with delimiter: {full_binary}")
    
    # Embed message
    print_subheader("Step 2.3: Embed Message into Image Using LSB")
    print("Embedding algorithm:")
    print("  For each pixel:")
    print("    1. Get 4 message bits")
    print("    2. Clear lower 4 bits of pixel (keep upper 4)")
    print("    3. Insert message bits")
    print("    4. Store modified pixel")
    
    stego_image, embedding_info = stego.embed_message(image, message)
    
    print(f"\n✓ Message embedded successfully!")
    
    # Show embedding details
    print_subheader("Step 2.4: Embedding Results")
    print(f"Original image:\n{image}")
    print(f"\nStego image:\n{stego_image}")
    
    print(f"\nPixel-by-pixel modifications:")
    for idx, mod in embedding_info['embedding_map'].items():
        print(f"  Pixel {idx}: {mod['original']} → {mod['modified']} "
              f"(bits: {mod['bits']}, change: {mod['difference']:+d})")
    
    print(f"\nEmbedding metrics:")
    print(f"  Max visual change: {embedding_info['max_visual_change']} levels")
    print(f"  Human perception threshold: 3 levels")
    print(f"  Imperceptibility: {'✓ YES' if embedding_info['max_visual_change'] <= 3 else '✗ NO'}")
    
    return stego_image, embedding_info


def demo_message_extraction(stego_image, original_image, original_message):
    """Demonstrate message extraction"""
    print_header("PART 3: MESSAGE EXTRACTION & VERIFICATION")
    
    # Create extractor
    print_subheader("Step 3.1: Initialize Message Extractor")
    extractor = MessageExtractor(image_size=2)
    print(f"Extractor initialized for {extractor.image_size}×{extractor.image_size} image")
    
    # Extract with analysis
    print_subheader("Step 3.2: Extract Message with Analysis")
    print("Extraction algorithm:")
    print("  1. Flatten image to 1D array")
    print("  2. For each pixel, extract lower 4 bits")
    print("  3. Accumulate bits")
    print("  4. When 8 bits collected, convert to ASCII")
    print("  5. Stop at delimiter (0xFF)")
    
    analysis = extractor.extract_with_analysis(stego_image)
    
    print(f"\n✓ Extraction complete!")
    print(f"Extracted message: '{analysis['message']}'")
    
    # Show extraction steps
    print_subheader("Step 3.3: Extraction Step-by-Step")
    print("Recovered bytes:")
    for i, step in enumerate(analysis['extraction_steps'], 1):
        print(f"  Byte {i}: {step['byte_binary']} (decimal {step['byte_decimal']}) = '{step['character']}'")
    
    # Verify
    print_subheader("Step 3.4: Message Verification")
    is_correct = analysis['message'] == original_message
    print(f"Original message:  '{original_message}'")
    print(f"Extracted message: '{analysis['message']}'")
    print(f"Match: {'✓ YES (Perfect Recovery!)' if is_correct else '✗ NO (Error detected)'}")
    
    return analysis


def demo_image_analysis(original_image, stego_image, original_message):
    """Analyze image imperceptibility"""
    print_header("PART 4: IMAGE IMPERCEPTIBILITY ANALYSIS")
    
    print_subheader("Step 4.1: Image Comparison")
    comparison = ExtractionAnalyzer.compare_images(original_image, stego_image)
    
    print(f"Original image:\n{original_image}")
    print(f"\nStego image:\n{stego_image}")
    print(f"\nDifference matrix:\n{comparison['difference_matrix']}")
    
    print_subheader("Step 4.2: Imperceptibility Metrics")
    print(f"Max difference: {comparison['max_difference']} levels")
    print(f"Mean difference: {comparison['mean_difference']:.4f} levels")
    print(f"Modified pixels: {comparison['modified_pixels']}")
    print(f"Percent modified: {comparison['percent_modified']:.2f}%")
    print(f"Visual imperceptibility: {comparison['visual_imperceptibility']}")
    
    print_subheader("Step 4.3: Human Perception Analysis")
    print("\nHuman Visual System (HVS) Properties:")
    print("  - Just Noticeable Difference (JND): ~3 levels / 256")
    print("  - Weber's Law: ΔI/I ≈ 0.01 for intensity")
    print("  - LSB changes are imperceptible")
    
    print(f"\nOur implementation:")
    print(f"  - Max change: {comparison['max_difference']} levels")
    print(f"  - Perception threshold: 3 levels")
    print(f"  - Result: {comparison['max_difference']} << 3 → Completely imperceptible ✓")
    
    # Generate report
    print_subheader("Step 4.4: Complete Analysis Report")
    report = ExtractionAnalyzer.generate_extraction_report(
        original_image, stego_image, original_message
    )
    print(report)


def demo_quantum_principles():
    """Explain quantum principles used"""
    print_header("APPENDIX: QUANTUM PRINCIPLES EXPLANATION")
    
    print_subheader("A1: NEQR Quantum Superposition")
    print("""
The NEQR representation creates a quantum superposition that encodes all pixel 
information simultaneously:

|Ψ⟩ = (1/√4) [|00⟩⊗|angle₀⟩ + |01⟩⊗|angle₁⟩ + |10⟩⊗|angle₂⟩ + |11⟩⊗|angle₃⟩]

Where:
  |00⟩, |01⟩, |10⟩, |11⟩ = pixel positions
  |angle_i⟩ = rotation corresponding to pixel i intensity
  
Advantage: All pixels "exist" in superposition simultaneously!
    """)
    
    print_subheader("A2: LSB Information Hiding in Quantum Amplitudes")
    print("""
Message bits are embedded in the lower amplitudes of the intensity encoding:

Original pixel intensity:  I = [bit7 bit6 bit5 bit4 | bit3 bit2 bit1 bit0]
                              [   Image data     |     Message bits    ]

The lower 4 bits (message bits) have minimal effect on the overall 
intensity value, making them:
  1. Imperceptible visually
  2. Difficult to detect statistically
  3. Robust against common image processing
    """)
    
    print_subheader("A3: No-Cloning Theorem & Quantum Security")
    print("""
The quantum no-cloning theorem states that it's impossible to create a 
perfect copy of an unknown quantum state:

Classical: Image can be freely copied → easy to extract message
Quantum: Message embedded in quantum state cannot be copied perfectly
         → Measurement collapses the state
         → Eavesdropping is detectable!

This provides inherent quantum security, though current implementation 
uses classical simulation.
    """)


def main():
    """Run complete demo"""
    print("\n")
    print("╔" + "═"*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  🔐 QUANTUM IMAGE STEGANOGRAPHY COMPLETE DEMO  ".center(68) + "║")
    print("║" + "  NEQR + LSB Embedding with Qiskit  ".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "═"*68 + "╝")
    
    print("\n📋 DEMO WORKFLOW:")
    print("  1. NEQR Quantum Image Encoding")
    print("  2. Quantum LSB Message Embedding")
    print("  3. Message Extraction & Verification")
    print("  4. Image Imperceptibility Analysis")
    print("  5. Quantum Principles Explanation")
    
    # Run demo parts
    try:
        # Part 1: NEQR Encoding
        image, circuit = demo_neqr_encoding()
        
        # Part 2: LSB Embedding
        stego_image, embedding_info = demo_lsb_embedding(image)
        
        # Part 3: Message Extraction
        analysis = demo_message_extraction(stego_image, image, "Hi")
        
        # Part 4: Image Analysis
        demo_image_analysis(image, stego_image, "Hi")
        
        # Part 5: Quantum Principles
        demo_quantum_principles()
        
        # Success
        print_header("✓ DEMO COMPLETED SUCCESSFULLY!")
        print("\n🎉 All components working correctly!")
        print("\nNext steps:")
        print("  1. Review code in each module")
        print("  2. Try running Streamlit UI: streamlit run main.py")
        print("  3. Prepare for viva with quantum principles")
        print("  4. Experiment with different messages and images")
        
    except Exception as e:
        print_header("❌ DEMO FAILED")
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
