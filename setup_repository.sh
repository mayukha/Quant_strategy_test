#!/bin/bash

# Quant Strategy Test - Repository Setup Script
# ==============================================

echo "=========================================="
echo "Quant Strategy Test - Repository Setup"
echo "=========================================="
echo ""

# Step 1: Create directory and navigate
echo "📁 Creating repository structure..."
cd /Users/angadchoudhry/quant-playground || exit
mkdir -p quant_strategy_test
cd quant_strategy_test || exit

echo "✅ Directory created: $(pwd)"
echo ""

# Step 2: Initialize git
echo "🔧 Initializing git repository..."
git init
echo "✅ Git initialized"
echo ""

# Step 3: Create directory structure
echo "📂 Creating directory structure..."
mkdir -p data
mkdir -p results
echo "✅ Directory structure created"
echo ""

# Step 4: Create virtual environment
echo "🐍 Creating virtual environment with Python 3.11..."
python3.11 -m venv .venv

# Check if virtual environment was created successfully
if [ -d ".venv" ]; then
    echo "✅ Virtual environment created"
else
    echo "❌ Failed to create virtual environment"
    exit 1
fi
echo ""

# Step 5: Activate virtual environment
echo "⚡ Activating virtual environment..."
source .venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Step 6: Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip --quiet
echo "✅ pip upgraded"
echo ""

# Step 7: Install dependencies
echo "📦 Installing dependencies..."
pip install pandas numpy matplotlib seaborn yfinance --quiet

# Verify installations
if python -c "import pandas, numpy, matplotlib, seaborn, yfinance" 2>/dev/null; then
    echo "✅ All dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Step 8: Create requirements.txt
echo "📝 Creating requirements.txt..."
cat > requirements.txt << EOF
pandas>=2.0.0
numpy>=1.24.0
matplotlib>=3.7.0
seaborn>=0.12.0
yfinance>=0.2.0
EOF
echo "✅ requirements.txt created"
echo ""

# Step 9: Create README
echo "📝 Creating README.md..."
cat > README.md << 'EOF'
# Quant Strategy Test - Moving Average Optimization

## Overview
This repository contains optimized versions of a Moving Average crossover strategy, addressing critical failure modes identified in initial backtesting.

## Critical Problem Identified
**Original Strategy Performance:**
- Strategy: +50% ($10k → $15k)
- Buy & Hold: +850% ($10k → $95k)
- **Left $80,000 on the table**

**Primary Issue:** 8% take-profit cap caused strategy to exit winners too early, missing the entire 2020-2025 bull run.

## Optimization Strategies

### Optimization #1: "Let Winners Run" ⭐ 
**File:** `optimized_backtest_v1.py`

**Changes:**
- ❌ REMOVED: 8% take-profit cap
- ✅ ADDED: 15% trailing stop
- ✅ WIDENED: Stop-loss from 3% to 7%
- ✅ KEPT: 10/20 MA crossover

**Expected:** +300-400% over 10 years

### Optimization #2: "Trend Filter"
**File:** `optimized_backtest_v2.py` (Coming soon)

**Changes:**
- Keep 10/20 MA for entries
- Remove stops/take-profits
- Only exit on MA cross
- Add 50-day MA filter (only buy when price > 50 MA)

### Optimization #3: "Longer Timeframe"
**File:** `optimized_backtest_v3.py` (Coming soon)

**Changes:**
- Switch to 50/200 MA crossover
- Remove volume filter
- Remove stops/take-profits
- Only exit on MA cross

## Installation

```bash
# Clone repository
cd /Users/angadchoudhry/quant-playground/quant_strategy_test

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Run Optimization #1
```bash
python optimized_backtest_v1.py
```

### Compare All Strategies
```bash
python compare_strategies.py
```

## Repository Structure
```
quant_strategy_test/
├── .venv/                          # Virtual environment
├── data/                           # Downloaded stock data
├── results/                        # Output charts and CSVs
├── optimized_backtest_v1.py       # Optimization #1: Let Winners Run
├── optimized_backtest_v2.py       # Optimization #2: Trend Filter
├── optimized_backtest_v3.py       # Optimization #3: Longer Timeframe
├── compare_strategies.py          # Side-by-side comparison
├── requirements.txt               # Python dependencies
├── setup_repository.sh            # Setup script
└── README.md                      # This file
```

## Key Learnings Applied
1. **Let winners run** - Don't cap gains arbitrarily
2. **Trailing stops** > Fixed take-profits
3. **Wider stops** - Give trades room to breathe
4. **Test thoroughly** - 10 years minimum
5. **Compare always** - Strategy vs buy-and-hold

## Results
Results will be saved in:
- `optimization_v1_results.png` - Comprehensive visualization
- `optimization_v1_trades.csv` - Detailed trade log

## Author
Created: October 2025
Test Period: 2015-2025 (10 years)
Ticker: AAPL
EOF
echo "✅ README.md created"
echo ""

# Step 10: Create .gitignore
echo "📝 Creating .gitignore..."
cat > .gitignore << EOF
# Virtual Environment
.venv/
venv/
env/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# Data files
*.csv
*.xlsx
data/

# Results
results/
*.png
*.jpg

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Jupyter
.ipynb_checkpoints/
*.ipynb
EOF
echo "✅ .gitignore created"
echo ""

# Step 11: Initial git commit
echo "📝 Creating initial git commit..."
git add README.md requirements.txt .gitignore setup_repository.sh
git commit -m "Initial commit: Repository setup with optimization strategy framework"
echo "✅ Initial commit created"
echo ""

# Summary
echo "=========================================="
echo "✅ SETUP COMPLETE!"
echo "=========================================="
echo ""
echo "📍 Location: $(pwd)"
echo ""
echo "🎯 Next Steps:"
echo "   1. Copy optimized_backtest_v1.py to this directory"
echo "   2. Run: python optimized_backtest_v1.py"
echo "   3. Review results in optimization_v1_results.png"
echo ""
echo "💡 Quick Start:"
echo "   cd /Users/angadchoudhry/quant-playground/quant_strategy_test"
echo "   source .venv/bin/activate"
echo "   python optimized_backtest_v1.py"
echo ""
echo "=========================================="





