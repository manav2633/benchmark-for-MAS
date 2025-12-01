"""
Smoke test script for adapters.
"""

import json
import os
import sys
from pathlib import Path
from adapters import get_adapter
from workflows.po_approval.workflow import run_po_approval_workflow


def main():
    """Run PO approval workflow with each adapter in mock mode."""
    print("Running adapter smoke tests...")
    
    # Load fixture
    fixture_path = "workflows/po_approval/fixtures/po_ok.json"
    with open(fixture_path, "r") as f:
        input_obj = json.load(f)
    
    adapters_to_test = ["langgraph", "crewai"]
    
    for adapter_name in adapters_to_test:
        print(f"\nTesting {adapter_name} adapter...")
        try:
            adapter = get_adapter(adapter_name, {}, mock_mode=True)
            result = adapter.run_workflow(run_po_approval_workflow, (input_obj,), run_id=f"{adapter_name}_po_ok")
            
            print(f"  Status: {result.get('status')}")
            print(f"  Scenario: {result.get('scenario')}")
            print(f"  Result saved to: results/adapters_test/{adapter_name}/{adapter_name}_po_ok.json")
            
        except Exception as e:
            print(f"  Error: {e}")
            continue
    
    print("\nAdapter smoke tests completed.")


if __name__ == "__main__":
    main()

