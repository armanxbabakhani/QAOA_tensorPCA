#!/bin/bash

# GitHub Upload Script
# Automates the process of uploading this project to GitHub

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}GitHub Repository Setup${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo -e "${RED}Error: git is not installed${NC}"
    echo "Please install git first"
    exit 1
fi

# Check if already a git repository
if [ -d .git ]; then
    echo -e "${YELLOW}Warning: This directory is already a git repository${NC}"
    read -p "Do you want to continue? This will not delete existing git data. (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Cancelled"
        exit 0
    fi
else
    # Initialize git repository
    echo -e "${GREEN}Initializing git repository...${NC}"
    git init
fi

# Create/update .gitignore
echo -e "${GREEN}Updating .gitignore...${NC}"
cat > .gitignore << 'EOF'
# Virtual Environment
venv/
env/
ENV/
.venv/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# Distribution / packaging
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Jupyter Notebook
.ipynb_checkpoints
*.ipynb_checkpoints/

# Output files - Keep test results but ignore large datasets
qaoa_all_results_intermediate.json
qaoa_kxor_hpc_package.tar.gz

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# macOS
.DS_Store
.AppleDouble
.LSOverride

# Qiskit
.qiskit/

# Large result files (optional - comment out if you want to include them)
# *.png
# *.json
EOF

echo -e "${GREEN}Git ignore file updated${NC}"
echo ""

# Add all files
echo -e "${GREEN}Adding files to git...${NC}"
git add .

# Show status
echo ""
echo -e "${YELLOW}Files to be committed:${NC}"
git status --short

echo ""
echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}Next Steps:${NC}"
echo -e "${YELLOW}========================================${NC}"
echo ""
echo "1. Create a new repository on GitHub:"
echo "   - Go to https://github.com/new"
echo "   - Repository name: qaoa-noisy-kxor (or your choice)"
echo "   - Description: QAOA for Noisy k-XOR Problem"
echo "   - Keep it PUBLIC"
echo "   - Do NOT initialize with README, .gitignore, or license"
echo ""
echo "2. After creating the repository, run:"
echo ""
echo -e "   ${GREEN}git commit -m \"Initial commit: QAOA for noisy k-XOR with HPC support\"${NC}"
echo -e "   ${GREEN}git branch -M main${NC}"
echo -e "   ${GREEN}git remote add origin https://github.com/yourusername/qaoa-noisy-kxor.git${NC}"
echo -e "   ${GREEN}git push -u origin main${NC}"
echo ""
echo "   Replace 'yourusername' with your GitHub username"
echo ""
echo "3. Or if you want to commit and get the commands now:"
echo ""

read -p "Do you want to commit now? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    read -p "Enter your GitHub username: " github_user
    
    if [ -z "$github_user" ]; then
        echo -e "${RED}Error: GitHub username cannot be empty${NC}"
        exit 1
    fi
    
    read -p "Enter repository name (default: qaoa-noisy-kxor): " repo_name
    repo_name=${repo_name:-qaoa-noisy-kxor}
    
    echo ""
    echo -e "${GREEN}Committing files...${NC}"
    git commit -m "Initial commit: QAOA for noisy k-XOR with HPC support"
    
    echo -e "${GREEN}Setting up remote...${NC}"
    git branch -M main
    
    # Check if remote already exists
    if git remote | grep -q "^origin$"; then
        echo -e "${YELLOW}Remote 'origin' already exists. Updating URL...${NC}"
        git remote set-url origin "https://github.com/${github_user}/${repo_name}.git"
    else
        git remote add origin "https://github.com/${github_user}/${repo_name}.git"
    fi
    
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}Ready to push!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Before pushing, make sure you've created the repository on GitHub:"
    echo "https://github.com/${github_user}/${repo_name}"
    echo ""
    read -p "Have you created the repository on GitHub? (y/N) " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo ""
        echo -e "${GREEN}Pushing to GitHub...${NC}"
        git push -u origin main
        
        echo ""
        echo -e "${GREEN}========================================${NC}"
        echo -e "${GREEN}Success!${NC}"
        echo -e "${GREEN}========================================${NC}"
        echo ""
        echo "Your repository is now live at:"
        echo "https://github.com/${github_user}/${repo_name}"
        echo ""
        echo "Clone URL: https://github.com/${github_user}/${repo_name}.git"
        echo ""
    else
        echo ""
        echo -e "${YELLOW}Please create the repository first, then run:${NC}"
        echo -e "${GREEN}git push -u origin main${NC}"
        echo ""
    fi
else
    echo ""
    echo -e "${YELLOW}Files staged but not committed${NC}"
    echo "When ready, run the commands above"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Pro Tips:${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "• Add a description and topics on GitHub for better discoverability"
echo "• Consider adding:"
echo "  - Topics: quantum-computing, qaoa, satisfiability, qiskit"
echo "  - Website: Link to documentation or paper"
echo "• Enable GitHub Pages for documentation (optional)"
echo "• Add collaborators under Settings > Collaborators"
echo ""
