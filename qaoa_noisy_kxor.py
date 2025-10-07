"""
QAOA Simulation for Noisy k-XOR Problem
========================================

This script implements QAOA to solve the noisy k-XOR problem with:
- Cost Hamiltonian: H_C = sum_{i=1}^M b_i Z^{S_i}
- Mixer Hamiltonian: H_M = sum_{i=1}^N X_i

The problem is constructed by:
1. Planting a solution (message)
2. Generating M random subsets S_i of length k from N spins
3. Computing noisy k-XOR values with error probability p
4. Building the cost Hamiltonian based on these values
"""

import numpy as np
import random
import time
import json
from typing import List, Tuple, Dict
from itertools import combinations
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.quantum_info import Statevector, SparsePauliOp, Pauli
from qiskit.synthesis import LieTrotter
from qiskit_algorithms.optimizers import COBYLA, SPSA


class NoisyKXOR:
    """
    Class to generate noisy k-XOR instances for QAOA simulation.
    """
    
    def __init__(self, N: int, k: int, M: int, noise_prob: float = 0.0, seed: int = None):
        """
        Initialize the noisy k-XOR problem.
        
        Parameters:
        -----------
        N : int
            Number of spins (variables)
        k : int
            Size of each subset (k-XOR)
        M : int
            Number of clauses (instances)
        noise_prob : float
            Probability of noise (flipping the XOR value)
        seed : int
            Random seed for reproducibility
        """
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
        """
        Generate or set the planted solution.
        
        Parameters:
        -----------
        solution : str, optional
            Binary string of length N. If None, generates random solution.
        
        Returns:
        --------
        str : The planted solution
        """
        if solution is None:
            self.planted_solution = ''.join([str(np.random.randint(0, 2)) for _ in range(self.N)])
        else:
            if len(solution) != self.N:
                raise ValueError(f"Solution length {len(solution)} must match N={self.N}")
            if not all(c in '01' for c in solution):
                raise ValueError("Solution must be a binary string")
            self.planted_solution = solution
        
        return self.planted_solution
    
    def compute_kxor(self, subset: List[int]) -> int:
        """
        Compute the k-XOR value for a given subset using the planted solution.
        
        Parameters:
        -----------
        subset : List[int]
            Indices of spins to XOR
        
        Returns:
        --------
        int : XOR value (0 or 1)
        """
        xor_value = 0
        for idx in subset:
            xor_value ^= int(self.planted_solution[idx])
        return xor_value
    
    def generate_instances(self):
        """
        Generate M noisy k-XOR instances.
        
        Creates random subsets S_i of length k, computes their k-XOR values,
        applies noise with probability p, and computes b_i coefficients.
        """
        if self.planted_solution is None:
            raise ValueError("Must generate planted solution first")
        
        self.subsets = []
        self.true_xor_values = []
        self.noisy_xor_values = []
        self.b_coefficients = []
        
        # Generate M random subsets of size k
        for _ in range(self.M):
            # Sample k distinct indices from [0, N-1]
            subset = sorted(random.sample(range(self.N), self.k))
            self.subsets.append(subset)
            
            # Compute true k-XOR value
            true_xor = self.compute_kxor(subset)
            self.true_xor_values.append(true_xor)
            
            # Apply noise with probability p
            if np.random.random() < self.noise_prob:
                noisy_xor = 1 - true_xor  # Flip the bit
            else:
                noisy_xor = true_xor
            
            self.noisy_xor_values.append(noisy_xor)
            
            # Compute b_i: -1 if noisy_xor = 0, +1 if noisy_xor = 1
            b_i = -1 if noisy_xor == 0 else 1
            self.b_coefficients.append(b_i)
    
    def get_instance_data(self) -> Dict:
        """
        Return all instance data.
        
        Returns:
        --------
        dict : Dictionary containing all problem data
        """
        return {
            'N': self.N,
            'k': self.k,
            'M': self.M,
            'noise_prob': self.noise_prob,
            'planted_solution': self.planted_solution,
            'subsets': self.subsets,
            'b_coefficients': self.b_coefficients,
            'true_xor_values': self.true_xor_values,
            'noisy_xor_values': self.noisy_xor_values
        }
    
    def print_summary(self):
        """Print a summary of the generated instances."""
        print(f"Noisy k-XOR Problem Summary")
        print(f"=" * 50)
        print(f"N (number of spins): {self.N}")
        print(f"k (subset size): {self.k}")
        print(f"M (number of clauses): {self.M}")
        print(f"Noise probability: {self.noise_prob}")
        print(f"Planted solution: {self.planted_solution}")
        print(f"\nFirst 5 instances:")
        for i in range(min(5, self.M)):
            print(f"  S_{i} = {self.subsets[i]}, "
                  f"True XOR = {self.true_xor_values[i]}, "
                  f"Noisy XOR = {self.noisy_xor_values[i]}, "
                  f"b_{i} = {self.b_coefficients[i]:+d}")


class QAOA_NoisyKXOR:
    """
    QAOA implementation for the noisy k-XOR problem.
    """
    
    def __init__(self, kxor_instance: NoisyKXOR, p_layers: int = 1):
        """
        Initialize QAOA for noisy k-XOR.
        
        Parameters:
        -----------
        kxor_instance : NoisyKXOR
            The noisy k-XOR problem instance
        p_layers : int
            Number of QAOA layers
        """
        self.kxor = kxor_instance
        self.p_layers = p_layers
        self.N = kxor_instance.N
        
        self.cost_hamiltonian = None
        self.mixer_hamiltonian = None
        self.optimal_params = None
        self.optimal_energy = None
        self.optimization_history = []
    
    def build_cost_hamiltonian(self) -> SparsePauliOp:
        """
        Build the cost Hamiltonian H_C = sum_{i=1}^M b_i Z^{S_i}.
        
        Returns:
        --------
        SparsePauliOp : The cost Hamiltonian
        """
        pauli_list = []
        coefficients = []
        
        for b_i, subset in zip(self.kxor.b_coefficients, self.kxor.subsets):
            # Create Pauli string: I for qubits not in subset, Z for qubits in subset
            pauli_str = ['I'] * self.N
            for idx in subset:
                pauli_str[idx] = 'Z'
            
            # Qiskit uses reversed qubit ordering
            pauli_str_reversed = ''.join(reversed(pauli_str))
            
            pauli_list.append(pauli_str_reversed)
            coefficients.append(b_i)
        
        self.cost_hamiltonian = SparsePauliOp(pauli_list, coefficients)
        return self.cost_hamiltonian
    
    def build_mixer_hamiltonian(self) -> SparsePauliOp:
        """
        Build the mixer Hamiltonian H_M = sum_{i=1}^N X_i.
        
        Returns:
        --------
        SparsePauliOp : The mixer Hamiltonian
        """
        pauli_list = []
        coefficients = []
        
        for i in range(self.N):
            # Create Pauli string with X at position i
            pauli_str = ['I'] * self.N
            pauli_str[i] = 'X'
            
            # Qiskit uses reversed qubit ordering
            pauli_str_reversed = ''.join(reversed(pauli_str))
            
            pauli_list.append(pauli_str_reversed)
            coefficients.append(1.0)
        
        self.mixer_hamiltonian = SparsePauliOp(pauli_list, coefficients)
        return self.mixer_hamiltonian
    
    def create_qaoa_circuit(self, parameters: np.ndarray) -> QuantumCircuit:
        """
        Create the QAOA circuit with given parameters.
        
        Parameters:
        -----------
        parameters : np.ndarray
            Array of 2*p_layers parameters [gamma_1, beta_1, gamma_2, beta_2, ...]
        
        Returns:
        --------
        QuantumCircuit : The QAOA circuit
        """
        if len(parameters) != 2 * self.p_layers:
            raise ValueError(f"Expected {2*self.p_layers} parameters, got {len(parameters)}")
        
        # Initialize circuit with uniform superposition
        qc = QuantumCircuit(self.N)
        qc.h(range(self.N))
        
        # Apply p layers of QAOA
        for layer in range(self.p_layers):
            gamma = parameters[2 * layer]
            beta = parameters[2 * layer + 1]
            
            # Apply cost Hamiltonian evolution: exp(-i * gamma * H_C)
            cost_evo_gate = PauliEvolutionGate(self.cost_hamiltonian, time=gamma)
            qc.append(cost_evo_gate, range(self.N))
            
            # Apply mixer Hamiltonian evolution: exp(-i * beta * H_M)
            mixer_evo_gate = PauliEvolutionGate(self.mixer_hamiltonian, time=beta)
            qc.append(mixer_evo_gate, range(self.N))
        
        return qc
    
    def compute_expectation(self, parameters: np.ndarray) -> float:
        """
        Compute the expectation value of the cost Hamiltonian.
        
        Parameters:
        -----------
        parameters : np.ndarray
            QAOA parameters
        
        Returns:
        --------
        float : Expectation value
        """
        qc = self.create_qaoa_circuit(parameters)
        
        # Use Statevector simulator for exact simulation
        statevector = Statevector(qc)
        expectation = statevector.expectation_value(self.cost_hamiltonian).real
        
        return expectation
    
    def compute_overlap_with_planted(self, parameters: np.ndarray) -> float:
        """
        Compute the overlap with the planted solution.
        
        Parameters:
        -----------
        parameters : np.ndarray
            QAOA parameters
        
        Returns:
        --------
        float : Overlap (probability) with planted solution
        """
        qc = self.create_qaoa_circuit(parameters)
        statevector = Statevector(qc)
        
        # Get probabilities for all basis states
        probabilities = statevector.probabilities_dict()
        
        # Planted solution overlap
        planted_overlap = probabilities.get(self.kxor.planted_solution, 0.0)
        
        return planted_overlap
    
    def objective_function(self, parameters: np.ndarray) -> float:
        """
        Objective function to minimize (negative overlap for maximization).
        
        Parameters:
        -----------
        parameters : np.ndarray
            QAOA parameters
        
        Returns:
        --------
        float : Negative overlap (to minimize)
        """
        overlap = self.compute_overlap_with_planted(parameters)
        energy = self.compute_expectation(parameters)
        self.optimization_history.append({
            'parameters': parameters.copy(),
            'overlap': overlap,
            'energy': energy
        })
        
        # Print progress every 10 iterations
        iteration = len(self.optimization_history)
        if iteration % 10 == 0:
            print(f"  Iter {iteration}: overlap = {overlap:.6f}, energy = {energy:.6f}")
        
        return -overlap  # Negative for minimization
    
    def optimize(self, initial_params: np.ndarray = None, 
                 optimizer_name: str = 'COBYLA', 
                 maxiter: int = 200) -> Tuple[np.ndarray, float]:
        """
        Optimize QAOA parameters to maximize overlap with planted solution.
        
        Parameters:
        -----------
        initial_params : np.ndarray, optional
            Initial parameters. If None, random initialization.
        optimizer_name : str
            Name of optimizer ('COBYLA' or 'SPSA')
        maxiter : int
            Maximum number of iterations
        
        Returns:
        --------
        Tuple[np.ndarray, float] : Optimal parameters and maximum overlap
        """
        # Build Hamiltonians if not already built
        if self.cost_hamiltonian is None:
            self.build_cost_hamiltonian()
        if self.mixer_hamiltonian is None:
            self.build_mixer_hamiltonian()
        
        # Initialize parameters
        if initial_params is None:
            initial_params = np.random.uniform(0, 2*np.pi, 2*self.p_layers)
        
        # Reset optimization history
        self.optimization_history = []
        
        # Choose optimizer
        if optimizer_name == 'COBYLA':
            optimizer = COBYLA(maxiter=maxiter)
        elif optimizer_name == 'SPSA':
            optimizer = SPSA(maxiter=maxiter)
        else:
            raise ValueError(f"Unknown optimizer: {optimizer_name}")
        
        # Optimize
        print(f"Starting optimization with {optimizer_name}...")
        result = optimizer.minimize(
            fun=self.objective_function,
            x0=initial_params
        )
        
        self.optimal_params = result.x
        self.optimal_energy = self.compute_expectation(self.optimal_params)
        optimal_overlap = self.compute_overlap_with_planted(self.optimal_params)
        
        print(f"Optimization complete!")
        print(f"Optimal overlap: {optimal_overlap:.6f}")
        print(f"Optimal energy: {self.optimal_energy:.6f}")
        
        return self.optimal_params, optimal_overlap
    
    def get_final_state_probabilities(self, parameters: np.ndarray = None, 
                                     top_k: int = 10) -> Dict[str, float]:
        """
        Get the top-k most probable states from the final QAOA state.
        
        Parameters:
        -----------
        parameters : np.ndarray, optional
            QAOA parameters. If None, uses optimal parameters.
        top_k : int
            Number of top states to return
        
        Returns:
        --------
        dict : Dictionary of {state: probability}
        """
        if parameters is None:
            if self.optimal_params is None:
                raise ValueError("No parameters provided and no optimization run yet")
            parameters = self.optimal_params
        
        qc = self.create_qaoa_circuit(parameters)
        statevector = Statevector(qc)
        probs = statevector.probabilities_dict()
        
        # Sort by probability
        sorted_probs = sorted(probs.items(), key=lambda x: x[1], reverse=True)
        
        return dict(sorted_probs[:top_k])
    
    def plot_optimization_history(self):
        """Plot the optimization history."""
        if not self.optimization_history:
            print("No optimization history available")
            return
        
        iterations = range(len(self.optimization_history))
        overlaps = [entry['overlap'] for entry in self.optimization_history]
        energies = [entry['energy'] for entry in self.optimization_history]
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        # Plot overlap
        ax1.plot(iterations, overlaps, 'b-', linewidth=2)
        ax1.axhline(y=overlaps[-1], color='r', linestyle='--', 
                   label=f'Final: {overlaps[-1]:.4f}')
        ax1.set_xlabel('Iteration')
        ax1.set_ylabel('Overlap with Planted Solution')
        ax1.set_title('QAOA Optimization: Overlap')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Plot energy
        ax2.plot(iterations, energies, 'g-', linewidth=2)
        ax2.axhline(y=energies[-1], color='r', linestyle='--', 
                   label=f'Final: {energies[-1]:.4f}')
        ax2.set_xlabel('Iteration')
        ax2.set_ylabel('Energy (Cost Hamiltonian)')
        ax2.set_title('QAOA Optimization: Energy')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        
        plt.tight_layout()
        plt.savefig('qaoa_optimization_history.png', dpi=150, bbox_inches='tight')
        print("Saved optimization history plot to 'qaoa_optimization_history.png'")
        plt.show()
    
    def plot_final_probabilities(self, top_k: int = 10):
        """Plot the top-k most probable final states."""
        probs = self.get_final_state_probabilities(top_k=top_k)
        
        states = list(probs.keys())
        probabilities = list(probs.values())
        
        # Highlight planted solution
        colors = ['red' if state == self.kxor.planted_solution else 'blue' 
                 for state in states]
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(range(len(states)), probabilities, color=colors, alpha=0.7)
        plt.xlabel('Basis State')
        plt.ylabel('Probability')
        plt.title(f'Top {top_k} Most Probable States (Red = Planted Solution)')
        plt.xticks(range(len(states)), states, rotation=45, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='red', alpha=0.7, label='Planted Solution'),
            Patch(facecolor='blue', alpha=0.7, label='Other States')
        ]
        plt.legend(handles=legend_elements)
        
        plt.tight_layout()
        plt.savefig('qaoa_final_probabilities.png', dpi=150, bbox_inches='tight')
        print("Saved final probabilities plot to 'qaoa_final_probabilities.png'")
        plt.show()


def run_single_experiment(N, k, noise_prob, p_layers, seed=None):
    """
    Run a single QAOA experiment for given parameters.
    
    Parameters:
    -----------
    N : int
        Number of spins
    k : int
        Subset size
    noise_prob : float
        Noise probability
    p_layers : int
        Number of QAOA layers
    seed : int, optional
        Random seed
    
    Returns:
    --------
    dict : Results containing overlap, energy, and other metrics
    """
    M = int(0.5 * N**2)  # Number of clauses as function of N
    
    print(f"\n{'='*70}")
    print(f"Running experiment: N={N}, k={k}, M={M}, noise={noise_prob}, p={p_layers}")
    print(f"{'='*70}")
    
    start_time = time.time()
    
    # Generate noisy k-XOR instance
    kxor = NoisyKXOR(N=N, k=k, M=M, noise_prob=noise_prob, seed=seed)
    kxor.generate_planted_solution()
    kxor.generate_instances()
    
    print(f"Planted solution: {kxor.planted_solution}")
    print(f"Number of clauses: {M}")
    
    # Initialize QAOA
    qaoa = QAOA_NoisyKXOR(kxor, p_layers=p_layers)
    qaoa.build_cost_hamiltonian()
    qaoa.build_mixer_hamiltonian()
    
    # Optimize (reduce iterations for larger problems)
    maxiter = max(50, 200 - 20 * (N - 8))  # Fewer iterations for larger N
    print(f"Optimizing with {p_layers} layers (maxiter={maxiter})...")
    optimal_params, max_overlap = qaoa.optimize(optimizer_name='COBYLA', maxiter=maxiter)
    
    # Get final energy
    final_energy = qaoa.compute_expectation(optimal_params)
    
    # Get top states
    top_states = qaoa.get_final_state_probabilities(top_k=3)
    
    elapsed_time = time.time() - start_time
    
    print(f"✓ Optimal overlap with planted solution: {max_overlap:.6f}")
    print(f"✓ Final energy: {final_energy:.6f}")
    print(f"✓ Elapsed time: {elapsed_time:.1f} seconds")
    print(f"✓ Top 3 states:")
    for i, (state, prob) in enumerate(top_states.items(), 1):
        marker = " <- PLANTED!" if state == kxor.planted_solution else ""
        print(f"   {i}. |{state}> : {prob:.6f}{marker}")
    
    return {
        'N': N,
        'k': k,
        'M': M,
        'noise_prob': noise_prob,
        'p_layers': p_layers,
        'planted_solution': kxor.planted_solution,
        'optimal_overlap': max_overlap,
        'final_energy': final_energy,
        'optimal_params': optimal_params,
        'top_states': top_states,
        'optimization_history': qaoa.optimization_history,
        'elapsed_time': elapsed_time
    }


def plot_scaling_results(results, fixed_params):
    """
    Plot solution quality vs N for fixed parameters.
    
    Parameters:
    -----------
    results : list
        List of result dictionaries from experiments
    fixed_params : dict
        Dictionary of fixed parameters (k, noise_prob, p_layers)
    """
    # Extract data
    N_values = [r['N'] for r in results]
    overlaps = [r['optimal_overlap'] for r in results]
    energies = [r['final_energy'] for r in results]
    M_values = [r['M'] for r in results]
    
    # Create figure with multiple subplots
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Plot 1: Overlap vs N
    ax1 = axes[0, 0]
    ax1.plot(N_values, overlaps, 'bo-', linewidth=2, markersize=10, label='Overlap')
    ax1.axhline(y=1.0, color='r', linestyle='--', alpha=0.5, label='Perfect overlap')
    ax1.set_xlabel('N (Number of Spins)', fontsize=12)
    ax1.set_ylabel('Overlap with Planted Solution', fontsize=12)
    ax1.set_title(f'Solution Quality vs Problem Size\n(p={fixed_params["p_layers"]} layers, k={fixed_params["k"]}, noise={fixed_params["noise_prob"]})', 
                  fontsize=13, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=10)
    ax1.set_xticks(N_values)
    
    # Plot 2: Energy vs N
    ax2 = axes[0, 1]
    ax2.plot(N_values, energies, 'go-', linewidth=2, markersize=10, label='Energy')
    ax2.set_xlabel('N (Number of Spins)', fontsize=12)
    ax2.set_ylabel('Final Energy (Cost Hamiltonian)', fontsize=12)
    ax2.set_title('Energy vs Problem Size', fontsize=13, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=10)
    ax2.set_xticks(N_values)
    
    # Plot 3: Overlap vs M (number of clauses)
    ax3 = axes[1, 0]
    ax3.plot(M_values, overlaps, 'mo-', linewidth=2, markersize=10, label='Overlap')
    ax3.axhline(y=1.0, color='r', linestyle='--', alpha=0.5, label='Perfect overlap')
    ax3.set_xlabel('M (Number of Clauses)', fontsize=12)
    ax3.set_ylabel('Overlap with Planted Solution', fontsize=12)
    ax3.set_title(f'Solution Quality vs Number of Clauses\n(M = 0.5 × N²)', 
                  fontsize=13, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend(fontsize=10)
    
    # Plot 4: Summary table
    ax4 = axes[1, 1]
    ax4.axis('off')
    
    # Create summary table
    table_data = [['N', 'M', 'Overlap', 'Energy']]
    for r in results:
        table_data.append([
            str(r['N']),
            str(r['M']),
            f"{r['optimal_overlap']:.4f}",
            f"{r['final_energy']:.4f}"
        ])
    
    table = ax4.table(cellText=table_data, cellLoc='center', loc='center',
                      colWidths=[0.15, 0.15, 0.25, 0.25])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    
    # Style header row
    for i in range(4):
        cell = table[(0, i)]
        cell.set_facecolor('#4CAF50')
        cell.set_text_props(weight='bold', color='white')
    
    # Alternate row colors
    for i in range(1, len(table_data)):
        color = '#f0f0f0' if i % 2 == 0 else 'white'
        for j in range(4):
            table[(i, j)].set_facecolor(color)
    
    ax4.set_title('Summary Table', fontsize=13, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig('qaoa_scaling_analysis.png', dpi=150, bbox_inches='tight')
    print(f"\n{'='*70}")
    print("Saved scaling analysis plot to 'qaoa_scaling_analysis.png'")
    print(f"{'='*70}\n")
    plt.show()


def main():
    """
    Main function: Run QAOA experiments for different N values.
    """
    print("=" * 70)
    print("QAOA Scaling Analysis for Noisy k-XOR Problem")
    print("=" * 70)
    print()
    
    # Fixed parameters
    k = 3              # Subset size (3-XOR)
    noise_prob = 0.0   # No noise
    p_layers = 6       # QAOA layers (fixed)
    N_values = [8, 9, 10, 11]  # Problem sizes to test
    
    print("⚠️  Note: Computational complexity scales as O(2^N)")
    print("    Expected times: N=8 (~1min), N=9 (~3min), N=10 (~8min), N=11 (~20min)")
    print("    Total runtime: approximately 30-35 minutes")
    print()
    
    print("Experiment Configuration:")
    print(f"  k = {k}-XOR (fixed)")
    print(f"  p = {p_layers} QAOA layers (fixed)")
    print(f"  Noise probability = {noise_prob} (fixed)")
    print(f"  N values = {N_values}")
    print(f"  M = 0.5 × N² for each N")
    print()
    
    # Run experiments
    results = []
    total_start_time = time.time()
    
    for i, N in enumerate(N_values, 1):
        print(f"\n{'#'*70}")
        print(f"# Experiment {i}/{len(N_values)}: N = {N}")
        print(f"{'#'*70}")
        
        result = run_single_experiment(
            N=N,
            k=k,
            noise_prob=noise_prob,
            p_layers=p_layers,
            seed=42 + i  # Different seed for each experiment
        )
        results.append(result)
        
        # Save intermediate results
        save_data = {
            'fixed_params': fixed_params,
            'results': [{k: v for k, v in r.items() if k not in ['optimal_params', 'top_states', 'optimization_history']} 
                       for r in results]
        }
        with open('qaoa_scaling_results_intermediate.json', 'w') as f:
            json.dump(save_data, f, indent=2)
        print(f"\n✓ Intermediate results saved to 'qaoa_scaling_results_intermediate.json'")
    
    total_elapsed_time = time.time() - total_start_time
    
    # Plot scaling results
    print(f"\n{'='*70}")
    print("All experiments complete! Generating scaling analysis plots...")
    print(f"{'='*70}")
    
    fixed_params = {
        'k': k,
        'noise_prob': noise_prob,
        'p_layers': p_layers
    }
    
    plot_scaling_results(results, fixed_params)
    
    # Print final summary
    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    print(f"\nFixed parameters: k={k}, p={p_layers} layers, noise={noise_prob}")
    print(f"\nTotal elapsed time: {total_elapsed_time/60:.1f} minutes")
    print(f"\nResults:")
    for r in results:
        print(f"  N={r['N']:2d}, M={r['M']:3d}: Overlap = {r['optimal_overlap']:.6f}, "
              f"Energy = {r['final_energy']:.6f}, Time = {r['elapsed_time']:.1f}s")
    
    # Save final results
    save_data = {
        'fixed_params': fixed_params,
        'total_time_minutes': total_elapsed_time / 60,
        'results': [{k: v for k, v in r.items() if k not in ['optimal_params', 'top_states', 'optimization_history']} 
                   for r in results]
    }
    with open('qaoa_scaling_results_final.json', 'w') as f:
        json.dump(save_data, f, indent=2)
    print(f"\n✓ Final results saved to 'qaoa_scaling_results_final.json'")
    
    print("\n" + "=" * 70)
    print("Analysis Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
