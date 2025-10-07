#!/bin/bash
#PBS -N qaoa_kxor
#PBS -o qaoa_kxor.out
#PBS -e qaoa_kxor.err
#PBS -l walltime=04:00:00
#PBS -l nodes=1:ppn=4
#PBS -l mem=16gb

# PBS submission script for QAOA k-XOR experiment
# Adjust the PBS parameters above according to your HPC system

echo "=================================================="
echo "QAOA k-XOR Experiment - PBS Job"
echo "=================================================="
echo "Job ID: $PBS_JOBID"
echo "Node: $PBS_NODEFILE"
echo "Start Time: $(date)"
echo "Working Directory: $PBS_O_WORKDIR"
echo "=================================================="
echo ""

# Change to working directory
cd $PBS_O_WORKDIR

# Load required modules (adjust for your HPC system)
# module load python/3.10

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
