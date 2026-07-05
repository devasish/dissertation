#!/bin/bash
# One-command setup for the RLM dissertation project
set -e

echo "=============================================="
echo "RLM Dissertation — Setup"
echo "BITS Pilani WILP | Devasish Ghosh | 2024AA05609"
echo "=============================================="

# Check Python
python3 --version || { echo "Python 3 not found"; exit 1; }

# Activate venv if it exists, else create
VENV_DIR="venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create .env if not present
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo ""
    echo ">>> .env created. Add your GEMINI_API_KEY to .env before running."
fi

echo ""
echo "Setup complete. Next steps:"
echo "  1. Add your Gemini API key to .env"
echo "  2. Validate data: python experiments/generate_data.py"
echo "  3. Run quick test: python experiments/run_experiments.py --quick"
echo "  4. Launch demo:    streamlit run app/demo.py"
echo ""
