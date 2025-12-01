# Loan Approval Workflow

Loan application approval workflow that validates documents, checks credit score, asks clarifying questions, and escalates to manual review when needed.

## Usage

```bash
python workflows/loan_approval/runner.py --fixture workflows/loan_approval/fixtures/loan_ok.json
```

## Fixtures

- `loan_ok.json` - Nominal case (approved, high credit score)
- `loan_rejected.json` - Low credit score (rejected)
- `loan_escalated.json` - Incomplete documents or medium credit score (escalated)

## Expected Outcomes

- Approved: Documents complete, credit score >= 700
- Rejected: Credit score < 600
- Escalated: Documents incomplete OR 600 <= credit score < 700

