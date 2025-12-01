"""
Experiment runner for executing benchmark experiments with REAL_MODE support.
"""

import json
import os
import argparse
import time
import uuid
import random
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from tqdm import tqdm
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Semaphore

# Load environment variables
load_dotenv("configs/.env")

# Import adapters
from adapters import get_adapter
from adapters.mock_agent import MockAgent
from adapters.utils import estimate_cost, estimate_tokens

# Import workflows
from workflows.po_approval.workflow import run_po_approval_workflow
from workflows.loan_approval.workflow import run_loan_approval_workflow
from workflows.onboarding.workflow import run_onboarding_workflow
from workflows.sc_exception.workflow import run_sc_exception_workflow
from workflows.it_incident.workflow import run_it_incident_workflow
from workflows.contract_review.workflow import run_contract_review_workflow


WORKFLOW_REGISTRY = {
    "po": (run_po_approval_workflow, "workflows/po_approval/fixtures/po_ok.json"),
    "loan": (run_loan_approval_workflow, "workflows/loan_approval/fixtures/loan_ok.json"),
    "onboarding": (run_onboarding_workflow, "workflows/onboarding/fixtures/onboarding_ok.json"),
    "sc": (run_sc_exception_workflow, "workflows/sc_exception/fixtures/sc_ok.json"),
    "it": (run_it_incident_workflow, "workflows/it_incident/fixtures/it_ok.json"),
    "contract": (run_contract_review_workflow, "workflows/contract_review/fixtures/contract_ok.json"),
}


def load_adapter_config() -> Dict[str, Any]:
    """Load adapter configuration."""
    config_path = Path("configs/adapters_config.json")
    if config_path.exists():
        with open(config_path, "r") as f:
            return json.load(f)
    return {}


def load_fixture(fixture_path: str) -> Dict[str, Any]:
    """Load a fixture JSON file."""
    with open(fixture_path, "r") as f:
        return json.load(f)


def estimate_trial_cost(
    framework: str,
    llm: str,
    scenario: str,
    adapter_config: Dict[str, Any],
    mode: str
) -> float:
    """Estimate cost for a single trial."""
    if mode.upper() == "MOCK":
        return 0.0
    
    # Get adapter config
    adapter_cfg = adapter_config.get(framework, {})
    cost_rates = adapter_cfg.get("cost_rates", {"default": 0.00002})
    
    # Estimate tokens based on scenario complexity
    # Rough estimates: simple scenarios ~500 tokens, complex ~2000 tokens
    scenario_complexity = {
        "po": 800,
        "loan": 1200,
        "onboarding": 1500,
        "sc": 1000,
        "it": 900,
        "contract": 1800
    }
    estimated_tokens = scenario_complexity.get(scenario, 1000)
    
    # Estimate cost
    model_key = f"{framework}_{llm}" if framework != "mock" else "default"
    cost = estimate_cost(estimated_tokens, model_key, cost_rates)
    
    return cost


def build_experiment_matrix(
    frameworks: List[str],
    llms: List[str],
    scenarios: List[str],
    repeats: int,
    seed: Optional[int] = None
) -> List[Tuple[str, str, str, int, str]]:
    """Build experiment matrix with UUID trial IDs."""
    if seed is not None:
        random.seed(seed)
    
    matrix = []
    for framework in frameworks:
        for llm in llms:
            for scenario in scenarios:
                for trial in range(repeats):
                    trial_id = str(uuid.uuid4())
                    matrix.append((framework, llm, scenario, trial, trial_id))
    return matrix


def check_real_mode_requirements(mode: str, frameworks: List[str]) -> List[str]:
    """Check if REAL mode requirements are met. Returns list of missing vars."""
    if mode.upper() != "REAL":
        return []
    
    missing = []
    required_map = {
        "langgraph": ["LANGGRAPH_TOKEN", "OPENAI_API_KEY"],
        "crewai": ["CREWAI_API_KEY", "OPENAI_API_KEY"],
    }
    
    for framework in frameworks:
        if framework in required_map:
            for var in required_map[framework]:
                if not os.getenv(var) and var not in missing:
                    missing.append(var)
    
    return missing


def run_experiment(
    framework: str,
    llm: str,
    scenario: str,
    trial: int,
    trial_id: str,
    mode: str,
    adapter_config: Dict[str, Any],
    seed: Optional[int] = None
) -> Dict[str, Any]:
    """Run a single experiment."""
    mock_mode = (mode.upper() != "REAL")
    
    # Set seed for reproducibility
    if seed is not None:
        random.seed(seed + trial)
    
    # Get workflow function and default fixture
    if scenario not in WORKFLOW_REGISTRY:
        raise ValueError(f"Unknown scenario: {scenario}")
    
    workflow_func, default_fixture = WORKFLOW_REGISTRY[scenario]
    
    # Load fixture
    input_obj = load_fixture(default_fixture)
    
    # Create adapter/agent
    if framework == "mock":
        agent = MockAgent(seed=seed)
        agent.start()
        result = workflow_func(agent, input_obj)
    else:
        # Get adapter config
        adapter_cfg = adapter_config.get(framework, {}).copy()
        
        # Override mock_mode based on CLI mode
        adapter_cfg["mock_mode"] = mock_mode
        
        # Set LLM in config if provided
        if llm != "mock":
            # For free LLM providers, use provider name as model if llm matches provider
            if framework in ["groq", "huggingface", "together", "gemini", "ollama"]:
                # If llm is the provider name, use default model from config
                if llm == framework:
                    # Keep default_llm from config
                    pass
                else:
                    adapter_cfg["default_llm"] = llm
            else:
                adapter_cfg["default_llm"] = llm
        
        # Get adapter
        adapter = get_adapter(framework, adapter_cfg, mock_mode=mock_mode)
        
        # Run workflow via adapter
        result = adapter.run_workflow(workflow_func, (input_obj,), run_id=trial_id)
    
    # Add experiment metadata
    result["experiment"] = {
        "framework": framework,
        "llm": llm,
        "scenario": scenario,
        "trial": trial,
        "trial_id": trial_id,
        "mode": mode,
        "seed": seed
    }
    
    return result


def save_result(result: Dict[str, Any], base_dir: str = "results") -> str:
    """Save experiment result to file."""
    exp = result.get("experiment", {})
    framework = exp.get("framework", "unknown")
    llm = exp.get("llm", "unknown")
    scenario = exp.get("scenario", "unknown")
    trial_id = exp.get("trial_id", str(uuid.uuid4()))
    
    # Create directory structure
    output_dir = Path(base_dir) / framework / llm / scenario
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save result with UUID filename
    output_path = output_dir / f"{trial_id}.json"
    
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)
    
    return str(output_path)


def extract_cost_from_result(result: Dict[str, Any]) -> float:
    """Extract cost from result (from token_usage or estimate)."""
    metrics = result.get("metrics", {})
    
    # Try to get actual cost from token_usage
    token_usage = metrics.get("token_usage", {})
    if "total_cost" in token_usage:
        return token_usage["total_cost"]
    
    # Fallback: estimate from messages
    messages = metrics.get("messages_exchanged", 0)
    tokens = messages * 30
    return tokens * 0.000005


def main():
    parser = argparse.ArgumentParser(
        description="Run benchmark experiments",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry-run (no execution)
  python runner/experiment_runner.py --frameworks langgraph,crewai --llms mock --scenarios po,loan --repeats 3 --mode MOCK --dry-run

  # Small real smoke run
  python runner/experiment_runner.py --frameworks langgraph --llms openai --scenarios po --repeats 1 --mode REAL --limit 1 --cost-cap 2.00

  # Full experiment matrix
  python runner/experiment_runner.py --frameworks all --llms mock --scenarios all --repeats 5 --mode MOCK
        """
    )
    parser.add_argument("--frameworks", default="all", 
                       help="Comma-separated frameworks or 'all' (default: all)")
    parser.add_argument("--llms", default="mock",
                       help="Comma-separated LLMs or 'mock' (default: mock)")
    parser.add_argument("--scenarios", default="all",
                       help="Comma-separated scenarios or 'all' (default: all)")
    parser.add_argument("--repeats", type=int, default=1,
                       help="Number of repeats per combination (default: 1)")
    parser.add_argument("--mode", default="MOCK", choices=["MOCK", "REAL"],
                       help="Execution mode (default: MOCK)")
    parser.add_argument("--limit", type=int, default=None,
                       help="Limit number of experiments to execute")
    parser.add_argument("--parallel", action="store_true",
                       help="Run experiments in parallel (default: False)")
    parser.add_argument("--max-workers", type=int, default=4,
                       help="Max parallel workers (default: 4)")
    parser.add_argument("--dry-run", action="store_true",
                       help="Print planned runs and estimated cost without executing")
    parser.add_argument("--cost-cap", type=float, default=None,
                       help="Abort if estimated cumulative cost exceeds this cap (USD)")
    parser.add_argument("--force", action="store_true",
                       help="Override cost cap checks (use with caution)")
    parser.add_argument("--seed", type=int, default=None,
                       help="Random seed for reproducibility")
    
    args = parser.parse_args()
    
    # Load adapter config
    adapter_config = load_adapter_config()
    
    # Parse frameworks
    if args.frameworks == "all":
        frameworks = list(adapter_config.keys()) + ["mock"]
    else:
        frameworks = [f.strip() for f in args.frameworks.split(",")]
    
    # Parse LLMs
    if args.llms == "all":
        llms = ["mock", "openai", "gemini", "claude"]
    else:
        llms = [l.strip() for l in args.llms.split(",")]
    
    # Parse scenarios
    if args.scenarios == "all":
        scenarios = list(WORKFLOW_REGISTRY.keys())
    else:
        scenarios = [s.strip() for s in args.scenarios.split(",")]
    
    # Check REAL mode requirements
    missing_vars = check_real_mode_requirements(args.mode, frameworks)
    if missing_vars:
        print(f"❌ ERROR: REAL_MODE requires environment variables: {', '.join(missing_vars)}")
        print(f"   Please set them in configs/.env. See configs/.env.example for template.")
        return 1
    
    # Build experiment matrix
    matrix = build_experiment_matrix(frameworks, llms, scenarios, args.repeats, args.seed)
    
    if args.limit:
        matrix = matrix[:args.limit]
    
    # Estimate total cost
    total_estimated_cost = 0.0
    for framework, llm, scenario, trial, trial_id in matrix:
        cost = estimate_trial_cost(framework, llm, scenario, adapter_config, args.mode)
        total_estimated_cost += cost
    
    # Print experiment summary
    print("=" * 70)
    print("EXPERIMENT RUNNER")
    print("=" * 70)
    print(f"Experiment Matrix: {len(matrix)} runs")
    print(f"  Frameworks: {frameworks}")
    print(f"  LLMs: {llms}")
    print(f"  Scenarios: {scenarios}")
    print(f"  Repeats: {args.repeats}")
    print(f"  Mode: {args.mode}")
    if args.seed is not None:
        print(f"  Seed: {args.seed}")
    print(f"  Estimated Total Cost: ${total_estimated_cost:.4f}")
    if args.cost_cap:
        print(f"  Cost Cap: ${args.cost_cap:.4f}")
        if total_estimated_cost > args.cost_cap and not args.force:
            print(f"  ⚠️  WARNING: Estimated cost exceeds cap!")
    print("=" * 70)
    
    if args.dry_run:
        print("\n🔍 DRY-RUN MODE: Planned experiments (first 20):")
        for i, (framework, llm, scenario, trial, trial_id) in enumerate(matrix[:20]):
            cost = estimate_trial_cost(framework, llm, scenario, adapter_config, args.mode)
            print(f"  {i+1:3d}. {framework:12s} / {llm:10s} / {scenario:12s} / trial_{trial:03d} [${cost:.6f}]")
        if len(matrix) > 20:
            print(f"  ... and {len(matrix) - 20} more")
        print(f"\n✅ Total estimated cost: ${total_estimated_cost:.4f}")
        if args.cost_cap and total_estimated_cost > args.cost_cap:
            print(f"⚠️  Estimated cost (${total_estimated_cost:.4f}) exceeds cap (${args.cost_cap:.4f})")
        return 0
    
    # Confirm REAL mode execution
    if args.mode.upper() == "REAL" and not args.force:
        print("\n⚠️  WARNING: REAL_MODE will make actual API calls and incur costs!")
        print(f"   Estimated cost: ${total_estimated_cost:.4f}")
        if args.cost_cap:
            print(f"   Cost cap: ${args.cost_cap:.4f}")
        response = input("   Continue? (yes/no): ").strip().lower()
        if response not in ["yes", "y"]:
            print("   Aborted by user.")
            return 1
    
    # Run experiments
    total_cost = 0.0
    results = []
    errors = []
    semaphore = Semaphore(args.max_workers) if args.parallel else None
    
    def run_single_experiment(item: Tuple[str, str, str, int, str]) -> Optional[Dict[str, Any]]:
        framework, llm, scenario, trial, trial_id = item
        
        if semaphore:
            semaphore.acquire()
        
        try:
            # Check cost cap before execution
            estimated_cost = estimate_trial_cost(framework, llm, scenario, adapter_config, args.mode)
            if args.cost_cap and not args.force:
                if total_cost + estimated_cost > args.cost_cap:
                    return {"skipped": True, "reason": "cost_cap", "trial_id": trial_id}
            
            result = run_experiment(
                framework, llm, scenario, trial, trial_id,
                args.mode, adapter_config, args.seed
            )
            
            # Extract actual cost
            cost = extract_cost_from_result(result)
            
            # Save result
            output_path = save_result(result)
            
            return {
                "success": True,
                "result": result,
                "output_path": output_path,
                "cost": cost,
                "trial_id": trial_id
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "trial_id": trial_id,
                "framework": framework,
                "llm": llm,
                "scenario": scenario,
                "trial": trial
            }
        finally:
            if semaphore:
                semaphore.release()
    
    print("\n🚀 Running experiments...")
    start_time = time.time()
    
    if args.parallel:
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {executor.submit(run_single_experiment, item): item for item in matrix}
            for future in tqdm(as_completed(futures), total=len(matrix), desc="Experiments"):
                outcome = future.result()
                if outcome:
                    if outcome.get("success"):
                        results.append(outcome["output_path"])
                        total_cost += outcome.get("cost", 0.0)
                    elif outcome.get("skipped"):
                        pass  # Skipped due to cost cap
                    else:
                        errors.append(outcome)
    else:
        for item in tqdm(matrix, desc="Experiments"):
            outcome = run_single_experiment(item)
            if outcome:
                if outcome.get("success"):
                    results.append(outcome["output_path"])
                    total_cost += outcome.get("cost", 0.0)
                elif outcome.get("skipped"):
                    print(f"  ⚠️  Skipped {item[0]}/{item[1]}/{item[2]}/trial_{item[3]}: cost cap")
                else:
                    errors.append(outcome)
    
    elapsed = time.time() - start_time
    
    # Print summary
    print("\n" + "=" * 70)
    print("EXPERIMENT SUMMARY")
    print("=" * 70)
    print(f"✅ Completed: {len(results)} experiments")
    print(f"❌ Errors: {len(errors)}")
    print(f"💰 Total Cost: ${total_cost:.4f}")
    print(f"⏱️  Elapsed Time: {elapsed:.2f}s")
    print(f"📁 Results saved to: results/")
    
    if errors:
        print(f"\n⚠️  Errors encountered:")
        for error in errors[:5]:  # Show first 5 errors
            print(f"  - {error.get('framework')}/{error.get('llm')}/{error.get('scenario')}/trial_{error.get('trial')}: {error.get('error')}")
        if len(errors) > 5:
            print(f"  ... and {len(errors) - 5} more errors")
    
    print("=" * 70)
    
    return 0 if len(errors) == 0 else 1


if __name__ == "__main__":
    exit(main())
