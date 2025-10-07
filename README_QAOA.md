# QAOA for Noisy k-XOR Problem

This project implements QAOA (Quantum Approximate Optimization Algorithm) to solve the noisy k-XOR problem using Qiskit.

## Problem Description

The noisy k-XOR problem involves:
- **N** spins (qubits)
- **k**-XOR constraints on random subsets of size k
- **M** clauses (instances) with noise probability p
- A planted solution we aim to recover

### Hamiltonians

**Cost Hamiltonian:**
```
H_C = Σ(i=1 to M) b_i Z^{S_i}
```
where Z^{S_i} is a tensor product of Pauli-Z operators on subset S_i.

**Mixer Hamiltonian:**
```
H_M = Σ(i=1 to N) X_i
```

## Installation

### Option 1: Automated Setup (Recommended)

Use the provided setup script to create a virtual environment and install all dependencies:

```bash
# Make the setup script executable
chmod +x setup_venv.sh

# Run the setup script
./setup_venv.sh
```

This will:
1. Create a virtual environment named `venv`
2. Activate the virtual environment
3. Install all required packages from `requirements.txt`

### Option 2: Manual Setup

Create and activate a virtual environment manually:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install numpy matplotlib qiskit qiskit-algorithms
```

### Activating the Virtual Environment

After initial setup, activate the virtual environment before running the code:

```bash
source venv/bin/activate
```

To deactivate when done:

```bash
deactivate
```

## Usage

### Basic Usage

Make sure the virtual environment is activated first:

```bash
# Activate virtual environment
source venv/bin/activate

# Run the example simulation
python qaoa_noisy_kxor.py
```

### Custom Parameters

```python
from qaoa_noisy_kxor import NoisyKXOR, QAOA_NoisyKXOR

# Create a noisy k-XOR instance
kxor = NoisyKXOR(N=8, k=3, M=15, noise_prob=0.15, seed=42)
kxor.generate_planted_solution()  # Random planted solution
kxor.generate_instances()

# Initialize QAOA with 3 layers
qaoa = QAOA_NoisyKXOR(kxor, p_layers=3)
qaoa.build_cost_hamiltonian()
qaoa.build_mixer_hamiltonian()

# Optimize
optimal_params, max_overlap = qaoa.optimize(optimizer_name='COBYLA', maxiter=200)

# Get results
top_states = qaoa.get_final_state_probabilities(top_k=10)
print(f"Planted solution: {kxor.planted_solution}")
print(f"Top states: {top_states}")

# Visualize
qaoa.plot_optimization_history()
qaoa.plot_final_probabilities()
```

### Custom Planted Solution

```python
# Use a specific planted solution
kxor = NoisyKXOR(N=6, k=3, M=10, noise_prob=0.1)
kxor.generate_planted_solution(solution='011010')  # Custom solution
kxor.generate_instances()
```

## Parameters

### NoisyKXOR
- `N`: Number of spins/qubits
- `k`: Size of each subset (k-XOR)
- `M`: Number of clauses/instances
- `noise_prob`: Probability of flipping XOR values (0.0 = no noise, 0.5 = maximum noise)
- `seed`: Random seed for reproducibility

### QAOA_NoisyKXOR
- `p_layers`: Number of QAOA layers (higher = more expressive but slower)
- `optimizer_name`: 'COBYLA' (default) or 'SPSA'
- `maxiter`: Maximum optimization iterations

## Output

The script generates:
1. **Console output**: Problem summary and optimization results
2. **qaoa_optimization_history.png**: Convergence plot showing overlap and energy vs iteration
3. **qaoa_final_probabilities.png**: Bar chart of most probable states (planted solution highlighted in red)

## Example Output

```
Noisy k-XOR Problem Summary
==================================================
N (number of spins): 6
k (subset size): 3
M (number of clauses): 10
Noise probability: 0.1
Planted solution: 101011

Optimization complete!
Optimal overlap: 0.856234
Optimal energy: -8.234567

Top 5 most probable states:
  |101011> : 0.856234 <- PLANTED!
  |101010> : 0.034521
  |101001> : 0.023456
  |001011> : 0.018234
  |111011> : 0.015678
```

## Theory

QAOA works by:
1. Initializing qubits in uniform superposition
2. Alternating between:
   - Cost Hamiltonian evolution: exp(-iγH_C)
   - Mixer Hamiltonian evolution: exp(-iβH_M)
3. Optimizing angles (γ, β) to maximize overlap with the planted solution

The noisy k-XOR problem tests QAOA's ability to recover a planted solution despite noise in the problem constraints.

## Notes

- Uses exact statevector simulation (limited to ~20 qubits)
- For larger problems, consider using sampler-based methods
- Optimization quality depends on number of layers and optimizer settings
- Higher noise reduces recoverability of planted solution

## References

- Farhi, E., & Goldstone, J. (2014). A Quantum Approximate Optimization Algorithm. arXiv:1411.4028
- Qiskit Documentation: https://qiskit.org/
