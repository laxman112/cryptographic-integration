#!/usr/bin/env python3
"""
Main execution script for Cryptographic Integration Framework
"""

import sys
import argparse
from datetime import datetime
import pandas as pd

from classical_crypto import SatelliteCommunicationMetrics
from crypto_integration_framework import CryptographicIntegrationFramework
from visualization import CryptoVisualizer

def main():
    parser = argparse.ArgumentParser(description="Cryptographic Integration Framework for Satellite Communications")
    parser.add_argument('--mode', type=str, default='full',
                        choices=['full', 'classical', 'pqc', 'qkd', 'scenario', 'visualize'],
                        help='Execution mode')
    parser.add_argument('--scenario', type=str, default='geo',
                        choices=['leo', 'geo', 'bad_weather', 'deep_space'],
                        help='Satellite scenario')
    
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("CRYPTOGRAPHIC INTEGRATION FRAMEWORK")
    print("Classical | Post-Quantum | Quantum Key Distribution")
    print("="*80)
    
    # Initialize framework
    framework = CryptographicIntegrationFramework()
    
    # Define scenarios
    scenarios = {
        'leo': SatelliteCommunicationMetrics(
            latency_ms=10, bandwidth_kbps=10000, snr_db=25,
            bit_error_rate=1e-8, packet_loss_rate=1e-5
        ),
        'geo': SatelliteCommunicationMetrics(
            latency_ms=250, bandwidth_kbps=5000, snr_db=15,
            bit_error_rate=1e-7, packet_loss_rate=1e-4
        ),
        'bad_weather': SatelliteCommunicationMetrics(
            latency_ms=50, bandwidth_kbps=2000, snr_db=5,
            bit_error_rate=1e-5, packet_loss_rate=1e-3
        ),
        'deep_space': SatelliteCommunicationMetrics(
            latency_ms=5000, bandwidth_kbps=100, snr_db=-5,
            bit_error_rate=1e-4, packet_loss_rate=1e-2
        )
    }
    
    selected_metrics = scenarios[args.scenario]
    
    print(f"\nSatellite Scenario: {args.scenario.upper()}")
    print(f"  Latency: {selected_metrics.latency_ms}ms")
    print(f"  Bandwidth: {selected_metrics.bandwidth_kbps}kbps")
    print(f"  SNR: {selected_metrics.snr_db}dB")
    print(f"  BER: {selected_metrics.bit_error_rate:.1e}")
    
    if args.mode == 'full':
        # Full comparison
        df = framework.compare_all_mechanisms(selected_metrics)
        
        print("\n" + "="*80)
        print("COMPARISON RESULTS")
        print("="*80)
        print(df[['mechanism', 'key_exchange_time_ms', 'bandwidth_usage_kb', 
                  'satellite_suitability_score', 'quantum_resistant', 'final_rank']].to_string(index=False))
        
        # Generate report
        report = framework.generate_report(df)
        
        print("\n" + "="*80)
        print("RECOMMENDATIONS")
        print("="*80)
        print(f"Best Overall: {report['summary']['best_overall']}")
        print(f"Fastest: {report['summary']['fastest']}")
        print(f"Most Bandwidth Efficient: {report['summary']['most_bandwidth_efficient']}")
        print(f"Highest Security Score: {report['summary']['highest_security_score']}")
        
        # Generate visualizations
        visualizer = CryptoVisualizer()
        visualizer.plot_performance_comparison(df)
        visualizer.plot_security_heatmap(df)
        visualizer.plot_radar_chart(df)
        
    elif args.mode == 'classical':
        # Classical only
        print("\n" + "="*80)
        print("CLASSICAL CRYPTOGRAPHY EVALUATION")
        print("="*80)
        results = framework.evaluate_classical(selected_metrics)
        visualizer = CryptoVisualizer()
        for algo, result in results.items():
            if result.get('success'):
                print(f"\n{algo}:")
                print(f"  Time: {result['total_time_ms']:.2f}ms")
                print(f"  Bandwidth: {result['bandwidth_usage_kb']:.2f}KB")
                print(f"  Security: {result['security_level']}")
                
    elif args.mode == 'pqc':
        # PQC only
        print("\n" + "="*80)
        print("POST-QUANTUM CRYPTOGRAPHY EVALUATION")
        print("="*80)
        results = framework.evaluate_pqc(selected_metrics)
        visualizer = CryptoVisualizer()
        for algo, result in results.items():
            if result.get('success'):
                if 'KYBER' in algo:
                    print(f"\n{algo}:")
                    print(f"  Time: {result['total_time_ms']:.2f}ms")
                    print(f"  Bandwidth: {result['bandwidth_usage_kb']:.2f}KB")
                    print(f"  Security: {result['security_level']}")
                    
    elif args.mode == 'qkd':
        # QKD only
        print("\n" + "="*80)
        print("QUANTUM KEY DISTRIBUTION EVALUATION")
        print("="*80)
        results = framework.evaluate_qkd(selected_metrics)
        
        visualizer = CryptoVisualizer()
        visualizer.plot_qkd_performance(results)
        
        for protocol, result in results.items():
            print(f"\n{protocol}:")
            print(f"  QBER: {result['qber']*100:.2f}%")
            print(f"  Secure: {result['is_secure']}")
            print(f"  Secret Key Rate: {result['secret_key_rate']:.3f}")
            print(f"  Final Key Length: {result['final_key_length']} bits")
            
    elif args.mode == 'scenario':
        # Multi-scenario analysis
        print("\n" + "="*80)
        print("MULTI-SCENARIO ANALYSIS")
        print("="*80)
        
        all_results = framework.run_scenario_analysis()
        
        # Visualize scenario comparison
        visualizer = CryptoVisualizer()
        visualizer.plot_scenario_comparison(all_results)
        
    elif args.mode == 'visualize':
        # Load existing results and visualize
        import json
        try:
            with open('security_comparison_report.json', 'r') as f:
                report = json.load(f)
            
            df = pd.DataFrame(report['detailed_results'])
            visualizer = CryptoVisualizer()
            visualizer.plot_performance_comparison(df)
            visualizer.plot_security_heatmap(df)
            visualizer.plot_radar_chart(df)
            
        except FileNotFoundError:
            print("No existing results found. Run full comparison first.")
            return
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()