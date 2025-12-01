# Contract Review Workflow

Contract review workflow that detects missing fields, finds risky clauses, generates redlines, tracks versions, and coordinates multi-role approvals.

## Usage

```bash
python workflows/contract_review/runner.py --fixture workflows/contract_review/fixtures/contract_ok.json
```

## Fixtures

- `contract_ok.json` - Nominal case (approved, no issues)
- `contract_needs_revision.json` - Missing fields and risky clauses (needs revision)
- `contract_approved.json` - Clean contract, approved

## Expected Outcomes

- Approved: No missing fields, no risky clauses
- Needs Revision: Missing fields OR risky clauses detected

