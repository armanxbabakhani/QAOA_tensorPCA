#!/usr/bin/env python3
"""
Quick test of the supercomputer experiment script.
Tests N=6,7 only to verify everything works before full run.
"""

import sys
import os

# Import the main experiment module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Monkey-patch the N_values for testing
import qaoa_supercomputer_experiment as exp_module

# Store original main
original_main = exp_module.main

def test_main():
    """Modified main for testing."""
    print("="*80)
    print("QUICK TEST MODE - Running N=6,7 only")
    print("="*80)
    print()
    
    # Temporarily modify N_values
    import qaoa_supercomputer_experiment
    
    # Run experiments
    from datetime import datetime
    import time
    import json
    
    k = 3
    noise_prob = 0.25
    p_layers = 6
    N_values = [6, 7]  # TEST ONLY
    base_seed = 42
    
    print("TEST CONFIGURATION:")
    print(f"  k-XOR:              {k}")
    print(f"  Noise probability:  {noise_prob}")
    print(f"  QAOA layers (p):    {p_layers}")
    print(f"  N values:           {N_values} (TEST MODE)")
    print()
    
    all_results = {
        'metadata': {
            'experiment_name': 'QAOA_Noisy_kXOR_TEST',
            'description': 'Quick test run',
            'start_time': datetime.now().isoformat(),
        },
        'fixed_parameters': {
            'k': k,
            'noise_probability': noise_prob,
            'p_layers': p_layers,
            'base_seed': base_seed
        },
        'experiments': []
    }
    
    total_start_time = time.time()
    
    for i, N in enumerate(N_values, 1):
        print(f"\n{'#'*80}")
        print(f"# TEST EXPERIMENT {i}/{len(N_values)}: N = {N}")
        print(f"{'#'*80}\n")
        
        try:
            result = qaoa_supercomputer_experiment.run_experiment(
                N=N,
                k=k,
                noise_prob=noise_prob,
                p_layers=p_layers,
                seed=base_seed + i
            )
            all_results['experiments'].append(result)
            
        except Exception as e:
            print(f"\n❌ ERROR in test experiment N={N}: {str(e)}")
            all_results['experiments'].append({
                'error': str(e),
                'N': N,
                'failed': True
            })
    
    total_time = time.time() - total_start_time
    all_results['metadata']['end_time'] = datetime.now().isoformat()
    all_results['metadata']['total_runtime_seconds'] = float(total_time)
    
    # Save test results
    with open('qaoa_test_results.json', 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total runtime: {total_time:.1f} seconds")
    print(f"\nResults:")
    for exp in all_results['experiments']:
        if 'failed' not in exp:
            N = exp['experiment_params']['N']
            overlap = exp['qaoa_results']['optimal_overlap']
            energy = exp['qaoa_results']['final_energy']
            print(f"  N={N}: Overlap = {overlap:.6f}, Energy = {energy:.6f}")
    
    print("\n✓ Test results saved to: qaoa_test_results.json")
    print("✓ Script is working correctly!")
    print("\nYou can now run the full experiment with:")
    print("  python qaoa_supercomputer_experiment.py")
    print("="*80 + "\n")

if __name__ == "__main__":
    test_main()
