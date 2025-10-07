#!/bin/bash

# Convenience script for common QAOA experiment tasks
# Usage: ./run.sh [command]

set -e  # Exit on error

VENV_DIR="venv"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if virtual environment exists
check_venv() {
    if [ ! -d "$VENV_DIR" ]; then
        print_error "Virtual environment not found!"
        echo "Run: ./run.sh setup"
        exit 1
    fi
}

# Activate virtual environment
activate_venv() {
    source "$VENV_DIR/bin/activate"
}

# Setup command
cmd_setup() {
    print_header "Setting up environment"
    
    if [ -d "$VENV_DIR" ]; then
        print_info "Virtual environment already exists"
        read -p "Do you want to recreate it? (y/N) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf "$VENV_DIR"
        else
            print_info "Skipping virtual environment creation"
            activate_venv
            pip install --upgrade pip
            pip install -r requirements.txt
            print_success "Packages updated"
            return
        fi
    fi
    
    print_info "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
    activate_venv
    
    print_info "Upgrading pip..."
    pip install --upgrade pip
    
    print_info "Installing requirements..."
    pip install -r requirements.txt
    
    print_success "Setup complete!"
    print_info "Virtual environment created in: $VENV_DIR"
}

# Test command
cmd_test() {
    print_header "Running quick test (N=6,7)"
    check_venv
    activate_venv
    
    python test_supercomputer_script.py
    
    if [ -f "qaoa_test_results.json" ]; then
        print_success "Test completed successfully!"
        print_info "Analyzing results..."
        python analyze_results.py qaoa_test_results.json
    fi
}

# Full experiment command
cmd_run() {
    print_header "Running full experiment (N=6-12)"
    check_venv
    activate_venv
    
    print_info "This will take approximately 1.5-3 hours"
    read -p "Do you want to continue? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Cancelled"
        exit 0
    fi
    
    python qaoa_supercomputer_experiment.py
}

# Analyze command
cmd_analyze() {
    print_header "Analyzing results"
    check_venv
    activate_venv
    
    if [ $# -eq 0 ]; then
        # Find most recent results file
        RESULT_FILE=$(ls -t qaoa_final_results_*.json 2>/dev/null | head -1)
        if [ -z "$RESULT_FILE" ]; then
            RESULT_FILE=$(ls -t qaoa_*results*.json 2>/dev/null | head -1)
        fi
        
        if [ -z "$RESULT_FILE" ]; then
            print_error "No results file found"
            echo "Usage: ./run.sh analyze [results_file.json]"
            exit 1
        fi
        
        print_info "Using most recent file: $RESULT_FILE"
    else
        RESULT_FILE="$1"
    fi
    
    if [ ! -f "$RESULT_FILE" ]; then
        print_error "File not found: $RESULT_FILE"
        exit 1
    fi
    
    python analyze_results.py "$RESULT_FILE"
}

# Clean command
cmd_clean() {
    print_header "Cleaning up"
    
    print_info "This will remove:"
    echo "  - All result JSON files"
    echo "  - All plot PNG files"
    echo "  - All CSV files"
    echo "  - __pycache__ directories"
    echo ""
    read -p "Are you sure? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Cancelled"
        exit 0
    fi
    
    rm -f qaoa_*results*.json
    rm -f qaoa_*.png
    rm -f qaoa_*.csv
    rm -rf __pycache__
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    
    print_success "Cleaned up"
}

# Status command
cmd_status() {
    print_header "Status"
    
    echo ""
    echo "Virtual Environment:"
    if [ -d "$VENV_DIR" ]; then
        print_success "Exists at: $VENV_DIR"
        activate_venv
        echo "  Python: $(python --version)"
        echo "  Qiskit: $(python -c 'import qiskit; print(qiskit.__version__)' 2>/dev/null || echo 'Not installed')"
    else
        print_error "Not found (run: ./run.sh setup)"
    fi
    
    echo ""
    echo "Result Files:"
    RESULT_COUNT=$(ls qaoa_*results*.json 2>/dev/null | wc -l)
    if [ $RESULT_COUNT -gt 0 ]; then
        print_success "Found $RESULT_COUNT result file(s):"
        ls -lh qaoa_*results*.json 2>/dev/null | awk '{print "  " $9 " (" $5 ")"}'
    else
        print_info "No result files found"
    fi
    
    echo ""
    echo "Individual Experiments:"
    EXP_COUNT=$(ls qaoa_results_N*.json 2>/dev/null | wc -l)
    if [ $EXP_COUNT -gt 0 ]; then
        print_success "Found $EXP_COUNT individual experiment(s):"
        ls qaoa_results_N*.json 2>/dev/null | while read f; do
            N=$(echo "$f" | grep -oE "N[0-9]+" | grep -oE "[0-9]+")
            SIZE=$(ls -lh "$f" | awk '{print $5}')
            echo "  N=$N ($SIZE)"
        done
    else
        print_info "No individual experiments found"
    fi
    
    echo ""
}

# Package command (for HPC transfer)
cmd_package() {
    print_header "Creating HPC package"
    
    PACKAGE_NAME="qaoa_kxor_hpc_package.tar.gz"
    
    print_info "Packaging files for HPC transfer..."
    
    tar -czf "$PACKAGE_NAME" \
        qaoa_supercomputer_experiment.py \
        test_supercomputer_script.py \
        analyze_results.py \
        requirements.txt \
        submit_hpc.sh \
        submit_hpc_pbs.sh \
        README_HPC.md \
        README_SUPERCOMPUTER.md \
        2>/dev/null || print_error "Some files may be missing"
    
    if [ -f "$PACKAGE_NAME" ]; then
        SIZE=$(ls -lh "$PACKAGE_NAME" | awk '{print $5}')
        print_success "Package created: $PACKAGE_NAME ($SIZE)"
        echo ""
        echo "Transfer to HPC with:"
        echo "  scp $PACKAGE_NAME username@hpc.edu:~/"
        echo ""
        echo "On HPC, extract with:"
        echo "  tar -xzf $PACKAGE_NAME"
    else
        print_error "Failed to create package"
        exit 1
    fi
}

# Help command
cmd_help() {
    cat << EOF
QAOA k-XOR Experiment Runner

Usage: ./run.sh [command]

Commands:
  setup      Set up virtual environment and install dependencies
  test       Run quick test with N=6,7 (takes ~3 minutes)
  run        Run full experiment with N=6-12 (takes ~2 hours)
  analyze    Analyze results and create plots
             Usage: ./run.sh analyze [results_file.json]
  status     Show current status (venv, results, etc.)
  package    Create a tar.gz package for HPC transfer
  clean      Remove all result files and cache
  help       Show this help message

Examples:
  ./run.sh setup                    # First time setup
  ./run.sh test                     # Run quick test
  ./run.sh run                      # Run full experiment
  ./run.sh analyze                  # Analyze most recent results
  ./run.sh analyze results.json     # Analyze specific file
  ./run.sh package                  # Create HPC package

For more information, see:
  - README_SUPERCOMPUTER.md (overview)
  - README_HPC.md (detailed HPC guide)

EOF
}

# Main dispatcher
main() {
    if [ $# -eq 0 ]; then
        cmd_help
        exit 0
    fi
    
    COMMAND="$1"
    shift
    
    case "$COMMAND" in
        setup)
            cmd_setup "$@"
            ;;
        test)
            cmd_test "$@"
            ;;
        run)
            cmd_run "$@"
            ;;
        analyze)
            cmd_analyze "$@"
            ;;
        status)
            cmd_status "$@"
            ;;
        package)
            cmd_package "$@"
            ;;
        clean)
            cmd_clean "$@"
            ;;
        help|--help|-h)
            cmd_help
            ;;
        *)
            print_error "Unknown command: $COMMAND"
            echo ""
            cmd_help
            exit 1
            ;;
    esac
}

main "$@"
