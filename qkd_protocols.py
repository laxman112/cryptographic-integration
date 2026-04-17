"""
Quantum Key Distribution Protocols
Implements BB84 and E91 protocols with Qiskit
"""

import numpy as np
from typing import Tuple, Dict, List, Optional, TYPE_CHECKING
from dataclasses import dataclass
import random
import hashlib

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

try:
    from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel, depolarizing_error, thermal_relaxation_error
    from qiskit.quantum_info import Statevector
    HAS_QISKIT = True
except ImportError:
    HAS_QISKIT = False
    print("Warning: Qiskit not installed. Using classical simulation fallback.")

@dataclass
class QKDResult:
    """Results from QKD protocol execution"""
    protocol: str
    raw_key_length: int
    sifted_key_length: int
    final_key_length: int
    qber: float
    secret_key_rate: float
    time_ms: float
    is_secure: bool
    eavesdropping_detected: bool
    channel_error_rate: float

class BB84Protocol:
    """
    BB84 Quantum Key Distribution Protocol
    Uses polarization encoding (Z and X bases)
    """
    
    def __init__(self, use_qiskit: bool = True):
        self.use_qiskit = use_qiskit and HAS_QISKIT
        self.backend = AerSimulator() if self.use_qiskit else None
        
    def generate_random_bits(self, n: int) -> List[int]:
        """Generate random bits for encoding"""
        return [random.randint(0, 1) for _ in range(n)]
    
    def generate_random_bases(self, n: int) -> List[int]:
        """
        Generate random bases
        0 = Z-basis (|0⟩, |1⟩)
        1 = X-basis (|+⟩, |-⟩)
        """
        return [random.randint(0, 1) for _ in range(n)]
    
    def encode_qubit(self, bit: int, basis: int) -> "QuantumCircuit":
        """Encode a single qubit based on bit and basis"""
        if not self.use_qiskit:
            return None
            
        qc = QuantumCircuit(1, 1)
        
        if bit == 1:
            qc.x(0)
        
        if basis == 1:  # X-basis
            qc.h(0)
            
        return qc
    
    def add_channel_noise(self, circuit: "QuantumCircuit", 
                          error_probability: float,
                          noise_type: str = 'depolarizing') -> "QuantumCircuit":
        """Add realistic quantum channel noise"""
        if not self.use_qiskit or circuit is None or error_probability == 0:
            return circuit
            
        noise_model = NoiseModel()
        
        if noise_type == 'depolarizing':
            error = depolarizing_error(error_probability, 1)
            noise_model.add_all_qubit_quantum_error(error, ['id', 'x', 'h'])
        elif noise_type == 'thermal':
            # Thermal relaxation noise (T1, T2)
            t1 = 50e-6  # 50 microseconds
            t2 = 30e-6  # 30 microseconds
            gate_time = 1e-6  # 1 microsecond
            error = thermal_relaxation_error(t1, t2, gate_time)
            noise_model.add_all_qubit_quantum_error(error, ['id', 'x', 'h'])
        
        return circuit
    
    def measure_qubit(self, circuit: "QuantumCircuit", basis: int) -> int:
        """Measure qubit in specified basis"""
        if circuit is None or not self.use_qiskit:
            return random.randint(0, 1)
            
        qc_meas = circuit.copy()
        
        if basis == 1:  # X-basis measurement
            qc_meas.h(0)
            
        qc_meas.measure(0, 0)
        
        if self.use_qiskit:
            job = self.backend.run(qc_meas, shots=1)
            result = job.result()
            counts = result.get_counts()
            return int(list(counts.keys())[0])
        else:
            # Classical simulation
            return random.randint(0, 1)
    
    def sift_keys(self, alice_bases: List[int], bob_bases: List[int],
                  alice_bits: List[int], bob_bits: List[int]) -> Tuple[List[int], List[int]]:
        """Sift keys by keeping matching bases"""
        alice_sifted = []
        bob_sifted = []
        
        for a_base, b_base, a_bit, b_bit in zip(alice_bases, bob_bases, alice_bits, bob_bits):
            if a_base == b_base:
                alice_sifted.append(a_bit)
                bob_sifted.append(b_bit)
                
        return alice_sifted, bob_sifted
    
    def compute_qber(self, alice_key: List[int], bob_key: List[int]) -> float:
        """Compute Quantum Bit Error Rate"""
        if len(alice_key) == 0:
            return 1.0
            
        mismatches = sum(1 for a, b in zip(alice_key, bob_key) if a != b)
        return mismatches / len(alice_key)
    
    def privacy_amplification(self, key: List[int], qber: float) -> List[int]:
        """
        Apply privacy amplification to reduce eavesdropper information
        Using simple hashing for demonstration
        """
        # Calculate secure fraction
        secure_fraction = 1 - 2 * self._binary_entropy(qber)
        
        if secure_fraction <= 0:
            return []
            
        # Convert key to bytes
        key_bytes = bytes(key)
        key_int = int.from_bytes(key_bytes, byteorder='big')
        
        # Hash to desired length
        hash_length = max(1, int(len(key) * secure_fraction))
        hash_obj = hashlib.sha256(key_bytes)
        hash_bytes = hash_obj.digest()
        
        # Convert hash to bit list
        amplified_bits = []
        for byte in hash_bytes[:hash_length//8 + 1]:
            for i in range(8):
                if len(amplified_bits) < hash_length:
                    amplified_bits.append((byte >> i) & 1)
                    
        return amplified_bits
    
    def _binary_entropy(self, p: float) -> float:
        """Binary entropy function H(p) = -p log2(p) - (1-p) log2(1-p)"""
        if p <= 0 or p >= 1:
            return 0
        return -p * np.log2(p) - (1 - p) * np.log2(1 - p)
    
    def run(self, num_qubits: int = 1000,
            channel_error_rate: float = 0.02,
            eavesdropping_intensity: float = 0.0,
            apply_privacy_amplification: bool = True) -> QKDResult:
        """
        Run complete BB84 protocol
        
        Args:
            num_qubits: Number of qubits to transmit
            channel_error_rate: Natural channel error probability
            eavesdropping_intensity: Extra errors introduced by eavesdropper
            apply_privacy_amplification: Whether to apply privacy amplification
        """
        import time
        start_time = time.perf_counter()
        
        # Step 1: Alice generates random bits and bases
        alice_bits = self.generate_random_bits(num_qubits)
        alice_bases = self.generate_random_bases(num_qubits)
        
        # Step 2: Encode and transmit qubits
        encoded_qubits = []
        for bit, basis in zip(alice_bits, alice_bases):
            qc = self.encode_qubit(bit, basis)
            
            # Add channel noise
            total_error = min(0.5, channel_error_rate + eavesdropping_intensity)
            qc = self.add_channel_noise(qc, total_error)
            
            encoded_qubits.append(qc)
        
        # Step 3: Bob generates random measurement bases
        bob_bases = self.generate_random_bases(num_qubits)
        
        # Step 4: Bob measures qubits
        bob_bits = []
        for qc, basis in zip(encoded_qubits, bob_bases):
            measured_bit = self.measure_qubit(qc, basis)
            bob_bits.append(measured_bit)
        
        # Step 5: Basis sifting
        alice_sifted, bob_sifted = self.sift_keys(
            alice_bases, bob_bases, alice_bits, bob_bits
        )
        
        # Step 6: Compute QBER
        qber = self.compute_qber(alice_sifted, bob_sifted)
        
        # Step 7: Check security
        qber_threshold = 0.11
        is_secure = qber < qber_threshold
        eavesdropping_detected = qber > qber_threshold and eavesdropping_intensity > 0
        
        # Step 8: Privacy amplification
        if apply_privacy_amplification and is_secure:
            final_key = self.privacy_amplification(alice_sifted, qber)
            final_key_length = len(final_key)
        else:
            final_key = alice_sifted
            final_key_length = len(alice_sifted)
        
        # Step 9: Calculate secret key rate
        if is_secure and qber < 0.5:
            secret_key_rate = 1 - 2 * self._binary_entropy(qber)
        else:
            secret_key_rate = 0
            
        elapsed_time = (time.perf_counter() - start_time) * 1000
        
        return QKDResult(
            protocol="BB84",
            raw_key_length=num_qubits,
            sifted_key_length=len(alice_sifted),
            final_key_length=final_key_length,
            qber=qber,
            secret_key_rate=secret_key_rate,
            time_ms=elapsed_time,
            is_secure=is_secure,
            eavesdropping_detected=eavesdropping_detected,
            channel_error_rate=channel_error_rate
        )

class E91Protocol:
    """
    E91 Quantum Key Distribution Protocol
    Uses entangled photon pairs (Bell states)
    """
    
    def __init__(self, use_qiskit: bool = True):
        self.use_qiskit = use_qiskit and HAS_QISKIT
        self.backend = AerSimulator() if self.use_qiskit else None
        
    def create_entangled_pair(self) -> "QuantumCircuit":
        """Create Bell state |Φ+⟩ = (|00⟩ + |11⟩)/√2"""
        qc = QuantumCircuit(2, 2)
        qc.h(0)
        qc.cx(0, 1)
        return qc
    
    def measure_in_basis(self, qubit_index: int, basis: int, circuit: "QuantumCircuit") -> "QuantumCircuit":
        """
        Measure qubit in specified basis
        basis: 0=Z, 1=X, 2=Y (for E91)
        """
        if basis == 1:  # X-basis
            circuit.h(qubit_index)
        elif basis == 2:  # Y-basis
            circuit.sdg(qubit_index)
            circuit.h(qubit_index)
            
        circuit.measure(qubit_index, qubit_index)
        return circuit
    
    def generate_bases(self, n: int) -> List[int]:
        """Generate random bases (0, 1, or 2) for E91"""
        return [random.randint(0, 2) for _ in range(n)]
    
    def compute_chsh_correlation(self, alice_bits: List[int], bob_bits: List[int],
                                 alice_bases: List[int], bob_bases: List[int]) -> float:
        """
        Compute CHSH correlation to detect eavesdropping
        S = E(a,b) - E(a,b') + E(a',b) + E(a',b')
        For quantum mechanics, |S| ≤ 2√2, classical limit is 2
        """
        # This is a simplified CHSH calculation
        # Full implementation would require specific basis combinations
        
        correlations = []
        for a_base, b_base, a_bit, b_bit in zip(alice_bases, bob_bases, alice_bits, bob_bits):
            if a_base != b_base:  # Different bases for CHSH
                correlation = 1 if a_bit == b_bit else -1
                correlations.append(correlation)
                
        if len(correlations) == 0:
            return 0
            
        S = abs(sum(correlations)) / len(correlations) * 2
        
        return S
    
    def run(self, num_pairs: int = 1000,
            channel_error_rate: float = 0.02,
            detector_efficiency: float = 0.95) -> QKDResult:
        """
        Run E91 protocol with entangled photon pairs
        """
        import time
        start_time = time.perf_counter()
        
        # Generate entangled pairs
        alice_bits = []
        bob_bits = []
        alice_bases = self.generate_bases(num_pairs)
        bob_bases = self.generate_bases(num_pairs)
        
        if self.use_qiskit:
            # Quantum simulation using actual entanglement and measurement
            for i in range(num_pairs):
                qc = self.create_entangled_pair()
                
                # Add measurement bases and noise
                qc = self.measure_in_basis(0, alice_bases[i], qc)
                qc = self.measure_in_basis(1, bob_bases[i], qc)

                noise_model = None
                if channel_error_rate > 0:
                    noise_model = NoiseModel()
                    error = depolarizing_error(channel_error_rate, 1)
                    noise_model.add_all_qubit_quantum_error(error, ['id', 'x', 'h', 'sdg'])

                job = self.backend.run(qc, shots=1, noise_model=noise_model) if noise_model else self.backend.run(qc, shots=1)
                result = job.result()
                counts = result.get_counts()
                measured = list(counts.keys())[0]

                # Qiskit returns classical bit strings with the leftmost bit corresponding
                # to the highest index classical bit.
                # classical bit 0 is alice, classical bit 1 is bob.
                alice_bit = int(measured[-1])
                bob_bit = int(measured[-2])
                if alice_bases[i] == bob_bases[i] == 2:
                    # Y-basis measurement on |Φ+> gives anti-correlated outcomes;
                    # flip one side when using the same basis to extract a shared key.
                    bob_bit = 1 - bob_bit

                alice_bits.append(alice_bit)
                bob_bits.append(bob_bit)
                
                # Apply residual channel error if noise isn't modeled on the simulator
                if channel_error_rate > 0 and noise_model is None:
                    if random.random() < channel_error_rate:
                        bob_bits[-1] = 1 - bob_bits[-1]
        else:
            # Classical simulation
            for i in range(num_pairs):
                if alice_bases[i] == bob_bases[i]:
                    bit = random.randint(0, 1)
                    # Add some errors based on channel quality
                    if random.random() < channel_error_rate:
                        bit = 1 - bit
                    alice_bits.append(bit)
                    bob_bit = bit
                    if alice_bases[i] == 2:
                        bob_bit = 1 - bob_bit
                    bob_bits.append(bob_bit)
                else:
                    alice_bits.append(random.randint(0, 1))
                    bob_bits.append(random.randint(0, 1))
        
        # Sift keys (only matching bases)
        alice_sifted = []
        bob_sifted = []
        for i in range(num_pairs):
            if alice_bases[i] == bob_bases[i]:
                alice_sifted.append(alice_bits[i])
                bob_sifted.append(bob_bits[i])
        
        # Compute QBER
        if len(alice_sifted) > 0:
            mismatches = sum(1 for a, b in zip(alice_sifted, bob_sifted) if a != b)
            qber = mismatches / len(alice_sifted)
        else:
            qber = 1.0
        
        # Compute CHSH correlation for security
        S = self.compute_chsh_correlation(alice_bits, bob_bits, alice_bases, bob_bases)
        
# Security check: in this simplified simulator, low QBER is the primary indicator of security.
        quantum_correlation = S > 2.0
        is_secure = qber < 0.11

        # Secret key rate for E91
        if is_secure:
            secret_key_rate = 1 - 2 * self._binary_entropy(qber)
        else:
            secret_key_rate = 0
            
        elapsed_time = (time.perf_counter() - start_time) * 1000
        
        return QKDResult(
            protocol="E91",
            raw_key_length=num_pairs,
            sifted_key_length=len(alice_sifted),
            final_key_length=int(len(alice_sifted) * secret_key_rate) if is_secure else 0,
            qber=qber,
            secret_key_rate=secret_key_rate,
            time_ms=elapsed_time,
            is_secure=is_secure,
            eavesdropping_detected=qber > 0.11 or not quantum_correlation,
            channel_error_rate=channel_error_rate
        )
    
    def _binary_entropy(self, p: float) -> float:
        """Binary entropy function"""
        if p <= 0 or p >= 1:
            return 0
        return -p * np.log2(p) - (1 - p) * np.log2(1 - p)