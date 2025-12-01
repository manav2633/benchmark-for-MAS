# IT Incident Workflow

IT incident management workflow that classifies severity, triages tickets, performs automated remediation, escalates to on-call when needed, and handles rollbacks.

## Usage

```bash
python workflows/it_incident/runner.py --fixture workflows/it_incident/fixtures/it_ok.json
```

## Fixtures

- `it_ok.json` - Nominal case (auto-remediated, resolved)
- `it_escalated.json` - Requires on-call (escalated)
- `it_resolved.json` - Low severity, auto-remediated

## Expected Outcomes

- Resolved: Auto-remediable and no on-call needed
- Escalated: Requires on-call

