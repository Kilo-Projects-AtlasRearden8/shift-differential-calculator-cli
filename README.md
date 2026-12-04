# Shift Differential Pay Calculator

A local-first Python CLI that helps nurses compute night, weekend, and holiday
shift-differential pay from shift logs. Shift logs are stored locally in JSON.
Export pay records to CSV for your payroll or personal records.

No accounts, no API keys, no network access. Your data stays on your machine.

Built and maintained by **Asdale Dynamics, LLC** (Indiana). Practical,
beginner-friendly tools you can trust.

## Usage

Run with Python 3. No installation required:

```bash
python3 shift_diff.py init-config
```

Create a default `shift_diff_config.json` with your differential rates:

```bash
python3 shift_diff.py init-config
```

Edit `shift_diff_config.json` to match your employer's premiums (night,
weekend, and holiday rates, plus your holiday calendar).

Record a shift:

```bash
python3 shift_diff.py add --date 2026-11-03 --start 19:00 --end 07:00 --rate 35.00 --notes "ICU night shift"
```

Add another:

```bash
python3 shift_diff.py add --date 2026-11-07 --start 07:00 --end 15:00 --rate 35.00 --notes "Weekend day shift"
```

List your recorded shifts:

```bash
python3 shift_diff.py list
```

Compute pay for all shifts (or a date range):

```bash
python3 shift_diff.py compute
python3 shift_diff.py compute --from 2026-11-01 --to 2026-11-30
```

Export pay records to CSV:

```bash
python3 shift_diff.py export --output november_pay.csv
python3 shift_diff.py export --output november_pay.csv --from 2026-11-01 --to 2026-11-30
```

Open the CSV in any spreadsheet app to review or submit with your timesheet.

## How it works

Each shift you add is appended to `shifts.json` (local JSON storage). When you
run `compute` or `export`, the tool reads your config, figures out:

* **Night hours** — time worked inside your night window (default 19:00–07:00), including shifts that cross midnight.
* **Weekend hours** — time worked on Saturdays and Sundays.
* **Holiday hours** — time worked on dates in your holiday list.

Differential pay is calculated as `hours × base rate × rate` for each category
and added to your base pay. Totals are rounded to the cent.

## Configuration

Default `shift_diff_config.json`:

```json
{
  "night_start": "19:00",
  "night_end": "07:00",
  "night_rate": 0.15,
  "weekend_rate": 0.10,
  "holiday_rate": 0.20,
  "holidays": ["2026-12-25"]
}
```

Use a different storage file with `--storage` and a different config file with
`--config`:

```bash
python3 shift_diff.py --storage my_shifts.json --config my_config.json compute
```

## Tests

Rate math is covered by automated tests in `tests/`. Run them offline:

```bash
python3 -m unittest discover tests
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Created by Asdale Dynamics, LLC — beginner-friendly AI education, books, and
practical tools. Dylan Asdale is a registered nurse turned AI author and
founder of Asdale Dynamics, LLC (Indiana, formed Oct 2026).
