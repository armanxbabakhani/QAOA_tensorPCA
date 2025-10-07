# 🚀 QAOA k-XOR Supercomputer Package - Complete Summary

## ✅ What Has Been Created

A complete, production-ready package for running QAOA experiments on the noisy k-XOR problem, optimized for supercomputer execution.

### 📊 Experiment Specifications

**Problem**: Noisy k-XOR with planted solution recovery using QAOA

**Fixed Parameters**:
- k = 3 (3-XOR)
- Noise probability = 0.25 (25% error rate)
- QAOA layers (p) = 6
- M = 0.5 × N² clauses for each N

**Problem Sizes**: N ∈ {6, 7, 8, 9, 10, 11, 12}

**Expected Runtime**: 1.5-3 hours total

**Output**: Complete JSON files with all QAOA parameters, overlaps, energies, and optimization history

---

## 📁 Complete File List

### Core Scripts (Must Transfer to HPC)

| File | Purpose | Size |
|------|---------|------|
| `qaoa_supercomputer_experiment.py` | Main experiment (N=6-12) | ~13 KB |
| `test_supercomputer_script.py` | Quick test (N=6-7) | ~4 KB |
| `analyze_results.py` | Post-processing & plots | ~8 KB |
| `requirements.txt` | Python dependencies | ~100 B |

### HPC Submission Scripts

| File | Purpose |
|------|---------|
| `submit_hpc.sh` | SLURM job submission |
| `submit_hpc_pbs.sh` | PBS/Torque submission |

### Documentation

| File | Purpose |
|------|---------|
| `README_SUPERCOMPUTER.md` | Quick start guide (this summary) |
| `README_HPC.md` | Detailed HPC instructions |
| `QUICKSTART.md` | Daily usage for local runs |
| `README_QAOA.md` | Original QAOA documentation |

### Utility Scripts

| File | Purpose |
|------|---------|
| `run.sh` | Convenience script for common tasks |
| `setup_venv.sh` | Automated environment setup |

### Support Files

| File | Purpose |
|------|---------|
| `.gitignore` | Git ignore rules |
| `SETUP_COMPLETE.md` | Initial setup notes |

---

## 🎯 Quick Command Reference

### Local Testing (Before HPC)

```bash
# Setup environment
./run.sh setup

# Run quick test (N=6,7, ~3 min)
./run.sh test

# Check status
./run.sh status

# Analyze test results
./run.sh analyze qaoa_test_results.json

# Create HPC package
./run.sh package
```

### On Supercomputer

```bash
# Transfer files
scp qaoa_kxor_hpc_package.tar.gz user@hpc.edu:~/

# On HPC: Setup
tar -xzf qaoa_kxor_hpc_package.tar.gz
module load python/3.10
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Submit job
sbatch submit_hpc.sh

# Monitor
squeue -u $USER
tail -f qaoa_kxor_*.out

# Check progress
ls -lh qaoa_results_N*.json
```

### After Completion

```bash
# Download results
scp user@hpc.edu:~/kXOR/qaoa_final_results_*.json ./

# Analyze
./run.sh analyze qaoa_final_results_noise0.25_p6.json
```

---

## 📊 Expected Results Structure

### Main Output File
`qaoa_final_results_noise0.25_p6.json`

Contains for each N:
1. **Problem Instance**
   - Planted solution (binary string)
   - All M subsets of size k
   - Coefficients b_i for cost Hamiltonian
   - True and noisy XOR values

2. **QAOA Results**
   - Optimal parameters (12 values: 6 layers × 2)
   - Optimal overlap with planted solution
   - Final energy (cost Hamiltonian expectation)
   - Number of optimization iterations

3. **Optimization History**
   - Parameters at each iteration
   - Overlap at each iteration
   - Energy at each iteration

4. **Timing Information**
   - Optimization time
   - Total experiment time
   - Timestamp

### Generated Analysis Files
- `*.csv` - Tabular results
- `*_plots.png` - 6-panel analysis plot
- `*_overlap_detail.png` - Detailed overlap vs N

---

## 🔬 Key Metrics to Analyze

### 1. Overlap with Planted Solution
- **Definition**: Probability of measuring the planted solution
- **Range**: [0, 1]
- **Good performance**: > 0.1 for noisy problems
- **Perfect recovery**: 1.0

### 2. Energy (Cost Hamiltonian)
- **Definition**: Expectation value of H_C = Σ b_i Z^{S_i}
- **Interpretation**: More negative = better
- **Scales with**: M (number of clauses)

### 3. Scaling Behavior
- **Question**: How does overlap decrease with N?
- **Expected**: Exponential decay or polynomial
- **Important for**: Understanding QAOA limitations

---

## ⚙️ Customization Guide

### Change Noise Level

Edit `qaoa_supercomputer_experiment.py`, line ~354:
```python
noise_prob = 0.25    # Change to 0.0, 0.1, 0.3, etc.
```

### Change QAOA Layers

Edit line ~355:
```python
p_layers = 6         # Change to 1, 2, 4, 8, etc.
```

### Change Problem Sizes

Edit line ~356:
```python
N_values = [6, 7, 8, 9, 10, 11, 12]  # Add or remove values
```

### Change k-XOR Size

Edit line ~353:
```python
k = 3                # Change to 2, 4, 5, etc.
```

**Note**: After any changes, re-run test before HPC submission!

---

## 💾 Resource Requirements

### Memory by Problem Size

| N | Hilbert Dim | Memory | Recommended Node |
|---|-------------|--------|------------------|
| 6 | 64 | <1 GB | Standard |
| 7 | 128 | <1 GB | Standard |
| 8 | 256 | ~1 GB | Standard |
| 9 | 512 | ~2 GB | Standard |
| 10 | 1024 | ~4 GB | Standard |
| 11 | 2048 | ~8 GB | Standard |
| 12 | 4096 | ~16 GB | High-memory |
| 13 | 8192 | ~32 GB | High-memory |
| 14 | 16384 | ~64 GB | High-memory |
| 15 | 32768 | ~128 GB | Ultra high-memory |

**Recommendation**: N ≤ 12 for standard nodes, N > 12 requires special resources

### CPU Usage
- Single-threaded (statevector simulation)
- Can use 2-4 cores for SciPy optimizations
- No benefit from >4 cores

### Time Estimates (p=6 layers)

| N | Optimization Time | Wall Time |
|---|-------------------|-----------|
| 6 | ~1 min | ~1 min |
| 7 | ~2 min | ~2 min |
| 8 | ~4 min | ~5 min |
| 9 | ~8 min | ~10 min |
| 10 | ~15 min | ~20 min |
| 11 | ~30 min | ~35 min |
| 12 | ~60 min | ~70 min |

**Total for N=6-12**: ~2 hours

---

## 🐛 Common Issues & Solutions

### Issue: "Module not found" errors
**Solution**: Activate virtual environment
```bash
source venv/bin/activate
```

### Issue: Out of memory
**Solution**: 
1. Request more memory in submit script
2. Reduce problem size (remove large N values)
3. Use high-memory nodes

### Issue: Job times out
**Solution**:
1. Increase wall time in submit script
2. Reduce maxiter in code (line ~363)
3. Reduce p_layers (fewer QAOA layers)

### Issue: Optimizer warnings
**Solution**: These are normal SciPy warnings, can be ignored:
- `SparseEfficiencyWarning`
- `ComplexWarning`

### Issue: Slow performance
**Solution**:
1. Check if running on login node (don't!)
2. Verify Python is using system BLAS/LAPACK
3. Reduce optimizer iterations

---

## 📈 Expected Performance Patterns

### With Noise = 0.25

Based on theoretical expectations:

1. **Overlap decreases with N**
   - N=6: ~0.15-0.30
   - N=8: ~0.05-0.15
   - N=10: ~0.01-0.05
   - N=12: ~0.001-0.01

2. **Energy becomes more negative with M**
   - Larger problems have more clauses
   - Energy scales approximately linearly with M

3. **Optimization becomes harder**
   - More iterations needed for larger N
   - Convergence may be incomplete for large N

---

## ✨ Next Steps After Results

### 1. Vary Noise
Run experiments with different noise levels:
- 0.0 (no noise) - baseline
- 0.1 (low noise)
- 0.25 (moderate noise) - current
- 0.4 (high noise)

### 2. Vary QAOA Layers
Test different p values:
- p=1: Fast, poor quality
- p=3: Moderate
- p=6: Current (good balance)
- p=10: Slow, potentially better

### 3. Compare k Values
Test different XOR sizes:
- k=2: Easier problem
- k=3: Current
- k=4: Harder problem

### 4. Scaling Study
- Plot overlap vs N for different parameters
- Fit exponential or polynomial decay
- Determine QAOA effectiveness threshold

---

## 📚 Files Needed for HPC

**Minimal set** (must transfer):
```
qaoa_supercomputer_experiment.py
requirements.txt
submit_hpc.sh (or submit_hpc_pbs.sh)
```

**Recommended set** (includes testing and analysis):
```
qaoa_supercomputer_experiment.py
test_supercomputer_script.py
analyze_results.py
requirements.txt
submit_hpc.sh
README_HPC.md
```

**Complete package** (everything):
```bash
./run.sh package  # Creates qaoa_kxor_hpc_package.tar.gz
```

---

## 🎓 Understanding the Output

### Overlap Interpretation

| Overlap | Meaning |
|---------|---------|
| > 0.5 | Excellent - Planted solution is most likely |
| 0.1-0.5 | Good - Planted solution in top few states |
| 0.01-0.1 | Moderate - May need post-processing |
| < 0.01 | Poor - QAOA struggling with this instance |

### Energy Interpretation

Energy is problem-dependent. Key insights:
- **Relative change**: Compare energy between N values
- **Optimization quality**: Lower energy ≠ better overlap necessarily
- **Noise effect**: More noise → harder to minimize energy

---

## ✅ Final Checklist

Before HPC submission:

- [ ] Tested locally with `./run.sh test`
- [ ] Verified test results look reasonable
- [ ] Adjusted parameters if needed
- [ ] Created package with `./run.sh package`
- [ ] Have HPC account credentials
- [ ] Know your HPC's queue system (SLURM/PBS)
- [ ] Adjusted memory/time in submit script
- [ ] Have backup plan for partial results

After HPC submission:

- [ ] Saved job ID
- [ ] Monitoring job status
- [ ] Checking intermediate results
- [ ] Planning analysis approach

After completion:

- [ ] Downloaded all result files
- [ ] Run analysis script
- [ ] Generated plots
- [ ] Backed up results

---

## 📞 Support Contacts

**For HPC issues**: Contact your institution's HPC support team

**For code issues**: Check:
1. Python traceback in error logs
2. Intermediate JSON files
3. Test results
4. This documentation

---

## 🎉 Success Criteria

Your experiment is successful if:

✅ All N values complete without errors  
✅ JSON files are generated and valid  
✅ Overlap values are > 0 (non-zero)  
✅ Optimization history shows convergence  
✅ Actual noise rate ≈ target (0.25 ± 0.05)  
✅ Runtime matches estimates  
✅ Analysis produces plots  

---

**Package Version**: 1.0  
**Last Updated**: October 2025  
**Python**: ≥3.9 (3.10+ recommended)  
**Qiskit**: ≥2.0  

**Ready for supercomputer deployment!** 🚀

For questions, refer to `README_HPC.md` for detailed instructions.
