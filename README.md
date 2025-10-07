# QAOA for Noisy k-XOR Problem

A complete implementation of the Quantum Approximate Optimization Algorithm (QAOA) for solving noisy k-XOR satisfiability problems, with tools optimized for high-performance computing clusters.

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Qiskit](https://img.shields.io/badge/qiskit-2.0%2B-purple.svg)](https://qiskit.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

This project implements QAOA to recover planted solutions in noisy k-XOR problems. It includes:

- **Complete QAOA implementation** using Qiskit 2.x
- **Noisy k-XOR problem generator** with configurable noise
- **Supercomputer-optimized scripts** for large-scale experiments
- **Analysis and visualization tools** for results
- **HPC job submission scripts** (SLURM and PBS)

### The Problem

- **k-XOR**: Satisfiability problem with XOR constraints on k-sized subsets
- **Planted solution**: A hidden binary string we try to recover
- **Noise**: Each constraint has probability `p` of being flipped
- **Goal**: Use QAOA to find the planted solution despite noise

### QAOA Formulation

**Cost Hamiltonian:**
```
H_C = Σ(i=1 to M) b_i Z^{S_i}
```
where `Z^{S_i}` is a tensor product of Pauli-Z on subset `S_i`

**Mixer Hamiltonian:**
```
H_M = Σ(i=1 to N) X_i
```

## Quick Start

### Local Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/qaoa-noisy-kxor.git
cd qaoa-noisy-kxor

# Set up environment
./run.sh setup

# Run quick test (N=6,7, ~3 minutes)
./run.sh test

# Analyze results
./run.sh analyze
```

### Example Usage

```python
from qaoa_noisy_kxor import NoisyKXOR, QAOA_NoisyKXOR

# Create a noisy k-XOR instance
kxor = NoisyKXOR(N=8, k=3, M=32, noise_prob=0.25, seed=42)
kxor.generate_planted_solution()
kxor.generate_instances()

# Initialize and run QAOA
qaoa = QAOA_NoisyKXOR(kxor, p_layers=6)
qaoa.build_cost_hamiltonian()
qaoa.build_mixer_hamiltonian()

optimal_params, max_overlap = qaoa.optimize(maxiter=200)
print(f"Overlap with planted solution: {max_overlap:.4f}")
```

## Features

### Core Implementation
- ✅ Noisy k-XOR problem generator with planted solutions
- ✅ QAOA circuit construction with parameterized evolution
- ✅ Multiple optimization algorithms (COBYLA, SPSA)
- ✅ Overlap and energy computation
- ✅ Optimization history tracking

### Supercomputer Support
- ✅ Batch experiment runner for scaling studies
- ✅ SLURM and PBS job submission scripts
- ✅ Intermediate result saving (crash recovery)
- ✅ Progress monitoring and time estimation
- ✅ JSON export of all parameters and results

### Analysis Tools
- ✅ Automated result analysis and visualization
- ✅ Scaling plots (overlap vs problem size)
- ✅ CSV export for external analysis
- ✅ Convergence analysis

## Project Structure

```
qaoa-noisy-kxor/
├── qaoa_noisy_kxor.py              # Original interactive QAOA implementation
├── qaoa_supercomputer_experiment.py # HPC-optimized batch runner
├── test_supercomputer_script.py    # Quick test script
├── analyze_results.py              # Results analysis and plotting
├── run.sh                          # Convenience wrapper script
├── setup_venv.sh                   # Environment setup script
├── submit_hpc.sh                   # SLURM submission script
├── submit_hpc_pbs.sh              # PBS submission script
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── README_HPC.md                   # Detailed HPC instructions
├── README_SUPERCOMPUTER.md        # Quick HPC reference
├── PACKAGE_SUMMARY.md             # Complete feature summary
└── LICENSE                         # MIT License
```

## Requirements

- Python ≥ 3.9 (3.10 or 3.11 recommended)
- Qiskit ≥ 2.0
- NumPy ≥ 1.21
- SciPy ≥ 1.7
- Matplotlib ≥ 3.5

Install all dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Interactive Mode (Local)

Run QAOA on a single problem instance:

```bash
python qaoa_noisy_kxor.py
```

This runs a demo with default parameters and creates visualizations.

### Batch Mode (Supercomputer)

Run experiments across multiple problem sizes:

```bash
# Test first
python test_supercomputer_script.py

# Full experiment (N=6-12, ~2 hours)
python qaoa_supercomputer_experiment.py
```

### HPC Cluster

```bash
# Transfer files
scp -r qaoa-noisy-kxor/ username@hpc.edu:~/

# On HPC
cd qaoa-noisy-kxor
./run.sh setup
sbatch submit_hpc.sh
```

See [README_HPC.md](README_HPC.md) for detailed instructions.

## Configuration

Edit parameters in the main experiment script:

```python
# Problem parameters
N = 8              # Number of spins/qubits
k = 3              # k-XOR size
M = 32             # Number of clauses (or use M = int(0.5 * N**2))
noise_prob = 0.25  # Noise probability (0.0 to 0.5)
p_layers = 6       # QAOA layers
```

## Results Format

Results are saved as JSON files containing:

```json
{
  "experiment_params": {
    "N": 8,
    "M": 32,
    "noise_prob": 0.25,
    "p_layers": 6
  },
  "problem_instance": {
    "planted_solution": "01101100",
    "subsets": [[0,1,2], [1,3,5], ...],
    "b_coefficients": [1, -1, 1, ...]
  },
  "qaoa_results": {
    "optimal_parameters": [0.785, 1.234, ...],
    "optimal_overlap": 0.1234,
    "final_energy": -5.678
  },
  "optimization_history": [...]
}
```

## Analysis

Analyze results and create plots:

```bash
python analyze_results.py qaoa_final_results_noise0.25_p6.json
```

This generates:
- Summary table printed to console
- CSV file with tabular data
- Comprehensive 6-panel plot
- Detailed overlap vs problem size plot

## Performance

### Computational Complexity

- **Memory**: O(2^N) for statevector simulation
- **Time per iteration**: O(2^N × M × p)

### Scaling Guidelines

| N | Hilbert Dim | Memory | Est. Time |
|---|-------------|--------|-----------|
| 6 | 64 | <1 GB | ~1 min |
| 8 | 256 | ~1 GB | ~5 min |
| 10 | 1024 | ~4 GB | ~20 min |
| 12 | 4096 | ~16 GB | ~70 min |
| 14 | 16384 | ~64 GB | ~5 hours |

**Recommendation**: N ≤ 12 for standard compute nodes

## Example Results

With parameters: k=3, p=6 layers, noise=0.25

| N | M | Overlap | Energy | Time |
|---|---|---------|--------|------|
| 6 | 18 | 0.2400 | -0.109 | 62s |
| 7 | 24 | 0.1214 | -0.851 | 112s |
| 8 | 32 | 0.0658 | -0.540 | 240s |
| ... | ... | ... | ... | ... |

*Overlap* is the probability of measuring the planted solution (higher is better).

## Convenience Commands

The `run.sh` script provides shortcuts:

```bash
./run.sh setup      # Set up virtual environment
./run.sh test       # Run quick test (N=6,7)
./run.sh run        # Run full experiment (N=6-12)
./run.sh analyze    # Analyze most recent results
./run.sh status     # Show current status
./run.sh package    # Create HPC package
./run.sh clean      # Remove result files
./run.sh help       # Show all commands
```

## Documentation

- **[README_HPC.md](README_HPC.md)** - Comprehensive HPC deployment guide
- **[README_SUPERCOMPUTER.md](README_SUPERCOMPUTER.md)** - Quick HPC reference
- **[PACKAGE_SUMMARY.md](PACKAGE_SUMMARY.md)** - Complete feature list
- **[QUICKSTART.md](QUICKSTART.md)** - Daily usage guide

## Citation

If you use this code in your research, please cite:

```bibtex
@software{qaoa_noisy_kxor,
  title = {QAOA for Noisy k-XOR Problem},
  author = {Your Name},
  year = {2025},
  url = {https://github.com/yourusername/qaoa-noisy-kxor}
}
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [Qiskit](https://qiskit.org/) - Open-source quantum computing framework
- QAOA algorithm from Farhi & Goldstone (2014)
- Optimization algorithms from SciPy

## References

1. Farhi, E., & Goldstone, J. (2014). A Quantum Approximate Optimization Algorithm. arXiv:1411.4028
2. Qiskit Documentation: https://qiskit.org/documentation/

## Contact

For questions or issues:
- Open an issue on GitHub
- Contact your HPC support team for cluster-specific questions

---

**Status**: Production-ready ✅

**Last Updated**: October 2025
