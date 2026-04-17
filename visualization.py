"""
Visualization module for cryptographic comparison
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from typing import Dict, List

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class CryptoVisualizer:
    """Visualization tools for cryptographic comparison"""
    
    @staticmethod
    def plot_performance_comparison(df: pd.DataFrame, save_path: str = "performance_comparison.png"):
        """Plot performance comparison of all mechanisms"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # 1. Key exchange time (log scale)
        ax1 = axes[0, 0]
        mechanisms = df['mechanism'].values
        times = df['key_exchange_time_ms'].values
        
        colors = ['#2ecc71' if qr else '#e74c3c' for qr in df['quantum_resistant']]
        bars = ax1.barh(mechanisms, times, color=colors)
        ax1.set_xlabel('Key Exchange Time (ms)')
        ax1.set_title('Key Exchange Performance (log scale)')
        ax1.set_xscale('log')
        
        # Add quantum-resistant legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#2ecc71', label='Quantum-Resistant'),
            Patch(facecolor='#e74c3c', label='Classical')
        ]
        ax1.legend(handles=legend_elements, loc='lower right')
        
        # 2. Bandwidth usage
        ax2 = axes[0, 1]
        ax2.barh(mechanisms, df['bandwidth_usage_kb'], color=colors)
        ax2.set_xlabel('Bandwidth Usage (KB)')
        ax2.set_title('Bandwidth Consumption')
        
        # 3. Security score
        ax3 = axes[1, 0]
        scores = df['satellite_suitability_score']
        ax3.barh(mechanisms, scores, color=colors)
        ax3.set_xlabel('Satellite Suitability Score (0-10)')
        ax3.set_title('Satellite Suitability Score')
        ax3.set_xlim(0, 10)
        
        # 4. Overall comparison (normalized)
        ax4 = axes[1, 1]
        
        # Normalize metrics
        time_norm = 1 - (times - times.min()) / (times.max() - times.min()) if times.max() > times.min() else 1
        bw_norm = 1 - (df['bandwidth_usage_kb'] - df['bandwidth_usage_kb'].min()) / (df['bandwidth_usage_kb'].max() - df['bandwidth_usage_kb'].min())
        security_norm = scores / 10
        
        x = np.arange(len(mechanisms))
        width = 0.25
        
        ax4.bar(x - width, time_norm, width, label='Speed (normalized)', color='#3498db')
        ax4.bar(x, bw_norm, width, label='Bandwidth Efficiency', color='#2ecc71')
        ax4.bar(x + width, security_norm, width, label='Security Score', color='#e74c3c')
        
        ax4.set_xlabel('Mechanism')
        ax4.set_ylabel('Normalized Score')
        ax4.set_title('Overall Comparison (Higher is Better)')
        ax4.set_xticks(x)
        ax4.set_xticklabels(mechanisms, rotation=45, ha='right')
        ax4.legend()
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Performance comparison saved to {save_path}")
    
    @staticmethod
    def plot_security_heatmap(df: pd.DataFrame, save_path: str = "security_heatmap.png"):
        """Plot security characteristics heatmap"""
        # Select relevant columns
        metrics = ['key_exchange_time_ms', 'bandwidth_usage_kb', 
                  'satellite_suitability_score', 'protocol_overhead']
        
        # Normalize data
        normalized_data = df[metrics].copy()
        for col in metrics:
            if normalized_data[col].max() > normalized_data[col].min():
                normalized_data[col] = (normalized_data[col] - normalized_data[col].min()) / \
                                      (normalized_data[col].max() - normalized_data[col].min())
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        im = ax.imshow(normalized_data.T, cmap='RdYlGn', aspect='auto')
        
        # Set labels
        ax.set_xticks(np.arange(len(df)))
        ax.set_yticks(np.arange(len(metrics)))
        ax.set_xticklabels(df['mechanism'].values, rotation=45, ha='right')
        ax.set_yticklabels(metrics)
        
        # Add colorbar
        plt.colorbar(im, ax=ax, label='Normalized Score (1=Best)')
        
        ax.set_title('Security Mechanism Performance Heatmap\n(Green = Better)')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Security heatmap saved to {save_path}")
    
    @staticmethod
    def plot_scenario_comparison(scenario_results: Dict[str, List[Dict]], 
                                 save_path: str = "scenario_comparison.png"):
        """Plot comparison across different satellite scenarios"""
        
        scenarios = list(scenario_results.keys())
        
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        
        # Extract best mechanism for each scenario
        best_mechanisms = []
        best_times = []
        best_scores = []
        
        for scenario in scenarios:
            df_scenario = pd.DataFrame(scenario_results[scenario])
            best_idx = df_scenario['satellite_suitability_score'].idxmax()
            best_mechanisms.append(df_scenario.loc[best_idx, 'mechanism'])
            best_times.append(df_scenario.loc[best_idx, 'key_exchange_time_ms'])
            best_scores.append(df_scenario.loc[best_idx, 'satellite_suitability_score'])
        
        # Plot 1: Best mechanism per scenario
        ax1 = axes[0]
        ax1.bar(scenarios, [1] * len(scenarios), color=['#2ecc71' if 'QKD' in m or 'Kyber' in m else '#e74c3c' 
                                                         for m in best_mechanisms])
        ax1.set_xticklabels(scenarios, rotation=45, ha='right')
        ax1.set_title('Best Security Mechanism')
        ax1.set_yticks([])
        
        for i, (scenario, mechanism) in enumerate(zip(scenarios, best_mechanisms)):
            ax1.text(i, 0.5, mechanism, ha='center', va='center', fontsize=9, rotation=90)
        
        # Plot 2: Performance time
        ax2 = axes[1]
        ax2.bar(scenarios, best_times, color='#3498db')
        ax2.set_ylabel('Time (ms)')
        ax2.set_title('Best Mechanism Time')
        ax2.set_xticklabels(scenarios, rotation=45, ha='right')
        ax2.set_yscale('log')
        
        # Plot 3: Security score
        ax3 = axes[2]
        ax3.bar(scenarios, best_scores, color='#e74c3c')
        ax3.set_ylabel('Suitability Score (0-10)')
        ax3.set_title('Security Suitability Score')
        ax3.set_xticklabels(scenarios, rotation=45, ha='right')
        ax3.set_ylim(0, 10)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Scenario comparison saved to {save_path}")
    
    @staticmethod
    def plot_qkd_performance(qkd_results: Dict, save_path: str = "qkd_performance.png"):
        """Plot QKD-specific performance metrics"""
        
        fig, axes = plt.subplots(1, 3, figsize=(14, 4))
        
        protocols = list(qkd_results.keys())
        
        # Extract metrics
        qbers = [qkd_results[p].get('qber', 0) for p in protocols]
        key_rates = [qkd_results[p].get('secret_key_rate', 0) for p in protocols]
        final_keys = [qkd_results[p].get('final_key_length', 0) for p in protocols]
        
        # QBER comparison
        ax1 = axes[0]
        ax1.bar(protocols, qbers, color=['#e74c3c', '#3498db'])
        ax1.axhline(y=0.11, color='r', linestyle='--', label='Security Threshold (11%)')
        ax1.set_ylabel('QBER')
        ax1.set_title('Quantum Bit Error Rate')
        ax1.legend()
        ax1.set_ylim(0, max(0.2, max(qbers) * 1.1))
        
        # Secret key rate
        ax2 = axes[1]
        ax2.bar(protocols, key_rates, color=['#e74c3c', '#3498db'])
        ax2.set_ylabel('Secret Key Rate')
        ax2.set_title('Secret Key Fraction')
        ax2.set_ylim(0, 1)
        
        # Final key length
        ax3 = axes[2]
        ax3.bar(protocols, final_keys, color=['#e74c3c', '#3498db'])
        ax3.set_ylabel('Key Length (bits)')
        ax3.set_title('Final Key Size')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"QKD performance plot saved to {save_path}")
    
    @staticmethod
    def plot_radar_chart(df: pd.DataFrame, save_path: str = "radar_comparison.png"):
        """Radar chart for multi-dimensional comparison"""
        
        from math import pi
        
        # Select top 4 mechanisms for clarity
        top_mechanisms = df.nsmallest(4, 'final_rank')['mechanism'].values
        
        # Metrics for radar
        metrics = ['Speed (faster is better)', 'Bandwidth Efficiency', 
                  'Security Score', 'Quantum Resistance', 'Maturity']
        
        # Prepare data
        data = []
        for mechanism in top_mechanisms:
            row = df[df['mechanism'] == mechanism].iloc[0]
            
            # Convert metrics to 0-10 scale
            time_min = df['key_exchange_time_ms'].min()
            time_max = df['key_exchange_time_ms'].max()
            if time_max > time_min:
                speed_score = 10 * (1 - (row['key_exchange_time_ms'] - time_min) / (time_max - time_min))
            else:
                speed_score = 10  # All times are equal, assign max score
            
            bw_min = df['bandwidth_usage_kb'].min()
            bw_max = df['bandwidth_usage_kb'].max()
            if bw_max > bw_min:
                bw_score = 10 * (1 - (row['bandwidth_usage_kb'] - bw_min) / (bw_max - bw_min))
            else:
                bw_score = 10  # All bandwidths are equal, assign max score
            
            security_score = row['satellite_suitability_score']
            quantum_score = 10 if row['quantum_resistant'] else 2
            maturity_score = 8 if 'RSA' in row['mechanism'] or 'ECC' in row['mechanism'] else \
                           5 if 'Kyber' in row['mechanism'] else 3
            
            data.append([speed_score, bw_score, security_score, quantum_score, maturity_score])
        
        # Radar chart
        angles = [n / float(len(metrics)) * 2 * pi for n in range(len(metrics))]
        angles += angles[:1]
        
        fig, ax = plt.subplots(figsize=(10, 8), subplot_kw=dict(projection='polar'))
        
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12']
        
        for i, mechanism_data in enumerate(data):
            values = mechanism_data + mechanism_data[:1]
            ax.plot(angles, values, 'o-', linewidth=2, label=top_mechanisms[i], color=colors[i])
            ax.fill(angles, values, alpha=0.25, color=colors[i])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics)
        ax.set_ylim(0, 10)
        ax.set_title('Security Mechanism Radar Comparison\n(Higher = Better)', size=14, pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        ax.grid(True)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Radar chart saved to {save_path}")