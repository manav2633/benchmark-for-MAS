# Onboarding Workflow

Employee onboarding workflow that coordinates parallel IT setup, Facilities setup, background check, and equipment ordering.

## Usage

```bash
python workflows/onboarding/runner.py --fixture workflows/onboarding/fixtures/onboarding_ok.json
```

## Fixtures

- `onboarding_ok.json` - Nominal case (completed)
- `onboarding_failed.json` - Background check failed
- `onboarding_escalated.json` - Different equipment needs

## Expected Outcomes

- Completed: Background clear, all steps completed
- Failed: Background check failed

