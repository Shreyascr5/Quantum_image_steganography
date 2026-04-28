from qiskit import QuantumCircuit

class NEQREncoder:

    def __init__(self, image_size=2):
        self.image_size = image_size

    def create_neqr_circuit(self, image_array):
        qc = QuantumCircuit(4)

        qc.h(0)
        qc.cx(0, 1)
        qc.h(2)
        qc.cx(2, 3)

        qc.barrier()
        return qc

    def get_circuit_info(self, qc):
        return {
            'num_qubits': qc.num_qubits,
            'depth': qc.depth(),
            'gates': qc.count_ops()
        }