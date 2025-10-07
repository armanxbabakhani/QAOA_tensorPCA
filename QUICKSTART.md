# Quick Start Guide: QAOA for Noisy k-XOR

## Virtual Environment Setup ✓

The virtual environment has been created and all packages are installed!

## Daily Usage

### 1. Activate the Virtual Environment

Before running any Python code in this project:

```bash
source venv/bin/activate
```

You'll know it's activated when you see `(venv)` in your terminal prompt.

### 2. Run the QAOA Simulation

```bash
python qaoa_noisy_kxor.py
```

### 3. Deactivate When Done

```bash
deactivate
```

## Virtual Environment Files

- `venv/` - The virtual environment folder (not tracked in git)
- `requirements.txt` - List of all required packages
- `setup_venv.sh` - Automated setup script

## Common Tasks

### Install New Packages

```bash
# Activate venv first
source venv/bin/activate

# Install package
pip install package-name

# Save to requirements
pip freeze > requirements.txt
```

### Recreate Virtual Environment

If you need to start fresh:

```bash
# Remove old environment
rm -rf venv

# Run setup again
./setup_venv.sh
```

### Check Installed Packages

```bash
source venv/bin/activate
pip list
```

## Troubleshooting

**Problem**: `command not found: python`
**Solution**: Use `python3` instead, or activate the venv which aliases python3 to python

**Problem**: Import errors
**Solution**: Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
```

**Problem**: Package not found
**Solution**: Install from requirements:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## Project Structure

```
kXOR/
├── venv/                          # Virtual environment (git-ignored)
├── qaoa_noisy_kxor.py            # Main QAOA implementation
├── requirements.txt               # Python dependencies
├── setup_venv.sh                 # Setup script
├── README_QAOA.md                # Full documentation
├── QUICKSTART.md                 # This file
├── .gitignore                    # Git ignore rules
└── *.png                         # Output visualizations
```

## Next Steps

1. ✅ Virtual environment is set up
2. ✅ All packages are installed
3. ✅ Script is working and producing results
4. Try modifying parameters in `main()` function:
   - Change `N` (number of spins)
   - Change `k` (subset size)
   - Change `M` (number of clauses)
   - Change `noise_prob` (noise level)
   - Change `p_layers` (QAOA depth)

Happy quantum computing! 🚀
