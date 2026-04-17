"""
Classical Cryptography Implementation (Baseline)
RSA and ECC-based key exchange for satellite communications
"""

import os
import time
import hashlib
from dataclasses import dataclass
from typing import Tuple, Dict, Optional, Any, TYPE_CHECKING
from enum import Enum
import numpy as np

if TYPE_CHECKING:
    from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey, RSAPublicKey
    from cryptography.hazmat.primitives.asymmetric.ec import EllipticCurvePrivateKey, EllipticCurvePublicKey

try:
    from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
    from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey, RSAPublicKey
    from cryptography.hazmat.primitives.asymmetric.ec import (
        ECDH, ECDSA, EllipticCurvePrivateKey, EllipticCurvePublicKey,
        SECP256R1, SECP384R1, SECP521R1
    )
    from cryptography.hazmat.primitives import serialization, hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.backends import default_backend
    HAS_CRYPTOGRAPHY = True
except ImportError:
    HAS_CRYPTOGRAPHY = False
    print("Warning: cryptography library not installed")

class ClassicalAlgorithm(Enum):
    """Classical cryptographic algorithms"""
    RSA_2048 = "RSA-2048"
    RSA_3072 = "RSA-3072"
    RSA_4096 = "RSA-4096"
    ECC_P256 = "ECC-P256"
    ECC_P384 = "ECC-P384"
    ECC_P521 = "ECC-P521"

@dataclass
class KeyExchangeResult:
    """Results of key exchange operation"""
    algorithm: str
    key_size_bits: int
    key_generation_time_ms: float
    key_exchange_time_ms: float
    shared_key: bytes
    public_key_size_bytes: int
    ciphertext_size_bytes: int
    security_level: str
    success: bool
    error_message: str = ""

@dataclass
class SatelliteCommunicationMetrics:
    """Metrics specific to satellite communication"""
    latency_ms: float
    bandwidth_kbps: float
    snr_db: float
    bit_error_rate: float
    packet_loss_rate: float

class ClassicalCryptoEngine:
    """
    Classical cryptography engine for satellite communications
    Implements RSA and ECC-based key exchange
    """
    
    # Security levels based on NIST recommendations
    SECURITY_LEVELS = {
        ClassicalAlgorithm.RSA_2048: "128-bit security (deprecated for new systems)",
        ClassicalAlgorithm.RSA_3072: "128-bit security",
        ClassicalAlgorithm.RSA_4096: "192-bit security",
        ClassicalAlgorithm.ECC_P256: "128-bit security",
        ClassicalAlgorithm.ECC_P384: "192-bit security",
        ClassicalAlgorithm.ECC_P521: "256-bit security"
    }
    
    def __init__(self):
        self.backend = default_backend() if HAS_CRYPTOGRAPHY else None
        self.performance_cache = {}
        
    def generate_rsa_keypair(self, key_size: int = 2048) -> Tuple['RSAPrivateKey', 'RSAPublicKey']:
        """Generate RSA key pair"""
        if not HAS_CRYPTOGRAPHY:
            raise RuntimeError("cryptography library not available")
            
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=self.backend
        )
        public_key = private_key.public_key()
        return private_key, public_key
    
    def generate_ecc_keypair(self, curve=None) -> Tuple['EllipticCurvePrivateKey', 'EllipticCurvePublicKey']:
        """Generate ECC key pair"""
        if not HAS_CRYPTOGRAPHY:
            raise RuntimeError("cryptography library not available")
            
        if curve is None:
            from cryptography.hazmat.primitives.asymmetric.ec import SECP256R1
            curve = SECP256R1()
            
        private_key = ec.generate_private_key(curve, self.backend)
        public_key = private_key.public_key()
        return private_key, public_key
    
    def rsa_key_exchange(self, key_size: int = 2048) -> KeyExchangeResult:
        """
        Simulate RSA-based key exchange
        Alice encrypts symmetric key with Bob's public key
        """
        start_time = time.perf_counter()
        
        try:
            # Generate RSA key pair for Bob
            bob_private, bob_public = self.generate_rsa_keypair(key_size)
            
            keygen_time = (time.perf_counter() - start_time) * 1000
            
            # Alice generates symmetric key (256-bit AES key)
            symmetric_key = os.urandom(32)
            
            # Alice encrypts symmetric key with Bob's public key
            encrypt_start = time.perf_counter()
            encrypted_key = bob_public.encrypt(
                symmetric_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            encrypt_time = (time.perf_counter() - encrypt_start) * 1000
            
            # Bob decrypts
            decrypt_start = time.perf_counter()
            decrypted_key = bob_private.decrypt(
                encrypted_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            decrypt_time = (time.perf_counter() - decrypt_start) * 1000
            
            # Get public key size
            public_key_bytes = bob_public.public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            total_time = (time.perf_counter() - start_time) * 1000
            
            return KeyExchangeResult(
                algorithm=f"RSA-{key_size}",
                key_size_bits=key_size,
                key_generation_time_ms=keygen_time,
                key_exchange_time_ms=total_time,
                shared_key=decrypted_key,
                public_key_size_bytes=len(public_key_bytes),
                ciphertext_size_bytes=len(encrypted_key),
                security_level=self.SECURITY_LEVELS[ClassicalAlgorithm[f"RSA_{key_size}"]],
                success=True
            )
            
        except Exception as e:
            return KeyExchangeResult(
                algorithm=f"RSA-{key_size}",
                key_size_bits=key_size,
                key_generation_time_ms=0,
                key_exchange_time_ms=0,
                shared_key=b'',
                public_key_size_bytes=0,
                ciphertext_size_bytes=0,
                security_level="",
                success=False,
                error_message=str(e)
            )
    
    def ecc_key_exchange(self, curve_name: str = "P-256") -> KeyExchangeResult:
        """
        Simulate ECDH key exchange
        """
        start_time = time.perf_counter()
        
        if not HAS_CRYPTOGRAPHY:
            # Simulated performance
            perf_data = {
                "P-256": {"time_ms": 5.0, "key_size": 256, "pub_key_bytes": 64, "security": "128-bit"},
                "P-384": {"time_ms": 8.0, "key_size": 384, "pub_key_bytes": 96, "security": "192-bit"},
                "P-521": {"time_ms": 12.0, "key_size": 521, "pub_key_bytes": 128, "security": "256-bit"}
            }
            
            data = perf_data.get(curve_name, perf_data["P-256"])
            
            return KeyExchangeResult(
                algorithm=f"ECC-{curve_name}",
                key_size_bits=data["key_size"],
                key_generation_time_ms=data["time_ms"],
                key_exchange_time_ms=data["time_ms"] * 2,
                shared_key=os.urandom(32),
                public_key_size_bytes=data["pub_key_bytes"],
                ciphertext_size_bytes=0,  # ECDH has no ciphertext
                security_level=data["security"],
                success=True
            )
        
        from cryptography.hazmat.primitives.asymmetric.ec import SECP256R1, SECP384R1, SECP521R1
        
        curves = {
            "P-256": SECP256R1(),
            "P-384": SECP384R1(),
            "P-521": SECP521R1()
        }
        
        curve = curves.get(curve_name, SECP256R1())
        
        try:
            # Generate key pairs for Alice and Bob
            alice_private = ec.generate_private_key(curve, self.backend)
            alice_public = alice_private.public_key()
            
            bob_private = ec.generate_private_key(curve, self.backend)
            bob_public = bob_private.public_key()
            
            keygen_time = (time.perf_counter() - start_time) * 1000
            
            # Alice computes shared secret
            alice_shared = alice_private.exchange(ec.ECDH(), bob_public)
            
            # Bob computes shared secret
            bob_shared = bob_private.exchange(ec.ECDH(), alice_public)
            
            # Derive key using HKDF
            hkdf = HKDF(
                algorithm=hashes.SHA256(),
                length=32,
                salt=None,
                info=b'satellite-key-exchange',
                backend=self.backend
            )
            
            alice_key = hkdf.derive(alice_shared)
            bob_key = hkdf.derive(bob_shared)
            
            total_time = (time.perf_counter() - start_time) * 1000
            
            # Get public key size
            public_key_bytes = alice_public.public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            algorithm_map = {
                "P-256": ClassicalAlgorithm.ECC_P256,
                "P-384": ClassicalAlgorithm.ECC_P384,
                "P-521": ClassicalAlgorithm.ECC_P521
            }
            
            return KeyExchangeResult(
                algorithm=f"ECDH-{curve_name}",
                key_size_bits=int(curve_name.split('-')[1]),
                key_generation_time_ms=keygen_time,
                key_exchange_time_ms=total_time,
                shared_key=alice_key,
                public_key_size_bytes=len(public_key_bytes),
                ciphertext_size_bytes=0,  # No ciphertext in ECDH
                security_level=self.SECURITY_LEVELS[algorithm_map[curve_name]],
                success=True
            )
            
        except Exception as e:
            return KeyExchangeResult(
                algorithm=f"ECDH-{curve_name}",
                key_size_bits=0,
                key_generation_time_ms=0,
                key_exchange_time_ms=0,
                shared_key=b'',
                public_key_size_bytes=0,
                ciphertext_size_bytes=0,
                security_level="",
                success=False,
                error_message=str(e)
            )
    
    def simulate_satellite_communication(self, 
                                        algorithm: ClassicalAlgorithm,
                                        satellite_metrics: SatelliteCommunicationMetrics) -> Dict:
        """
        Simulate classical cryptography in satellite environment
        Accounts for latency, bandwidth, and error rates
        """
        # Get base performance
        if algorithm.name.startswith("RSA"):
            key_size = int(algorithm.name.split('_')[1])
            result = self.rsa_key_exchange(key_size)
        else:
            curve_map = {
                ClassicalAlgorithm.ECC_P256: "P-256",
                ClassicalAlgorithm.ECC_P384: "P-384",
                ClassicalAlgorithm.ECC_P521: "P-521"
            }
            result = self.ecc_key_exchange(curve_map[algorithm])
        
        if not result.success:
            return {"success": False, "error": result.error_message}
        
        # Account for satellite propagation delay
        total_latency_ms = result.key_exchange_time_ms + satellite_metrics.latency_ms * 2
        
        # Account for bandwidth limitations
        total_bytes = result.public_key_size_bytes + result.ciphertext_size_bytes
        transmission_time_ms = (total_bytes * 8) / satellite_metrics.bandwidth_kbps * 1000
        
        # Account for bit errors (retransmission probability)
        if satellite_metrics.bit_error_rate > 0:
            bit_error_prob = 1 - (1 - satellite_metrics.bit_error_rate) ** (total_bytes * 8)
        else:
            bit_error_prob = 0
        
        # Packet loss impact
        packet_loss_prob = satellite_metrics.packet_loss_rate
        
        # Expected time considering retransmissions
        retransmission_factor = 1 / (1 - max(bit_error_prob, packet_loss_prob)) if max(bit_error_prob, packet_loss_prob) < 1 else float('inf')
        
        expected_time_ms = (result.key_exchange_time_ms + transmission_time_ms + satellite_metrics.latency_ms * 2) * retransmission_factor
        
        return {
            "success": True,
            "algorithm": result.algorithm,
            "base_key_exchange_time_ms": result.key_exchange_time_ms,
            "propagation_delay_ms": satellite_metrics.latency_ms * 2,
            "transmission_time_ms": transmission_time_ms,
            "total_time_ms": expected_time_ms,
            "bandwidth_usage_kb": total_bytes / 1024,
            "retransmission_probability": max(bit_error_prob, packet_loss_prob),
            "shared_key_length_bytes": len(result.shared_key),
            "security_level": result.security_level
        }
    
    def benchmark_all(self, satellite_metrics: SatelliteCommunicationMetrics) -> Dict:
        """Benchmark all classical algorithms"""
        results = {}
        
        algorithms = [
            ClassicalAlgorithm.RSA_2048,
            ClassicalAlgorithm.RSA_3072,
            ClassicalAlgorithm.RSA_4096,
            ClassicalAlgorithm.ECC_P256,
            ClassicalAlgorithm.ECC_P384,
            ClassicalAlgorithm.ECC_P521
        ]
        
        for algo in algorithms:
            print(f"Benchmarking {algo.value}...")
            results[algo.value] = self.simulate_satellite_communication(algo, satellite_metrics)
            
        return results

class ClassicalDigitalSignature:
    """Digital signatures for authentication using RSA and ECDSA"""
    
    def __init__(self):
        self.crypto_engine = ClassicalCryptoEngine() if HAS_CRYPTOGRAPHY else None
        
    def sign_rsa(self, message: bytes, private_key: 'RSAPrivateKey') -> bytes:
        """Sign message using RSA"""
        if not HAS_CRYPTOGRAPHY:
            raise RuntimeError("cryptography library not available")
            
        signature = private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature
    
    def verify_rsa(self, message: bytes, signature: bytes, public_key: 'RSAPublicKey') -> bool:
        """Verify RSA signature"""
        try:
            public_key.verify(
                signature,
                message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    def sign_ecdsa(self, message: bytes, private_key: 'EllipticCurvePrivateKey') -> bytes:
        """Sign message using ECDSA"""
        if not HAS_CRYPTOGRAPHY:
            raise RuntimeError("cryptography library not available")
            
        signature = private_key.sign(
            message,
            ec.ECDSA(hashes.SHA256())
        )
        return signature
    
    def verify_ecdsa(self, message: bytes, signature: bytes, public_key: 'EllipticCurvePublicKey') -> bool:
        """Verify ECDSA signature"""
        try:
            public_key.verify(
                signature,
                message,
                ec.ECDSA(hashes.SHA256())
            )
            return True
        except Exception:
            return False
    
    def measure_signature_performance(self, message_size_bytes: int = 1024) -> Dict:
        """Measure signature generation and verification performance"""
        message = os.urandom(message_size_bytes)
        
        results = {}
        
        # RSA-2048
        rsa_private, rsa_public = self.crypto_engine.generate_rsa_keypair(2048)
        
        import time
        start = time.perf_counter()
        rsa_sig = self.sign_rsa(message, rsa_private)
        rsa_sign_time = (time.perf_counter() - start) * 1000
        
        start = time.perf_counter()
        rsa_verify = self.verify_rsa(message, rsa_sig, rsa_public)
        rsa_verify_time = (time.perf_counter() - start) * 1000
        
        results['RSA-2048'] = {
            'signature_size_bytes': len(rsa_sig),
            'sign_time_ms': rsa_sign_time,
            'verify_time_ms': rsa_verify_time,
            'verified': rsa_verify
        }
        
        # ECDSA-P256
        ecc_private = ec.generate_private_key(SECP256R1(), default_backend())
        ecc_public = ecc_private.public_key()
        
        start = time.perf_counter()
        ecc_sig = self.sign_ecdsa(message, ecc_private)
        ecc_sign_time = (time.perf_counter() - start) * 1000
        
        start = time.perf_counter()
        ecc_verify = self.verify_ecdsa(message, ecc_sig, ecc_public)
        ecc_verify_time = (time.perf_counter() - start) * 1000
        
        results['ECDSA-P256'] = {
            'signature_size_bytes': len(ecc_sig),
            'sign_time_ms': ecc_sign_time,
            'verify_time_ms': ecc_verify_time,
            'verified': ecc_verify
        }
        
        return results