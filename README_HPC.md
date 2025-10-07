# Running QAOA k-XOR Experiments on a Supercomputer

This guide explains how to run the QAOA noisy k-XOR scaling experiments on an HPC (High-Performance Computing) system.

## Experiment Overview

**Script**: `qaoa_supercomputer_experiment.py`

**Configuration**:
- **Noise probability**: 0.25 (25% error rate)
- **k-XOR size**: 3 (fixed)
- **QAOA layers (p)**: 6 (fixed)
- **Problem sizes (N)**: 6, 7, 8, 9, 10, 11, 12
- **Number of clauses (M)**: 0.5 × N² for each N

**Expected Runtime**: 1.5 to 3 hours total

**Output Files**:
- `qaoa_final_results_noise0.25_p6.json` - Complete results for all N values
- `qaoa_results_N{N}_noise0.25_p6.json` - Individual results for each N
- `qaoa_all_results_intermediate.json` - Cumulative results (updated after each experiment)

## Setup Instructions

### 1. Transfer Files to Supercomputer

Transfer the following files to your HPC system:

```bash
# Using scp
scp qaoa_supercomputer_experiment.py username@hpc.institution.edu:~/kXOR/
scp requirements.txt username@hpc.institution.edu:~/kXOR/
scp submit_hpc.sh username@hpc.institution.edu:~/kXOR/

# Or using rsync
rsync -avz --include='*.py' --include='*.txt' --include='*.sh' \
  ./ username@hpc.institution.edu:~/kXOR/
```

### 2. Set Up Environment on HPC

SSH into your HPC system and set up the environment:

```bash
ssh username@hpc.institution.edu
cd ~/kXOR

# Load Python module (adjust for your system)
module load python/3.10  # or python/3.11

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install required packages
pip install --upgrade pip
pip install -r requirements.txt

# Verify installation
python -c "import qiskit; print(f'Qiskit {qiskit.__version__}')"
```

### 3. Submit the Job

Choose the appropriate submission script for your HPC system:

#### For SLURM-based systems (most common):

```bash
sbatch submit_hpc.sh
```

#### For PBS/Torque systems:

```bash
qsub submit_hpc_pbs.sh
```

#### For direct execution (testing/debugging):

```bash
source venv/bin/activate
python qaoa_supercomputer_experiment.py
```

## Monitoring the Job

### Check job status:

**SLURM**:
```bash
squeue -u $USER
scontrol show job <JOBID>
```

**PBS**:
```bash
qstat -u $USER
```

### View output in real-time:

```bash
tail -f qaoa_kxor_*.out
```

### Check progress:

The script saves intermediate results after each N value, so you can check progress:

```bash
# List completed experiments
ls -lh qaoa_results_N*.json

# View latest results
cat qaoa_all_results_intermediate.json | grep -A 3 "optimal_overlap"
```

## Customizing the Experiment

### Modify Parameters

Edit `qaoa_supercomputer_experiment.py` and change these variables in the `main()` function:

```python
k = 3                    # k-XOR size
noise_prob = 0.25        # Noise probability (0.0 to 0.5)
p_layers = 6             # QAOA layers
N_values = [6, 7, 8, 9, 10, 11, 12]  # Problem sizes
```

### Adjust Resource Allocation

Edit the SLURM script (`submit_hpc.sh`) header:

```bash
#SBATCH --time=04:00:00      # Wall time (increase for more N values)
#SBATCH --cpus-per-task=4    # CPU cores
#SBATCH --mem=16G            # Memory (increase for N > 12)
```

For larger problems (N > 12), increase memory:
- N=13: ~32GB
- N=14: ~64GB
- N=15: ~128GB

## Understanding the Output

### JSON Structure

The final results file contains:

```json
{
  "metadata": {
    "experiment_name": "QAOA_Noisy_kXOR_Scaling_Study",
    "start_time": "2025-10-07T...",
    "end_time": "2025-10-07T...",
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
        "actual_noise_rate": 0.2444
      },
      "problem_instance": {
        "planted_solution": "010110",
        "subsets": [[0,1,2], [1,3,4], ...],
        "b_coefficients": [1, -1, 1, ...]
      },
      "qaoa_results": {
        "optimal_parameters": [0.785, 1.234, ...],
        "optimal_overlap": 0.856234,
        "final_energy": -12.345
      },
      "optimization_history": [
        {"parameters": [...], "overlap": 0.125, "energy": -5.2},
        ...
      ],
      "timing": {
        "optimization_time_seconds": 45.2,
        "total_experiment_time_seconds": 47.8
      }
    },
    ...
  ]
}
```

### Key Metrics

- **optimal_overlap**: Probability of measuring the planted solution (0 to 1)
  - Higher is better
  - 1.0 = perfect recovery
  
- **final_energy**: Cost Hamiltonian expectation value
  - More negative = better (for this problem)
  
- **actual_noise_rate**: Realized noise in the generated instance
  - Should be close to target noise_prob (0.25)

## Post-Processing Results

### Extract Summary Table

```bash
python << EOF
import json

with open('qaoa_final_results_noise0.25_p6.json', 'r') as f:
    data = json.load(f)

print("N   M    Overlap   Energy    Time(s)")
print("-" * 45)
for exp in data['experiments']:
    if 'failed' not in exp:
        p = exp['experiment_params']
        r = exp['qaoa_results']
        t = exp['timing']
        print(f"{p['N']:2d}  {p['M']:3d}  {r['optimal_overlap']:.6f}  "
              f"{r['final_energy']:8.4f}  {t['total_experiment_time_seconds']:7.1f}")
EOF
```

### Plot Results (on local machine)

Transfer results back and create plots:

```bash
# Download results
scp username@hpc.institution.edu:~/kXOR/qaoa_final_results_*.json ./

# Create plots with Python
python << EOF
import json
import matplotlib.pyplot as plt

with open('qaoa_final_results_noise0.25_p6.json', 'r') as f:
    data = json.load(f)

N_vals = []
overlaps = []
for exp in data['experiments']:
    if 'failed' not in exp:
        N_vals.append(exp['experiment_params']['N'])
        overlaps.append(exp['qaoa_results']['optimal_overlap'])

plt.figure(figsize=(10, 6))
plt.plot(N_vals, overlaps, 'bo-', markersize=10, linewidth=2)
plt.xlabel('N (Problem Size)', fontsize=14)
plt.ylabel('Overlap with Planted Solution', fontsize=14)
plt.title('QAOA Performance vs Problem Size (p=6, noise=0.25)', fontsize=14)
plt.grid(True, alpha=0.3)
plt.savefig('qaoa_scaling_results.png', dpi=150, bbox_inches='tight')
plt.show()
EOF
```

## Troubleshooting

### Job Fails or Times Out

1. **Check memory**: Increase `--mem` in submit script
2. **Check time limit**: Increase `--time` in submit script
3. **Review error log**: Check `qaoa_kxor_*.err` file

### Python/Package Errors

```bash
# Recreate environment
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Intermediate Results Recovery

If the job crashes, you can still retrieve partial results:

```bash
# Check which N values completed
ls -lh qaoa_results_N*.json

# View cumulative results
cat qaoa_all_results_intermediate.json
```

To resume from a specific N value, edit the script:

```python
N_values = [10, 11, 12]  # Only run remaining values
```

## Performance Notes

### Computational Complexity

- **Hilbert space**: 2^N dimensions
- **Memory usage**: ~O(2^N) for statevector simulation
- **Time per iteration**: ~O(2^N × M × p)

### Scaling

| N  | Dim  | M  | Est. Memory | Est. Time |
|----|------|----|-----------  |-----------|
| 6  | 64   | 18 | <1 GB       | ~30s      |
| 7  | 128  | 24 | <1 GB       | ~1min     |
| 8  | 256  | 32 | ~1 GB       | ~2min     |
| 9  | 512  | 40 | ~2 GB       | ~5min     |
| 10 | 1024 | 50 | ~4 GB       | ~15min    |
| 11 | 2048 | 60 | ~8 GB       | ~30min    |
| 12 | 4096 | 72 | ~16 GB      | ~60min    |

### For N > 12

Not recommended with statevector simulation. Consider:
- Using a sampler-based approach (approximate)
- Running on larger memory nodes (>64GB)
- Using tensor network methods
- GPU acceleration

## Citation

If you use these results in a publication, please cite:

```
QAOA Noisy k-XOR Scaling Study
Parameters: k=3, p=6, noise=0.25
N ∈ {6, 7, 8, 9, 10, 11, 12}
Generated: [DATE]
```

## Contact

For questions or issues with the HPC setup, contact your institution's HPC support team.
