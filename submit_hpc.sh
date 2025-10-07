#!/bin/bash
#SBATCH --job-name=qaoa_kxor
#SBATCH --output=qaoa_kxor_%j.out
#SBATCH --error=qaoa_kxor_%j.err
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G

# SLURM submission script for QAOA k-XOR experiment
# Adjust the SBATCH parameters above according to your HPC system

echo "=================================================="
echo "QAOA k-XOR Experiment - SLURM Job"
echo "=================================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $SLURM_NODELIST"
echo "Start Time: $(date)"
echo "Working Directory: $(pwd)"
echo "=================================================="
echo ""

# Load required modules (adjust for your HPC system)
# module load python/3.10
# module load scipy-stack

# Activate virtual environment
source venv/bin/activate

# Check Python and package versions
echo "Python version:"
python --version
echo ""
echo "Installed packages:"
pip list | grep -E "(qiskit|numpy|scipy)"
echo ""

# Run the experiment
echo "Starting QAOA experiment..."
echo "=================================================="
python qaoa_supercomputer_experiment.py

exit_code=$?

echo ""
echo "=================================================="
echo "Job completed with exit code: $exit_code"
echo "End Time: $(date)"
echo "=================================================="

exit $exit_code
