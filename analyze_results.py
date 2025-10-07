#!/usr/bin/env python3
"""
Analyze and visualize QAOA k-XOR results from supercomputer runs.
"""

import json
import sys
import matplotlib.pyplot as plt
import numpy as np

def load_results(filename):
    """Load results from JSON file."""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: File '{filename}' is not valid JSON.")
        sys.exit(1)

def print_summary(data):
    """Print a summary of the results."""
    print("="*80)
    print("QAOA k-XOR EXPERIMENT RESULTS SUMMARY")
    print("="*80)
    
    metadata = data['metadata']
    params = data['fixed_parameters']
    
    print(f"\nExperiment: {metadata['experiment_name']}")
    print(f"Start time: {metadata.get('start_time', 'N/A')}")
    print(f"End time: {metadata.get('end_time', 'N/A')}")
    if 'total_runtime_hours' in metadata:
        print(f"Total runtime: {metadata['total_runtime_hours']:.2f} hours")
    
    print(f"\nFixed Parameters:")
    print(f"  k-XOR size:          {params['k']}")
    print(f"  Noise probability:   {params['noise_probability']}")
    print(f"  QAOA layers (p):     {params['p_layers']}")
    
    print(f"\n{'N':>4} {'M':>5} {'Overlap':>12} {'Energy':>12} {'Time(s)':>10} {'Iters':>7} {'Status':>10}")
    print("-"*75)
    
    experiments = data['experiments']
    for exp in experiments:
        if 'failed' in exp and exp['failed']:
            N = exp.get('N', '?')
            print(f"{N:>4} {'---':>5} {'---':>12} {'---':>12} {'---':>10} {'---':>7} {'FAILED':>10}")
        else:
            ep = exp['experiment_params']
            qr = exp['qaoa_results']
            tm = exp['timing']
            
            N = ep['N']
            M = ep['M']
            overlap = qr['optimal_overlap']
            energy = qr['final_energy']
            time_s = tm['total_experiment_time_seconds']
            iters = qr['num_iterations']
            
            print(f"{N:>4} {M:>5} {overlap:>12.6f} {energy:>12.6f} {time_s:>10.1f} {iters:>7} {'SUCCESS':>10}")
    
    print("="*80)

def plot_results(data, save_prefix='qaoa_analysis'):
    """Create visualization plots of the results."""
    experiments = [exp for exp in data['experiments'] if 'failed' not in exp or not exp['failed']]
    
    if not experiments:
        print("No successful experiments to plot.")
        return
    
    # Extract data
    N_vals = [exp['experiment_params']['N'] for exp in experiments]
    M_vals = [exp['experiment_params']['M'] for exp in experiments]
    overlaps = [exp['qaoa_results']['optimal_overlap'] for exp in experiments]
    energies = [exp['qaoa_results']['final_energy'] for exp in experiments]
    times = [exp['timing']['total_experiment_time_seconds'] for exp in experiments]
    iters = [exp['qaoa_results']['num_iterations'] for exp in experiments]
    noise_rates = [exp['experiment_params']['actual_noise_rate'] for exp in experiments]
    
    params = data['fixed_parameters']
    
    # Create figure with subplots
    fig = plt.figure(figsize=(16, 10))
    
    # Plot 1: Overlap vs N
    ax1 = plt.subplot(2, 3, 1)
    ax1.plot(N_vals, overlaps, 'bo-', linewidth=2, markersize=10)
    ax1.set_xlabel('N (Problem Size)', fontsize=12)
    ax1.set_ylabel('Overlap with Planted Solution', fontsize=12)
    ax1.set_title(f'Solution Quality vs Problem Size\n(p={params["p_layers"]}, k={params["k"]}, noise={params["noise_probability"]})', 
                  fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(N_vals)
    
    # Plot 2: Energy vs N
    ax2 = plt.subplot(2, 3, 2)
    ax2.plot(N_vals, energies, 'ro-', linewidth=2, markersize=10)
    ax2.set_xlabel('N (Problem Size)', fontsize=12)
    ax2.set_ylabel('Final Energy', fontsize=12)
    ax2.set_title('Energy vs Problem Size', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(N_vals)
    
    # Plot 3: Time vs N
    ax3 = plt.subplot(2, 3, 3)
    ax3.semilogy(N_vals, times, 'go-', linewidth=2, markersize=10)
    ax3.set_xlabel('N (Problem Size)', fontsize=12)
    ax3.set_ylabel('Runtime (seconds, log scale)', fontsize=12)
    ax3.set_title('Computational Time vs Problem Size', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.set_xticks(N_vals)
    
    # Plot 4: Overlap vs M
    ax4 = plt.subplot(2, 3, 4)
    ax4.plot(M_vals, overlaps, 'mo-', linewidth=2, markersize=10)
    ax4.set_xlabel('M (Number of Clauses)', fontsize=12)
    ax4.set_ylabel('Overlap', fontsize=12)
    ax4.set_title(f'Solution Quality vs Number of Clauses\n(M = 0.5 × N²)', 
                  fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    
    # Plot 5: Iterations vs N
    ax5 = plt.subplot(2, 3, 5)
    ax5.plot(N_vals, iters, 'co-', linewidth=2, markersize=10)
    ax5.set_xlabel('N (Problem Size)', fontsize=12)
    ax5.set_ylabel('Optimization Iterations', fontsize=12)
    ax5.set_title('Convergence Iterations vs Problem Size', fontsize=12, fontweight='bold')
    ax5.grid(True, alpha=0.3)
    ax5.set_xticks(N_vals)
    
    # Plot 6: Actual vs Target Noise
    ax6 = plt.subplot(2, 3, 6)
    target_noise = [params['noise_probability']] * len(N_vals)
    ax6.plot(N_vals, noise_rates, 'ro-', linewidth=2, markersize=10, label='Actual')
    ax6.plot(N_vals, target_noise, 'b--', linewidth=2, label='Target')
    ax6.set_xlabel('N (Problem Size)', fontsize=12)
    ax6.set_ylabel('Noise Rate', fontsize=12)
    ax6.set_title('Noise Rate Analysis', fontsize=12, fontweight='bold')
    ax6.grid(True, alpha=0.3)
    ax6.set_xticks(N_vals)
    ax6.legend(fontsize=10)
    
    plt.tight_layout()
    
    filename = f"{save_prefix}_plots.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"\n✓ Plots saved to: {filename}")
    
    # Create a second figure for overlap details
    fig2, ax = plt.subplots(figsize=(12, 7))
    
    ax.plot(N_vals, overlaps, 'bo-', linewidth=3, markersize=12, label='Overlap')
    
    # Add data labels
    for i, (n, o) in enumerate(zip(N_vals, overlaps)):
        ax.annotate(f'{o:.4f}', 
                   xy=(n, o), 
                   xytext=(0, 10), 
                   textcoords='offset points',
                   ha='center',
                   fontsize=10,
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
    
    ax.set_xlabel('N (Number of Spins)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Overlap with Planted Solution', fontsize=14, fontweight='bold')
    ax.set_title(f'QAOA Performance: Overlap vs Problem Size\n'
                f'k={params["k"]}-XOR, p={params["p_layers"]} layers, '
                f'noise={params["noise_probability"]}', 
                fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xticks(N_vals)
    ax.legend(fontsize=12)
    
    plt.tight_layout()
    filename2 = f"{save_prefix}_overlap_detail.png"
    plt.savefig(filename2, dpi=150, bbox_inches='tight')
    print(f"✓ Detailed overlap plot saved to: {filename2}")
    
    plt.show()

def export_csv(data, filename='qaoa_results.csv'):
    """Export results to CSV format."""
    experiments = [exp for exp in data['experiments'] if 'failed' not in exp or not exp['failed']]
    
    if not experiments:
        print("No successful experiments to export.")
        return
    
    with open(filename, 'w') as f:
        # Header
        f.write("N,M,k,noise_target,noise_actual,p_layers,overlap,energy,time_s,iterations\n")
        
        # Data rows
        params = data['fixed_parameters']
        for exp in experiments:
            ep = exp['experiment_params']
            qr = exp['qaoa_results']
            tm = exp['timing']
            
            f.write(f"{ep['N']},{ep['M']},{params['k']},{params['noise_probability']},"
                   f"{ep['actual_noise_rate']:.6f},{params['p_layers']},"
                   f"{qr['optimal_overlap']:.6f},{qr['final_energy']:.6f},"
                   f"{tm['total_experiment_time_seconds']:.2f},{qr['num_iterations']}\n")
    
    print(f"✓ Results exported to CSV: {filename}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_results.py <results_file.json>")
        print("\nExample:")
        print("  python analyze_results.py qaoa_final_results_noise0.25_p6.json")
        sys.exit(1)
    
    filename = sys.argv[1]
    print(f"Loading results from: {filename}\n")
    
    data = load_results(filename)
    
    # Print summary
    print_summary(data)
    
    # Export CSV
    csv_name = filename.replace('.json', '.csv')
    export_csv(data, csv_name)
    
    # Create plots
    prefix = filename.replace('.json', '')
    plot_results(data, prefix)
    
    print("\n" + "="*80)
    print("Analysis complete!")
    print("="*80)

if __name__ == "__main__":
    main()
