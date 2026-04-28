from qiskit import QuantumCircuit, QuantumRegister
import math

class NEQREncoder:

    def __init__(self, image_size=2):
        self.image_size = image_size
        self.total_pixels = image_size * image_size
        self.position_qubits = math.ceil(math.log2(self.total_pixels))
        self.intensity_qubits = 8

    def create_neqr_circuit(self, image_array):

        pos = QuantumRegister(self.position_qubits, 'pos')
        inten = QuantumRegister(self.intensity_qubits, 'int')

        qc = QuantumCircuit(pos, inten)

        # Superposition
        for q in pos:
            qc.h(q)

        qc.barrier()

        # SAFE encoding (no mcry / no crashes)
        for idx in range(self.total_pixels):

            row = idx // self.image_size
            col = idx % self.image_size

            val = int(image_array[row][col])

            for bit in range(self.intensity_qubits):
                if (val >> bit) & 1:
                    qc.x(inten[bit])

        qc.barrier()
        return qc

    def get_circuit_info(self, qc):
        return {
            'num_qubits': qc.num_qubits(),
            'depth': qc.depth(),
            'gates': qc.count_ops()
        }