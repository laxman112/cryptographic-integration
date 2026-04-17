"""
Unified Cryptographic Integration Framework
Integrates Classical, PQC, and QKD for satellite communications
"""

import json
import time
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

from classical_crypto import ClassicalCryptoEngine, SatelliteCommunicationMetrics, ClassicalAlgorithm
from pqc_crypto import PQCryptoEngine, PQKEMResult, PQSignatureResult
from qkd_protocols import BB84Protocol, E91Protocol, QKDResult

class SecurityMechanism(Enum):
    """Available security mechanisms"""
    CLASSICAL_RSA = "Classical_RSA"
    CLASSICAL_ECC = "Classical_ECC"
    PQC_KYBER = "PQC_Kyber"
    PQC_DILITHIUM = "PQC_Dilithium"
    QKD_BB84 = "QKD_BB84"
    QKD_E91 = "QKD_E91"
    HYBRID_CLASSICAL_PQC = "Hybrid_Classical_PQC"
    HYBRID_PQC_QKD = "Hybrid_PQC_QKD"

@dataclass
class SecurityComparisonResult:
    """Comprehensive comparison of security mechanisms"""
    mechanism: str
    key_exchange_time_ms: float
    bandwidth_usage_kb: float
    security_level: str
    quantum_resistant: bool
    key_size_bits: int
    protocol_overhead: float
    satellite_suitability_score: float  # 0-10 score
    limitations: List[str]
    advantages: List[str]

class CryptographicIntegrationFramework:
    """
    Unified framework integrating all three security mechanisms
    """
    
    def __init__(self):
        self.classical_engine = ClassicalCryptoEngine()
        self.pqc_engine = PQCryptoEngine()
        self.bb84 = BB84Protocol()
        self.e91 = E91Protocol()
        
        self.comparison_results = []
        
    def evaluate_classical(self, satellite_metrics: SatelliteCommunicationMetrics) -> Dict:
        """Evaluate classical cryptography performance"""
        results = self.classical_engine.benchmark_all(satellite_metrics)
        return results
    
    def evaluate_pqc(self, satellite_metrics: SatelliteCommunicationMetrics) -> Dict:
        """Evaluate PQC performance"""
        results = {}
        
        # Test different Kyber variants
        for variant in ["KYBER_512", "KYBER_768", "KYBER_1024"]:
            pqc_result = self.pqc_engine.benchmark_satellite_scenario(
                variant=variant,
                satellite_latency_ms=satellite_metrics.latency_ms,
                satellite_bandwidth_kbps=satellite_metrics.bandwidth_kbps,
                bit_error_rate=satellite_metrics.bit_error_rate
            )
            results[variant] = pqc_result
            
        # Test Dilithium signatures
        for variant in ["DILITHIUM_2", "DILITHIUM_3", "DILITHIUM_5"]:
            sig_result = self.pqc_engine.dilithium_signature(variant)
            results[variant] = {
                "signature": asdict(sig_result) if sig_result.success else {"success": False}
            }
            
        return results
    
    def evaluate_qkd(self, satellite_metrics: SatelliteCommunicationMetrics) -> Dict:
        """Evaluate QKD performance"""
        results = {}
        
        # Map satellite SNR to quantum channel error rate
        snr_db = satellite_metrics.snr_db
        if snr_db > 20:
            qkd_error_rate = 0.01
        elif snr_db > 10:
            qkd_error_rate = 0.03
        elif snr_db > 0:
            qkd_error_rate = 0.08
        else:
            qkd_error_rate = 0.15
            
        # BB84
        bb84_result = self.bb84.run(
            num_qubits=1000,
            channel_error_rate=qkd_error_rate,
            eavesdropping_intensity=0.0
        )
        results["BB84"] = asdict(bb84_result)
        
        # E91
        e91_result = self.e91.run(
            num_pairs=1000,
            channel_error_rate=qkd_error_rate
        )
        results["E91"] = asdict(e91_result)
        
        return results
    
    def compare_all_mechanisms(self, satellite_metrics: SatelliteCommunicationMetrics) -> pd.DataFrame:
        """
        Compare all security mechanisms under identical satellite conditions
        """
        print("\n" + "="*80)
        print("COMPARATIVE ANALYSIS OF SECURITY MECHANISMS")
        print(f"Satellite Conditions: SNR={satellite_metrics.snr_db}dB, "
              f"Latency={satellite_metrics.latency_ms}ms, "
              f"Bandwidth={satellite_metrics.bandwidth_kbps}kbps")
        print("="*80)
        
        comparison_list = []
        
        # 1. Classical RSA-2048
        print("\n1. Evaluating Classical RSA-2048...")
        classical_rsa = self.classical_engine.simulate_satellite_communication(
            ClassicalAlgorithm.RSA_2048, satellite_metrics
        )
        if classical_rsa.get("success"):
            comparison_list.append(SecurityComparisonResult(
                mechanism="RSA-2048",
                key_exchange_time_ms=classical_rsa["total_time_ms"],
                bandwidth_usage_kb=classical_rsa["bandwidth_usage_kb"],
                security_level="128-bit classical",
                quantum_resistant=False,
                key_size_bits=2048,
                protocol_overhead=classical_rsa["retransmission_probability"],
                satellite_suitability_score=7.5,
                limitations=["Not quantum-resistant", "Large key sizes", "Slow key generation"],
                advantages=["Well-understood", "Widely deployed", "Mature standards"]
            ))
        
        # 2. Classical ECC-P256
        print("2. Evaluating Classical ECC-P256...")
        classical_ecc = self.classical_engine.simulate_satellite_communication(
            ClassicalAlgorithm.ECC_P256, satellite_metrics
        )
        if classical_ecc.get("success"):
            comparison_list.append(SecurityComparisonResult(
                mechanism="ECC-P256",
                key_exchange_time_ms=classical_ecc["total_time_ms"],
                bandwidth_usage_kb=classical_ecc["bandwidth_usage_kb"],
                security_level="128-bit classical",
                quantum_resistant=False,
                key_size_bits=256,
                protocol_overhead=classical_ecc["retransmission_probability"],
                satellite_suitability_score=8.5,
                limitations=["Not quantum-resistant", "Patent concerns (historical)"],
                advantages=["Smaller keys than RSA", "Faster than RSA", "Low bandwidth"]
            ))
        
        # 3. PQC Kyber-768
        print("3. Evaluating PQC Kyber-768...")
        pqc_kyber = self.pqc_engine.benchmark_satellite_scenario(
            variant="KYBER_768",
            satellite_latency_ms=satellite_metrics.latency_ms,
            satellite_bandwidth_kbps=satellite_metrics.bandwidth_kbps,
            bit_error_rate=satellite_metrics.bit_error_rate
        )
        if pqc_kyber.get("success"):
            comparison_list.append(SecurityComparisonResult(
                mechanism="Kyber-768 (PQC)",
                key_exchange_time_ms=pqc_kyber["total_time_ms"],
                bandwidth_usage_kb=pqc_kyber["bandwidth_usage_kb"],
                security_level="NIST Level 3 (192-bit equivalent)",
                quantum_resistant=True,
                key_size_bits=768,
                protocol_overhead=pqc_kyber["satellite_metrics"]["retransmission_probability"],
                satellite_suitability_score=9.0,
                limitations=["Newer standard", "Larger keys than ECC"],
                advantages=["Quantum-resistant", "Fast operations", "NIST standardized"]
            ))
        
        # 4. QKD BB84
        print("4. Evaluating QKD BB84...")
        qkd_result = self.evaluate_qkd(satellite_metrics)
        bb84_data = qkd_result.get("BB84", {})
        
        qkd_suitability = 10.0 if bb84_data.get("is_secure", False) else 5.0
        qkd_time_estimate = bb84_data.get("time_ms", 1000)  # QKD takes longer
        
        comparison_list.append(SecurityComparisonResult(
            mechanism="BB84 QKD",
            key_exchange_time_ms=qkd_time_estimate,
            bandwidth_usage_kb=0.1,  # QKD key rate is typically 1-10 kbps
            security_level="Information-theoretic secure",
            quantum_resistant=True,
            key_size_bits=bb84_data.get("final_key_length", 0),
            protocol_overhead=bb84_data.get("qber", 0.11),
            satellite_suitability_score=qkd_suitability,
            limitations=["Distance limited", "Requires optical links", "High equipment cost"],
            advantages=["Unconditional security", "Eavesdropping detection", "Future-proof"]
        ))
        
        # 5. QKD E91
        print("5. Evaluating QKD E91...")
        e91_data = qkd_result.get("E91", {})
        
        comparison_list.append(SecurityComparisonResult(
            mechanism="E91 QKD (Entanglement)",
            key_exchange_time_ms=e91_data.get("time_ms", 1200),
            bandwidth_usage_kb=0.1,  # QKD key rate is typically 1-10 kbps
            security_level="Information-theoretic secure (Device-independent)",
            quantum_resistant=True,
            key_size_bits=e91_data.get("final_key_length", 0),
            protocol_overhead=e91_data.get("qber", 0.11),
            satellite_suitability_score=8.0,
            limitations=["Requires entanglement source", "More complex than BB84"],
            advantages=["Stronger security assumptions", "Can detect more attacks"]
        ))
        
        # 6. Hybrid (Classical + PQC)
        print("6. Evaluating Hybrid Classical+PQC...")
        hybrid_result = self._evaluate_hybrid_classical_pqc(satellite_metrics)
        if hybrid_result.get("success"):
            print("Adding hybrid to comparison")
            comparison_list.append(SecurityComparisonResult(
                mechanism="Hybrid (RSA + Kyber)",
                key_exchange_time_ms=hybrid_result["total_time_ms"],
                bandwidth_usage_kb=hybrid_result["total_bandwidth_kb"],
                security_level="Defense-in-depth (Classical + Quantum)",
                quantum_resistant=True,
                key_size_bits=2048 + 768,
                protocol_overhead=hybrid_result.get("overhead", 0.05),
                satellite_suitability_score=9.5,
                limitations=["Increased bandwidth", "Complex implementation"],
                advantages=["Migration path", "Backward compatible", "Defense-in-depth"]
            ))
        
        # Create DataFrame
        df = pd.DataFrame([asdict(r) for r in comparison_list])
        
        # Add ranking - weighted for satellite communications (emphasize security)
        df['time_rank'] = df['key_exchange_time_ms'].rank()
        df['bandwidth_rank'] = df['bandwidth_usage_kb'].rank()
        df['security_rank'] = df['satellite_suitability_score'].rank(ascending=False)
        
        # For satellite communications, security is paramount due to long operational lifetime
        # Quantum resistance gets bonus weighting
        df['quantum_bonus'] = df['quantum_resistant'].astype(int) * 2.0
        df['overall_score'] = (
            df['time_rank'] * 0.2 + 
            df['bandwidth_rank'] * 0.2 + 
            df['security_rank'] * 0.4 +
            df['quantum_bonus'] * 0.2
        )
        df['final_rank'] = df['overall_score'].rank()
        
        self.comparison_results = df
        
        return df
    
    def _evaluate_hybrid_classical_pqc(self, satellite_metrics: SatelliteCommunicationMetrics) -> Dict:
        """Evaluate hybrid classical + PQC approach"""
        # Get individual performances
        classical = self.classical_engine.simulate_satellite_communication(
            ClassicalAlgorithm.ECC_P256, satellite_metrics
        )
        
        pqc = self.pqc_engine.benchmark_satellite_scenario(
            variant="KYBER_768",
            satellite_latency_ms=satellite_metrics.latency_ms,
            satellite_bandwidth_kbps=satellite_metrics.bandwidth_kbps,
            bit_error_rate=satellite_metrics.bit_error_rate
        )
        
        if not classical.get("success") or not pqc.get("success"):
            return {"success": False}
            
        # Hybrid combines both (can be parallelized)
        total_time = max(classical["total_time_ms"], pqc["total_time_ms"])
        total_bandwidth = classical["bandwidth_usage_kb"] + pqc["bandwidth_usage_kb"]
        
        return {
            "success": True,
            "total_time_ms": total_time,
            "total_bandwidth_kb": total_bandwidth,
            "classical_component": classical["algorithm"],
            "pqc_component": pqc["algorithm"],
            "security_level": "Defense-in-depth (Classical + Quantum)",
            "overhead": max(classical["retransmission_probability"], 
                          pqc["satellite_metrics"]["retransmission_probability"])
        }
    
    def generate_report(self, df: pd.DataFrame, output_file: str = "security_comparison_report.json") -> Dict:
        """Generate comprehensive comparison report"""
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_mechanisms": len(df),
                "quantum_resistant_count": int(df['quantum_resistant'].sum()),
                "best_overall": df.loc[df['final_rank'].idxmin(), 'mechanism'],
                "fastest": df.loc[df['key_exchange_time_ms'].idxmin(), 'mechanism'],
                "most_bandwidth_efficient": df.loc[df['bandwidth_usage_kb'].idxmin(), 'mechanism'],
                "highest_security_score": df.loc[df['satellite_suitability_score'].idxmax(), 'mechanism']
            },
            "detailed_results": df.to_dict(orient='records'),
            "recommendations": {
                "short_term": "ECC-P256 or Kyber-768 for immediate deployment",
                "medium_term": "Hybrid Classical+PQC for migration",
                "long_term": "QKD for critical infrastructure, PQC for general purpose",
                "satellite_specific": self._generate_satellite_recommendations(df)
            }
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
            
        print(f"\nReport saved to {output_file}")
        
        return report
    
    def _generate_satellite_recommendations(self, df: pd.DataFrame) -> Dict:
        """Generate satellite-specific recommendations"""
        
        recommendations = {
            "leo_satellites": {
                "recommended": "Kyber-768",
                "reason": "Low latency, good performance, quantum-resistant"
            },
            "geo_satellites": {
                "recommended": "Hybrid Classical+PQC",
                "reason": "High latency makes QKD impractical, hybrid provides migration path"
            },
            "critical_infrastructure": {
                "recommended": "BB84 QKD + PQC backup",
                "reason": "Maximum security for sensitive applications"
            },
            "bandwidth_constrained": {
                "recommended": "ECC-P256 or Kyber-512",
                "reason": "Small key sizes minimize bandwidth usage"
            }
        }
        
        return recommendations
    
    def run_scenario_analysis(self):
        """Run analysis for multiple satellite scenarios"""
        
        scenarios = [
            # LEO satellite (good conditions)
            SatelliteCommunicationMetrics(
                latency_ms=10, bandwidth_kbps=10000, snr_db=25,
                bit_error_rate=1e-8, packet_loss_rate=1e-5
            ),
            # GEO satellite (high latency)
            SatelliteCommunicationMetrics(
                latency_ms=250, bandwidth_kbps=5000, snr_db=15,
                bit_error_rate=1e-7, packet_loss_rate=1e-4
            ),
            # Poor weather conditions
            SatelliteCommunicationMetrics(
                latency_ms=50, bandwidth_kbps=2000, snr_db=5,
                bit_error_rate=1e-5, packet_loss_rate=1e-3
            ),
            # Deep space (extreme)
            SatelliteCommunicationMetrics(
                latency_ms=5000, bandwidth_kbps=100, snr_db=-5,
                bit_error_rate=1e-4, packet_loss_rate=1e-2
            )
        ]
        
        scenario_names = ["LEO_Good", "GEO_Standard", "Bad_Weather", "Deep_Space"]
        
        all_results = {}
        
        for name, metrics in zip(scenario_names, scenarios):
            print(f"\n{'='*60}")
            print(f"Analyzing Scenario: {name}")
            print(f"{'='*60}")
            
            df = self.compare_all_mechanisms(metrics)
            all_results[name] = df.to_dict(orient='records')
            
            # Print best option for this scenario
            best = df.loc[df['final_rank'].idxmin()]
            print(f"\n✓ Best for {name}: {best['mechanism']}")
            print(f"  Time: {best['key_exchange_time_ms']:.2f}ms")
            print(f"  Security Score: {best['satellite_suitability_score']}/10")
            
        return all_results