# PO Approval Workflow

Purchase Order approval workflow that validates budget, checks vendor blacklist, requests manager approval, and finalizes procurement.

## Usage

```bash
python workflows/po_approval/runner.py --fixture workflows/po_approval/fixtures/po_ok.json
```

## Fixtures

- `po_ok.json` - Nominal case (approved)
- `po_rejected.json` - Budget exceeded (rejected)
- `po_blacklisted.json` - Blacklisted vendor (rejected)

## Expected Outcomes

- Approved: Budget available, vendor not blacklisted
- Rejected: Budget exceeded OR vendor blacklisted

