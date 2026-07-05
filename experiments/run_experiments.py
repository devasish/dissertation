"""
Full benchmark experiment runner.
Runs all three systems on the 20-question benchmark and saves results.

Usage:
    # Run all 20 questions
    python experiments/run_experiments.py

    # Run a subset (for quick testing)
    python experiments/run_experiments.py --subset Q01 Q06 Q11 Q16

    # Run single-question quick test
    python experiments/run_experiments.py --quick
"""

import sys
sys.path.insert(0, ".")

import argparse
import json

from src.evaluation.runner import run_all
from src.config import GEMINI_API_KEY


def main():
    parser = argparse.ArgumentParser(description="Run RLM dissertation benchmark")
    parser.add_argument("--subset", nargs="+", help="Question IDs to run (e.g., Q01 Q06)")
    parser.add_argument("--quick", action="store_true", help="Quick test: run Q01 + Q06 + Q11 + Q16")
    parser.add_argument("--system", choices=["baseline", "rlm", "harness", "all"], default="all")
    args = parser.parse_args()

    if not GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    question_ids = None
    if args.quick:
        question_ids = ["Q01", "Q06", "Q11", "Q16"]
        print(f"Quick mode: running {question_ids}")
    elif args.subset:
        question_ids = args.subset
        print(f"Subset mode: running {question_ids}")

    results = run_all(question_ids=question_ids, verbose=True)
    print("\nExperiment complete.")


if __name__ == "__main__":
    main()
