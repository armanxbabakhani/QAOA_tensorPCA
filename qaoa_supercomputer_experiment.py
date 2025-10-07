"""
QAOA Supercomputer Experiment for Noisy k-XOR Problem
======================================================

Optimized script for running large-scale QAOA experiments on a supercomputer.
Tests N=6,7,8,9,10,11,12 with noise ratio 0.25 and saves all results to JSON.

Features:
- Efficient computation with progress tracking
- Saves results after each experiment (crash recovery)
- Exports all parameters and results to JSON
- Minimal memory footprint
- Command-line friendly for HPC scheduling
"""

import numpy as np
import random
import time
import json
import sys
from datetime import datetime
from typing import List, Tuple, Dict

# Qiskit imports
from qiskit import QuantumCircuit
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.quantum_info import Statevector, SparsePauliOp
from qiskit_algorithms.optimizers import COBYLA


class NoisyKXOR:
    """Generate noisy k-XOR instances."""
    
    def __init__(self, N: int, k: int, M: int, noise_prob: float = 0.0, seed: int = None):
        self.N = N
        self.k = k
        self.M = M
        self.noise_prob = noise_prob
        
        if seed is not None:
            np.random.seed(seed)
            random.seed(seed)
        
        self.planted_solution = None
        self.subsets = []
        self.b_coefficients = []
        self.true_xor_values = []
        self.noisy_xor_values = []
    
    def generate_planted_solution(self, solution: str = None) -> str:
        if solution is None:
            self.planted_solution = ''.join([str(np.random.randint(0, 2)) for _ in range(self.N)])
        else:
            if len(solution) != self.N or not all(c in '01' for c in solution):
                raise ValueError("Invalid solution")
            self.planted_solution = solution
        return self.planted_solution
    
    def compute_kxor(self, subset: List[int]) -> int:
        xor_value = 0
        for idx in subset:
            xor_value ^= int(self.planted_solution[idx])
        return xor_value
    
    def generate_instances(self):
        if self.planted_solution is None:
            raise ValueError("Must generate planted solution first")
        
        self.subsets = []
        self.true_xor_values = []
        self.noisy_xor_values = []
        self.b_coefficients = []
        
        for _ in range(self.M):
            subset = sorted(random.sample(range(self.N), self.k))
            self.subsets.append(subset)
            
            true_xor = self.compute_kxor(subset)
            self.true_xor_values.append(true_xor)
            
            if np.random.random() < self.noise_prob:
                noisy_xor = 1 - true_xor
            else:
                noisy_xor = true_xor
            
            self.noisy_xor_values.append(noisy_xor)
            b_i = -1 if noisy_xor == 0 else 1
            self.b_coefficients.append(b_i)


class QAOA_NoisyKXOR:
    """QAOA implementation for noisy k-XOR."""
    
    def __init__(self, kxor_instance: NoisyKXOR, p_layers: int = 1):
        self.kxor = kxor_instance
        self.p_layers = p_layers
        self.N = kxor_instance.N
        
        self.cost_hamiltonian = None
        self.mixer_hamiltonian = None
        self.optimal_params = None
        self.optimal_energy = None
        self.optimization_history = []
        self.iteration_count = 0
    
    def build_cost_hamiltonian(self) -> SparsePauliOp:
        pauli_list = []
        coefficients = []
        
        for b_i, subset in zip(self.kxor.b_coefficients, self.kxor.subsets):
            pauli_str = ['I'] * self.N
            for idx in subset:
                pauli_str[idx] = 'Z'
            pauli_str_reversed = ''.join(reversed(pauli_str))
            pauli_list.append(pauli_str_reversed)
            coefficients.append(b_i)
        
        self.cost_hamiltonian = SparsePauliOp(pauli_list, coefficients)
        return self.cost_hamiltonian
    
    def build_mixer_hamiltonian(self) -> SparsePauliOp:
        pauli_list = []
        coefficients = []
        
        for i in range(self.N):
            pauli_str = ['I'] * self.N
            pauli_str[i] = 'X'
            pauli_str_reversed = ''.join(reversed(pauli_str))
            pauli_list.append(pauli_str_reversed)
            coefficients.append(1.0)
        
        self.mixer_hamiltonian = SparsePauliOp(pauli_list, coefficients)
        return self.mixer_hamiltonian
    
    def create_qaoa_circuit(self, parameters: np.ndarray) -> QuantumCircuit:
        if len(parameters) != 2 * self.p_layers:
            raise ValueError(f"Expected {2*self.p_layers} parameters, got {len(parameters)}")
        
        qc = QuantumCircuit(self.N)
        qc.h(range(self.N))
        
        for layer in range(self.p_layers):
            gamma = parameters[2 * layer]
            beta = parameters[2 * layer + 1]
            
            cost_evo_gate = PauliEvolutionGate(self.cost_hamiltonian, time=gamma)
            qc.append(cost_evo_gate, range(self.N))
            
            mixer_evo_gate = PauliEvolutionGate(self.mixer_hamiltonian, time=beta)
            qc.append(mixer_evo_gate, range(self.N))
        
        return qc
    
    def compute_expectation(self, parameters: np.ndarray) -> float:
        qc = self.create_qaoa_circuit(parameters)
        statevector = Statevector(qc)
        expectation = statevector.expectation_value(self.cost_hamiltonian).real
        return expectation
    
    def compute_overlap_with_planted(self, parameters: np.ndarray) -> float:
        qc = self.create_qaoa_circuit(parameters)
        statevector = Statevector(qc)
        probabilities = statevector.probabilities_dict()
        planted_overlap = probabilities.get(self.kxor.planted_solution, 0.0)
        return planted_overlap
    
    def objective_function(self, parameters: np.ndarray) -> float:
        overlap = self.compute_overlap_with_planted(parameters)
        energy = self.compute_expectation(parameters)
        
        self.optimization_history.append({
            'parameters': parameters.copy().tolist(),
            'overlap': float(overlap),
            'energy': float(energy)
        })
        
        self.iteration_count += 1
        if self.iteration_count % 10 == 0:
            print(f"    Iter {self.iteration_count}: overlap={overlap:.6f}, energy={energy:.6f}", flush=True)
        
        return -overlap
    
    def optimize(self, initial_params: np.ndarray = None, maxiter: int = 200) -> Tuple[np.ndarray, float]:
        if self.cost_hamiltonian is None:
            self.build_cost_hamiltonian()
        if self.mixer_hamiltonian is None:
            self.build_mixer_hamiltonian()
        
        if initial_params is None:
            initial_params = np.random.uniform(0, 2*np.pi, 2*self.p_layers)
        
        self.optimization_history = []
        self.iteration_count = 0
        
        optimizer = COBYLA(maxiter=maxiter)
        
        result = optimizer.minimize(
            fun=self.objective_function,
            x0=initial_params
        )
        
        self.optimal_params = result.x
        self.optimal_energy = self.compute_expectation(self.optimal_params)
        optimal_overlap = self.compute_overlap_with_planted(self.optimal_params)
        
        return self.optimal_params, optimal_overlap


def run_experiment(N: int, k: int, noise_prob: float, p_layers: int, seed: int) -> Dict:
    """
    Run a single QAOA experiment and return all results.
    """
    M = int(0.5 * N**2)
    
    print(f"\n{'='*80}")
    print(f"EXPERIMENT: N={N}, k={k}, M={M}, noise={noise_prob}, p={p_layers}, seed={seed}")
    print(f"{'='*80}")
    print(f"Hilbert space dimension: 2^{N} = {2**N}", flush=True)
    
    exp_start_time = time.time()
    
    # Generate problem instance
    print(f"[1/3] Generating noisy k-XOR instance...", flush=True)
    kxor = NoisyKXOR(N=N, k=k, M=M, noise_prob=noise_prob, seed=seed)
    kxor.generate_planted_solution()
    kxor.generate_instances()
    print(f"      Planted solution: {kxor.planted_solution}", flush=True)
    
    # Build QAOA
    print(f"[2/3] Building QAOA circuit with {p_layers} layers...", flush=True)
    qaoa = QAOA_NoisyKXOR(kxor, p_layers=p_layers)
    qaoa.build_cost_hamiltonian()
    qaoa.build_mixer_hamiltonian()
    
    # Optimize (fewer iterations for larger N)
    maxiter = max(50, 200 - 15 * (N - 6))
    print(f"[3/3] Optimizing QAOA parameters (maxiter={maxiter})...", flush=True)
    opt_start_time = time.time()
    optimal_params, max_overlap = qaoa.optimize(maxiter=maxiter)
    opt_time = time.time() - opt_start_time
    
    final_energy = qaoa.compute_expectation(optimal_params)
    exp_total_time = time.time() - exp_start_time
    
    # Calculate noise statistics
    num_correct = sum(1 for t, n in zip(kxor.true_xor_values, kxor.noisy_xor_values) if t == n)
    actual_noise_rate = 1.0 - (num_correct / M)
    
    print(f"\n{'='*80}")
    print(f"RESULTS:")
    print(f"  Planted solution:      {kxor.planted_solution}")
    print(f"  Optimal overlap:       {max_overlap:.6f}")
    print(f"  Final energy:          {final_energy:.6f}")
    print(f"  Actual noise rate:     {actual_noise_rate:.4f} (target: {noise_prob})")
    print(f"  Optimization time:     {opt_time:.1f} seconds")
    print(f"  Total experiment time: {exp_total_time:.1f} seconds")
    print(f"  Optimization iters:    {len(qaoa.optimization_history)}")
    print(f"{'='*80}\n", flush=True)
    
    # Prepare results dictionary
    results = {
        'experiment_params': {
            'N': N,
            'k': k,
            'M': M,
            'noise_prob': noise_prob,
            'actual_noise_rate': float(actual_noise_rate),
            'p_layers': p_layers,
            'seed': seed,
            'maxiter': maxiter
        },
        'problem_instance': {
            'planted_solution': kxor.planted_solution,
            'subsets': kxor.subsets,
            'b_coefficients': kxor.b_coefficients,
            'true_xor_values': kxor.true_xor_values,
            'noisy_xor_values': kxor.noisy_xor_values
        },
        'qaoa_results': {
            'optimal_parameters': optimal_params.tolist(),
            'optimal_overlap': float(max_overlap),
            'final_energy': float(final_energy),
            'num_iterations': len(qaoa.optimization_history)
        },
        'optimization_history': qaoa.optimization_history,
        'timing': {
            'optimization_time_seconds': float(opt_time),
            'total_experiment_time_seconds': float(exp_total_time),
            'timestamp': datetime.now().isoformat()
        }
    }
    
    return results


def main():
    """
    Main experiment runner for supercomputer.
    """
    print("="*80)
    print("QAOA NOISY k-XOR SUPERCOMPUTER EXPERIMENT")
    print("="*80)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python version: {sys.version}")
    print("="*80 + "\n")
    
    # Experiment configuration
    k = 3                    # k-XOR (fixed)
    noise_prob = 0.25        # 25% noise
    p_layers = 6             # QAOA layers (fixed)
    N_values = [6, 7, 8, 9, 10, 11, 12]  # Problem sizes
    base_seed = 42           # Base random seed
    
    print("CONFIGURATION:")
    print(f"  k-XOR:              {k}")
    print(f"  Noise probability:  {noise_prob}")
    print(f"  QAOA layers (p):    {p_layers}")
    print(f"  N values:           {N_values}")
    print(f"  M formula:          0.5 × N²")
    print(f"  Base seed:          {base_seed}")
    print(f"  Total experiments:  {len(N_values)}")
    print("\nESTIMATED RUNTIMES:")
    print(f"  N=6:  ~30s-1min")
    print(f"  N=7:  ~1-2min")
    print(f"  N=8:  ~2-4min")
    print(f"  N=9:  ~5-10min")
    print(f"  N=10: ~10-20min")
    print(f"  N=11: ~20-40min")
    print(f"  N=12: ~40-80min")
    print(f"  Total: ~1.5-3 hours\n")
    
    # Run all experiments
    all_results = {
        'metadata': {
            'experiment_name': 'QAOA_Noisy_kXOR_Scaling_Study',
            'description': 'Scaling analysis of QAOA for noisy k-XOR with fixed p and noise',
            'start_time': datetime.now().isoformat(),
            'python_version': sys.version,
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
        print(f"# EXPERIMENT {i}/{len(N_values)}: N = {N}")
        print(f"{'#'*80}\n")
        
        try:
            result = run_experiment(
                N=N,
                k=k,
                noise_prob=noise_prob,
                p_layers=p_layers,
                seed=base_seed + i
            )
            all_results['experiments'].append(result)
            
            # Save intermediate results after each experiment
            intermediate_filename = f'qaoa_results_N{N}_noise{noise_prob}_p{p_layers}.json'
            with open(intermediate_filename, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"✓ Saved individual result to: {intermediate_filename}\n")
            
            # Save cumulative results
            with open('qaoa_all_results_intermediate.json', 'w') as f:
                json.dump(all_results, f, indent=2)
            print(f"✓ Updated cumulative results: qaoa_all_results_intermediate.json\n")
            
        except Exception as e:
            print(f"\n❌ ERROR in experiment N={N}: {str(e)}")
            print(f"   Continuing to next experiment...\n")
            all_results['experiments'].append({
                'error': str(e),
                'N': N,
                'failed': True
            })
    
    total_time = time.time() - total_start_time
    all_results['metadata']['end_time'] = datetime.now().isoformat()
    all_results['metadata']['total_runtime_seconds'] = float(total_time)
    all_results['metadata']['total_runtime_hours'] = float(total_time / 3600)
    
    # Save final results
    final_filename = f'qaoa_final_results_noise{noise_prob}_p{p_layers}.json'
    with open(final_filename, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    # Create summary report
    print("\n" + "="*80)
    print("FINAL SUMMARY")
    print("="*80)
    print(f"Total runtime: {total_time/3600:.2f} hours ({total_time/60:.1f} minutes)")
    print(f"\nResults by N:")
    print(f"{'N':>4} {'M':>5} {'Overlap':>10} {'Energy':>10} {'Time (s)':>10} {'Status':>10}")
    print("-"*60)
    
    for exp in all_results['experiments']:
        if 'failed' in exp and exp['failed']:
            print(f"{exp['N']:>4} {'---':>5} {'---':>10} {'---':>10} {'---':>10} {'FAILED':>10}")
        else:
            N = exp['experiment_params']['N']
            M = exp['experiment_params']['M']
            overlap = exp['qaoa_results']['optimal_overlap']
            energy = exp['qaoa_results']['final_energy']
            exp_time = exp['timing']['total_experiment_time_seconds']
            print(f"{N:>4} {M:>5} {overlap:>10.6f} {energy:>10.6f} {exp_time:>10.1f} {'SUCCESS':>10}")
    
    print("\n" + "="*80)
    print(f"✓ All results saved to: {final_filename}")
    print(f"✓ Individual results saved to: qaoa_results_N*_noise{noise_prob}_p{p_layers}.json")
    print("="*80)
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Experiment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
