import numpy as np

class QuantumSteganography:

    def __init__(self, image_size=2):
        self.bits_per_pixel = 4
        self.DELIMITER = 255

    def _to_bits(self, msg):
        return ''.join(format(ord(c), '08b') for c in msg)

    def embed_message(self, img, msg):

        bits = self._to_bits(msg) + format(self.DELIMITER, '08b')

        flat = img.copy().astype(int).flatten()
        idx = 0
        emb_map = {}

        for i in range(len(flat)):
            if idx >= len(bits):
                break

            chunk = bits[idx:idx+4].ljust(4, '0')
            val = int(chunk, 2)

            orig = flat[i]
            new = (orig & 0xF0) | val

            flat[i] = new

            emb_map[i] = {
                "original": orig,
                "modified": new,
                "bits": chunk,
                "difference": new - orig
            }

            idx += 4

        stego = flat.reshape(img.shape)

        info = {
            "message": msg,
            "message_length": len(msg),
            "total_bits_embedded": idx,
            "pixels_used": len(emb_map),
            "embedding_map": emb_map,
            "max_visual_change": max(abs(v["difference"]) for v in emb_map.values())
        }

        return stego.astype(np.uint8), info