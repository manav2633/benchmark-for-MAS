# Supply Chain Exception Workflow

Supply chain exception handling workflow that detects delays, damage, or unavailable suppliers, negotiates expedite options, finds alternate suppliers, and handles disruptions.

## Usage

```bash
python workflows/sc_exception/runner.py --fixture workflows/sc_exception/fixtures/sc_ok.json
```

## Fixtures

- `sc_ok.json` - Nominal case (resolved with expedite and alternates)
- `sc_escalated.json` - No expedite or alternates (escalated)
- `sc_resolved.json` - Resolved with alternates

## Expected Outcomes

- Resolved: Expedite possible OR alternate suppliers available
- Escalated: No expedite and no alternates

