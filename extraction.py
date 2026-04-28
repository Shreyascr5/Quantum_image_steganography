import numpy as np

class MessageExtractor:

    def __init__(self, image_size=2):
        self.bits_per_pixel = 4
        self.DELIMITER = 255

    def extract_with_analysis(self, img):
        flat = img.flatten()
        bits = ""
        steps = []
        message = ""

        for val in flat:
            bits += format(val & 0x0F, '04b')

            while len(bits) >= 8:
                byte = bits[:8]
                bits = bits[8:]

                val_int = int(byte, 2)

                # 🔥 STOP at delimiter
                if val_int == self.DELIMITER:
                    return {
                        "message": message,
                        "message_length": len(message),
                        "pixels_processed": len(flat),
                        "bytes_found": len(message),
                        "extraction_steps": steps
                    }

                char = chr(val_int) if 32 <= val_int <= 126 else ''

                message += char

                steps.append({
                    "byte_binary": byte,
                    "byte_decimal": val_int,
                    "character": char
                })

        return {
            "message": message,
            "message_length": len(message),
            "pixels_processed": len(flat),
            "bytes_found": len(message),
            "extraction_steps": steps
    }


class ExtractionAnalyzer:

    @staticmethod
    def compare_images(orig, stego):
        diff = np.abs(orig.astype(int) - stego.astype(int))
        return {
            "max_difference": int(np.max(diff)),
            "mean_difference": float(np.mean(diff)),
            "percent_modified": float(np.sum(diff > 0) / diff.size * 100),
            "visual_imperceptibility": "HIGH"
        }

    @staticmethod
    def generate_extraction_report(orig, stego, msg):
        return f"Message: {msg}"