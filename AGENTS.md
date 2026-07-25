# Codex Harness

Use the installed `run-harness-loop` skill for multi-file features, architecture, automation, migrations, and deployments.

## Project outcome

Keep ABC analysis numerically correct, reproducible, and safe for customer-facing retail decisions.

## Required verification

Run before claiming completion:

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
git diff --check
```

For customer-delivery changes, also generate a workbook with `run_delivery.py` and verify the required sheets.

## Guardrails

- Preserve user changes unrelated to the task.
- Do not publish invented ROI, profit, inventory, or space-saving claims.
- Distinguish sales amount, quantity, profit, and inventory metrics.
- Do not recommend blanket discontinuation from ABC grade alone.
- Record L3 outcomes and evaluations under `.harness/`.
