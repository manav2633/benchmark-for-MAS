"""
Runner for Loan Approval workflow.
"""

import json
import sys
import os
import argparse
from pathlib import Path
from adapters.mock_agent import MockAgent
from workflows.loan_approval.workflow import run_loan_approval_workflow


def main():
    parser = argparse.ArgumentParser(description="Run Loan Approval workflow")
    parser.add_argument("--fixture", default="workflows/loan_approval/fixtures/loan_ok.json",
                       help="Path to fixture JSON file")
    args = parser.parse_args()
    
    # Load fixture
    with open(args.fixture, "r") as f:
        input_obj = json.load(f)
    
    # Create agent and run workflow
    agent = MockAgent()
    result = run_loan_approval_workflow(agent, input_obj)
    
    # Save result
    os.makedirs("results", exist_ok=True)
    fixture_name = Path(args.fixture).stem
    output_path = f"results/loan_{fixture_name}.json"
    
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)
    
    print(f"Loan Approval workflow completed. Result saved to: {output_path}")
    print(f"Status: {result['status']}")
    return output_path


if __name__ == "__main__":
    main()

