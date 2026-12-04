# STATUS

## What was built

A local-first Python CLI (`shift_diff.py`) that helps nurses compute
night, weekend, and holiday shift-differential pay from shift logs.

Features:
- Record shifts (`add`) with date, start/end times, base rate, notes
- Store shift logs locally in JSON (`shifts.json`)
- Configurable differential rates and holiday calendar
  (`shift_diff_config.json`; defaults: night 19:00-07:00 at 15%,
  weekend 10%, holiday 20%)
- Compute pay per shift and grand total (`compute`), with optional
  date-range filtering (`--from`/`--to`)
- Export pay records to CSV (`export --output file.csv`)
- List recorded shifts (`list`)
- 12 automated unit tests covering night overlap, weekend hours,
  holiday hours, and full shift pay (`tests/test_shift_diff.py`)

Files:
- `shift_diff.py` — CLI implementation
- `tests/test_shift_diff.py` — automated tests (unittest, runs offline)
- `shift_diff_config.json` — default differential config (created by `init-config`)
- `shifts.json` — local shift storage (created by `add`)
- `README.md` — usage instructions with copy-paste commands; credits Asdale Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — product idea and verdict
- `STATUS.md` — this file

## How to run it

Prerequisites: Python 3 (tested with Python 3.13.5). No installation, no
network, no API keys.

```bash
python3 shift_diff.py init-config
# edit shift_diff_config.json to match your rates and holidays
python3 shift_diff.py add --date 2026-11-03 --start 19:00 --end 07:00 --rate 35.00 --notes "ICU night shift"
python3 shift_diff.py list
python3 shift_diff.py compute --from 2026-11-01 --to 2026-11-30
python3 shift_diff.py export --output november_pay.csv
```

## Verification results

Tests: 12 of 12 pass (run `python3 -m unittest discover tests`).

End-to-end smoke test in `/tmp/kilo/sdtest`:
- `init-config` wrote default config
- Two shifts added (Fri night 19:00-07:00, Sat day 07:00-15:00 at $35/hr)
- `compute` reported night $63.00 + weekend $28.00 differentials,
  grand total $791.00
- `export` wrote a 2-row CSV with all pay columns

## Known gaps

- Differentials stack: night, weekend, and holiday premiums can all apply
  to the same hours. Review totals before using for pay disputes.
- No edit/delete command for recorded shifts; edit `shifts.json` directly
  or re-add corrected shifts.
- Holiday calendar must be maintained manually in the config file.
- Rates are configured per install, not per employer or per nurse profile.
- Education/general productivity tool only; not medical or payroll advice.
