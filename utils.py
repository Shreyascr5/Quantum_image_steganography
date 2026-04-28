"""
Utility Module - Helper functions for image processing and validation

VIVA UTILS:
- Image resize/normalization to ensure 2x2 or 4x4 size
- Input validation for messages
- Visualization helpers for showing quantum circuits and images
- Mathematical helpers for quantum angle calculations
"""

import numpy as np
from PIL import Image
import io
import base64
from typing import Tuple, Optional


class ImageProcessor:
    """
    Image processing utilities for preparing images for NEQR encoding
    
    VIVA EXPLANATION:
    We need to ensure images are exactly 2x2 or 4x4 for practical quantum simulation.
    Larger images would require exponentially more qubits.
    """
    
    @staticmethod
    def resize_to_grid(image: np.ndarray, target_size: int = 2) -> np.ndarray:
        """
        Resize image to target grid size (2x2 or 4x4)
        
        Algorithm:
        1. Convert image to grayscale if needed
        2. Resize using PIL (high-quality resampling)
        3. Normalize to 0-255 range
        
        Args:
            image: Input image (can be RGB or grayscale)
            target_size: Target size (2 or 4)
        
        Returns:
            Resized grayscale image as numpy array (uint8)
        
        VIVA CONSTRAINT: We use 2x2 for demonstration to keep quantum circuit
        manageable (10 qubits total). 4x4 requires 12 qubits (more complex).
        """
        # Convert to PIL Image if numpy array
        if isinstance(image, np.ndarray):
            # Convert to grayscale if RGB
            if len(image.shape) == 3:
                # Simple grayscale conversion: luminosity method
                if image.shape[2] == 3:  # RGB
                    image = 0.299 * image[:,:,0] + 0.587 * image[:,:,1] + 0.114 * image[:,:,2]
                elif image.shape[2] == 4:  # RGBA
                    image = 0.299 * image[:,:,0] + 0.587 * image[:,:,1] + 0.114 * image[:,:,2]
            
            pil_image = Image.fromarray(image.astype(np.uint8))
        else:
            pil_image = image
            if pil_image.mode != 'L':
                pil_image = pil_image.convert('L')
        
        # Resize to target size
        resized = pil_image.resize((target_size, target_size), Image.Resampling.LANCZOS)
        
        # Convert back to numpy array
        result = np.array(resized, dtype=np.uint8)
        
        return result
    
    @staticmethod
    def create_test_image(size: int = 2) -> np.ndarray:
        """
        Create a simple test image with varying intensity
        
        For 2x2 returns pattern:
        [[50, 150],
         [200, 100]]
         
        This has good variation for demonstration
        
        Args:
            size: Image size (2 or 4)
        
        Returns:
            Test image as uint8 numpy array
        """
        if size == 2:
            # Simple 2x2 test pattern with good contrast
            test_image = np.array([
                [50, 150],
                [200, 100]
            ], dtype=np.uint8)
        elif size == 4:
            # 4x4 test pattern
            test_image = np.array([
                [255, 200, 150, 100],
                [200, 150, 100, 50],
                [150, 100, 50, 200],
                [100, 50, 200, 255]
            ], dtype=np.uint8)
        else:
            raise ValueError("Size must be 2 or 4")
        
        return test_image
    
    @staticmethod
    def numpy_to_base64(image: np.ndarray) -> str:
        """
        Convert numpy image array to base64 for display in UI
        
        Args:
            image: Numpy image array
        
        Returns:
            Base64 encoded image string
        """
        # Normalize to 0-255 if needed
        if image.max() <= 1:
            image = (image * 255).astype(np.uint8)
        elif image.dtype != np.uint8:
            image = image.astype(np.uint8)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(image, mode='L')
        
        # Resize for display (make bigger for visibility)
        display_size = (256, 256)
        pil_image = pil_image.resize(display_size, Image.Resampling.NEAREST)
        
        # Convert to base64
        buffer = io.BytesIO()
        pil_image.save(buffer, format='PNG')
        buffer.seek(0)
        base64_str = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return base64_str


class InputValidator:
    """
    Validates user inputs for steganography process
    
    VIVA ROBUSTNESS: Proper input validation is crucial for academic project
    """
    
    @staticmethod
    def validate_message(message: str, max_length: int = 2) -> Tuple[bool, str]:
        """
        Validate secret message
        
        Constraints:
        - 2x2 image: max ~2 characters
        - 4x4 image: max ~8 characters
        - Only ASCII printable characters
        
        Args:
            message: Message to validate
            max_length: Maximum allowed length
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not message:
            return False, "Message cannot be empty"
        
        if len(message) > max_length:
            return False, f"Message too long! Max: {max_length} characters, Got: {len(message)}"
        
        for char in message:
            # Check if ASCII printable
            if ord(char) < 32 or ord(char) > 126:
                return False, f"Invalid character: '{char}'. Only ASCII printable allowed."
        
        return True, "Valid"
    
    @staticmethod
    def validate_image(image: np.ndarray) -> Tuple[bool, str]:
        """
        Validate image array
        
        Args:
            image: Image to validate
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(image, np.ndarray):
            return False, "Image must be numpy array"
        
        if image.size == 0:
            return False, "Image is empty"
        
        if image.dtype != np.uint8:
            # Try to convert
            try:
                image = image.astype(np.uint8)
            except:
                return False, "Cannot convert image to uint8"
        
        return True, "Valid"
    
    @staticmethod
    def validate_image_size(image: np.ndarray) -> Tuple[bool, str]:
        """
        Validate image has exactly 2x2 or 4x4 dimensions
        
        Args:
            image: Image to validate
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(image.shape) != 2:
            return False, f"Image must be 2D grayscale. Got shape: {image.shape}"
        
        rows, cols = image.shape
        if rows != cols or rows not in [2, 4]:
            return False, f"Image must be 2x2 or 4x4. Got: {rows}x{cols}"
        
        return True, "Valid"


class QuantumVisualizer:
    """
    Visualization helpers for quantum circuits and data
    """
    
    @staticmethod
    def format_circuit_info(circuit_info: dict) -> str:
        """
        Format circuit information for display
        
        Args:
            circuit_info: Circuit metadata dict
        
        Returns:
            Formatted string
        """
        return f"""
Quantum Circuit Information:
- Total Qubits: {circuit_info['num_qubits']}
- Circuit Depth: {circuit_info['depth']}
- Operations: {circuit_info['gates']}
"""
    
    @staticmethod
    def format_embedding_info(info: dict) -> str:
        """
        Format embedding information for display
        
        Args:
            info: Embedding result dict
        
        Returns:
            Formatted string
        """
        return f"""
Embedding Summary:
- Message: "{info['message']}"
- Message Length: {info['message_length']} characters
- Bits Embedded: {info['total_bits_embedded']}
- Pixels Used: {info['pixels_used']}
- Max Visual Change: {info['max_visual_change']} (LSB only = imperceptible)
"""
    
    @staticmethod
    def format_extraction_info(info: dict) -> str:
        """
        Format extraction information for display
        
        Args:
            info: Extraction result dict
        
        Returns:
            Formatted string
        """
        return f"""
Extraction Summary:
- Extracted Message: "{info['extracted_message']}"
- Message Length: {info['message_length']} characters
- Pixels Processed: {info['pixels_processed']}
- Total Bits: {info['total_bits_extracted']}
"""
    
    @staticmethod
    def create_pixel_heatmap(image: np.ndarray) -> str:
        """
        Create ASCII art heatmap of pixel intensities
        
        Args:
            image: Grayscale image
        
        Returns:
            ASCII art representation
        """
        # Normalize to 0-9 for visualization
        normalized = ((image.astype(float) / 255) * 9).astype(int)
        
        heatmap = "\n".join([" ".join([str(val) for val in row]) 
                             for row in normalized])
        return heatmap


class MathHelper:
    """
    Mathematical helpers for quantum calculations
    """
    
    @staticmethod
    def intensity_to_angle(intensity: int) -> float:
        """
        Convert intensity value to rotation angle (RY gate)
        
        Formula: θ = (intensity / 255) * (π/2)
        
        This maps intensity values to rotation angles for NEQR encoding
        
        Args:
            intensity: Pixel intensity (0-255)
        
        Returns:
            Rotation angle in radians
        """
        import math
        angle = (intensity / 255.0) * (math.pi / 2)
        return angle
    
    @staticmethod
    def angle_to_intensity(angle: float) -> int:
        """
        Convert rotation angle back to intensity
        
        Inverse of intensity_to_angle
        
        Args:
            angle: Rotation angle in radians
        
        Returns:
            Intensity value (0-255)
        """
        import math
        intensity = int((angle / (math.pi / 2)) * 255)
        return np.clip(intensity, 0, 255)
