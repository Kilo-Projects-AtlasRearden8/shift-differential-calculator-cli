# STATUS

## What was built

A friendly, local-first Python CLI (`shift_diff.py`) that helps nurses compute
night, weekend, and holiday shift-differential pay from their own shift logs.

Features:
- Record shifts (`add`) with date, start/end times, base rate, notes
  — includes input validation with friendly error messages
- Store shift logs locally in JSON (`shifts.json`)
- Configurable differential rates and holiday calendar
  (`shift_diff_config.json`; defaults: night 19:00-07:00 at 15%,
  weekend 10%, holiday 20%, plus Christmas 2026 as a sample holiday)
- Compute pay per shift and grand total (`compute`), with optional
  date-range filtering (`--from`/`--to`)
- Export pay records to CSV (`export --output file.csv`)
- List recorded shifts (`list`)
- Initialize a default config (`init-config`)
- 17 automated unit tests covering night overlap, weekend hours,
  holiday hours, full shift pay, and input validation
  (`tests/test_shift_diff.py`; runs offline)

Files:
- `shift_diff.py` — CLI implementation
- `tests/test_shift_diff.py` — automated tests (unittest, runs offline)
- `shift_diff_config.json` — default differential config (created by `init-config`)
- `shifts.json` — local shift storage (created by `add`)
- `README.md` — usage instructions with copy-paste commands, worked example,
  troubleshooting; credits Asdale Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — product idea and verdict
- `STATUS.md` — this file
- `.gitignore` — excludes local data and Python caches

## How to run it

Prerequisites: Python 3 (tested with Python 3.13.5). No installation, no
network, no API keys, no secrets.

```bash
python3 shift_diff.py init-config
# edit shift_diff_config.json to match your rates and holidays
python3 shift_diff.py add --date 2026-11-03 --start 19:00 --end 07:00 --rate 35.00 --notes "ICU night shift"
python3 shift_diff.py list
python3 shift_diff.py compute --from 2026-11-01 --to 2026-11-30
python3 shift_diff.py export --output november_pay.csv
```

## Verification results

Tests: 17 of 17 pass (`python3 -m unittest discover tests`).

End-to-end smoke test in `/tmp/kilo/sdtest`:
- `init-config` wrote default config including sample holiday 2026-12-25
- Christmas night shift (2026-12-25 19:00-07:00 at $40/hr) computed:
  base $480.00 + night $72.00 + weekend $28.00 + holiday $40.00 = $620.00
- `export` wrote a CSV with all pay columns
- Invalid input (`--date bad-date`) rejected with a friendly message and exit code 1

## Known gaps

- Differentials stack: night, weekend, and holiday premiums can all apply
  to the same hours (documented in README). Review totals before using for
  pay disputes.
- No edit/delete command for recorded shifts; edit `shifts.json` directly
  or re-add corrected shifts.
- Holiday calendar must be maintained manually in the config file.
- Rates are configured per install, not per employer or per nurse profile.
- Education/general productivity tool only; not medical or payroll advice.
