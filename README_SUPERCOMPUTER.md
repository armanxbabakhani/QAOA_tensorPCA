# QAOA Noisy k-XOR Supercomputer Experiment - Complete Package

## 📦 Package Contents

This package contains everything needed to run large-scale QAOA experiments for the noisy k-XOR problem on a supercomputer.

### Core Files

1. **`qaoa_supercomputer_experiment.py`** ⭐
   - Main experiment script optimized for HPC systems
   - Tests N=6,7,8,9,10,11,12 with noise=0.25, p=6 layers
   - Saves complete results to JSON after each experiment
   - Estimated runtime: 1.5-3 hours

2. **`test_supercomputer_script.py`**
   - Quick test script (runs N=6,7 only)
   - Verifies everything works before full run (~3 minutes)

3. **`analyze_results.py`**
   - Post-processing script for results analysis
   - Creates plots and exports CSV
   - Usage: `python analyze_results.py results.json`

### HPC Submission Scripts

4. **`submit_hpc.sh`** - SLURM submission script
5. **`submit_hpc_pbs.sh`** - PBS/Torque submission script

### Documentation

6. **`README_HPC.md`** - Complete HPC usage guide
7. **`requirements.txt`** - Python dependencies
8. This file - Quick reference

## 🚀 Quick Start

### On Your Local Machine (Testing)

```bash
# 1. Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Run quick test (N=6,7 only, ~3 minutes)
python test_supercomputer_script.py

# 3. Analyze test results
python analyze_results.py qaoa_test_results.json
```

### On Supercomputer (Full Experiment)

```bash
# 1. Transfer files to HPC
scp *.py requirements.txt *.sh username@hpc.edu:~/kXOR/

# 2. SSH and setup
ssh username@hpc.edu
cd ~/kXOR
module load python/3.10
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Submit job
sbatch submit_hpc.sh

# 4. Monitor progress
tail -f qaoa_kxor_*.out
ls -lh qaoa_results_N*.json  # Check completed experiments

# 5. Download results when done
# (On local machine)
scp username@hpc.edu:~/kXOR/qaoa_final_results_*.json ./

# 6. Analyze
python analyze_results.py qaoa_final_results_noise0.25_p6.json
```

## 📊 Experiment Configuration

### Fixed Parameters
- **k-XOR size**: 3
- **Noise probability**: 0.25 (25% error rate)
- **QAOA layers (p)**: 6
- **Number of clauses (M)**: 0.5 × N² for each N

### Problem Sizes (N)
- N = 6, 7, 8, 9, 10, 11, 12

### Expected Runtimes (per N)
| N  | Dim  | M  | Time     | Memory |
|----|------|----|---------  |--------|
| 6  | 64   | 18 | ~1 min   | <1 GB  |
| 7  | 128  | 24 | ~2 min   | <1 GB  |
| 8  | 256  | 32 | ~4 min   | ~1 GB  |
| 9  | 512  | 40 | ~8 min   | ~2 GB  |
| 10 | 1024 | 50 | ~15 min  | ~4 GB  |
| 11 | 2048 | 60 | ~30 min  | ~8 GB  |
| 12 | 4096 | 72 | ~60 min  | ~16 GB |

**Total**: ~2 hours

## 📁 Output Files

The experiment generates the following files:

### During Execution
- `qaoa_results_N{N}_noise0.25_p6.json` - Individual result for each N
- `qaoa_all_results_intermediate.json` - Cumulative results (crash recovery)

### Final Results
- `qaoa_final_results_noise0.25_p6.json` - Complete results for all N values
- Contains:
  - All QAOA parameters (optimal gammas and betas)
  - Overlap values with planted solution
  - Energy values
  - Optimization history
  - Problem instances (subsets, coefficients)
  - Timing information

### After Analysis
- `qaoa_final_results_noise0.25_p6.csv` - Tabular results
- `qaoa_final_results_noise0.25_p6_plots.png` - Comprehensive plots
- `qaoa_final_results_noise0.25_p6_overlap_detail.png` - Detailed overlap plot

## 🔬 Results Structure

### JSON Format

```json
{
  "metadata": {
    "experiment_name": "QAOA_Noisy_kXOR_Scaling_Study",
    "start_time": "2025-10-07T...",
    "total_runtime_hours": 2.5
  },
  "fixed_parameters": {
    "k": 3,
    "noise_probability": 0.25,
    "p_layers": 6
  },
  "experiments": [
    {
      "experiment_params": {
        "N": 6,
        "M": 18,
        "actual_noise_rate": 0.2778
      },
      "problem_instance": {
        "planted_solution": "001110",
        "subsets": [[0,1,2], [1,3,4], ...],
        "b_coefficients": [1, -1, 1, ...]
      },
      "qaoa_results": {
        "optimal_parameters": [0.785, 1.234, ...],  // 12 values (6 layers × 2)
        "optimal_overlap": 0.239969,
        "final_energy": -0.108563
      },
      "optimization_history": [
        {"parameters": [...], "overlap": 0.037, "energy": -1.106},
        ...
      ],
      "timing": {
        "optimization_time_seconds": 62.2,
        "total_experiment_time_seconds": 62.3
      }
    },
    // ... more experiments for N=7,8,9,10,11,12
  ]
}
```

## 🔧 Customization

### Modify Experiment Parameters

Edit `qaoa_supercomputer_experiment.py`, function `main()`:

```python
k = 3                    # k-XOR size
noise_prob = 0.25        # Noise probability (0.0 to 0.5)
p_layers = 6             # QAOA layers
N_values = [6, 7, 8, 9, 10, 11, 12]  # Problem sizes
```

### Adjust HPC Resources

Edit `submit_hpc.sh` header:

```bash
#SBATCH --time=04:00:00      # Increase for more N values
#SBATCH --mem=16G            # Increase for larger N
#SBATCH --cpus-per-task=4
```

For N > 12, significantly more memory is needed:
- N=13: ~32 GB
- N=14: ~64 GB
- N=15: ~128 GB (not recommended with statevector)

## 📈 Key Metrics

### Overlap
- **What**: Probability of measuring the planted solution
- **Range**: 0 to 1
- **Interpretation**: 
  - 1.0 = perfect recovery
  - >0.5 = likely correct
  - <0.1 = poor performance

### Energy
- **What**: Expectation value of cost Hamiltonian
- **Interpretation**: More negative = better
- Context-dependent (varies with M and noise)

### Actual Noise Rate
- **What**: Realized noise in generated instance
- **Should be**: Close to target (0.25)
- Small deviations are normal due to randomness

## 🐛 Troubleshooting

### Memory Errors
```bash
# Increase memory in submit script
#SBATCH --mem=32G  # or higher
```

### Timeout
```bash
# Increase time limit
#SBATCH --time=08:00:00
```

### Package Errors
```bash
# Reinstall in clean environment
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Partial Results
If job crashes, intermediate results are saved:
```bash
# Check completed experiments
ls -lh qaoa_results_N*.json

# View cumulative results
cat qaoa_all_results_intermediate.json
```

## 📚 Dependencies

- Python ≥ 3.9 (3.10 or 3.11 recommended)
- qiskit ≥ 2.0
- qiskit-algorithms ≥ 0.3
- numpy ≥ 1.21
- scipy ≥ 1.7
- matplotlib ≥ 3.5 (for analysis only)

## 📖 References

1. **QAOA**: Farhi & Goldstone (2014), "A Quantum Approximate Optimization Algorithm"
2. **k-XOR**: Satisfiability problems with XOR constraints
3. **Qiskit**: https://qiskit.org/

## ✅ Checklist for HPC Run

- [ ] Files transferred to HPC system
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Test run completed successfully (`python test_supercomputer_script.py`)
- [ ] HPC submission script adjusted for your system
- [ ] Job submitted (`sbatch submit_hpc.sh`)
- [ ] Monitoring job progress
- [ ] Results downloaded after completion
- [ ] Analysis performed (`python analyze_results.py`)

## 💡 Tips

1. **Always run test first**: Verify everything works with `test_supercomputer_script.py`
2. **Monitor progress**: Check intermediate JSON files
3. **Save job ID**: `sbatch submit_hpc.sh` returns a job ID - save it!
4. **Check logs**: Review `.out` and `.err` files for issues
5. **Backup results**: Copy JSON files to multiple locations

## 🆘 Support

For HPC-specific issues:
- Contact your institution's HPC support team
- Check system documentation
- Review job logs (`.out` and `.err` files)

For code/algorithm issues:
- Review the Python traceback in error logs
- Check intermediate JSON files for partial results
- Verify Python and package versions

## 📝 Citation

If you use these results in a publication:

```
QAOA Noisy k-XOR Scaling Study
Configuration: k=3, p=6 layers, noise=0.25
Problem sizes: N ∈ {6, 7, 8, 9, 10, 11, 12}
Method: Statevector simulation with COBYLA optimizer
Generated: [Your Date]
```

---

**Ready to run on supercomputer!** 🚀

For detailed HPC instructions, see `README_HPC.md`
