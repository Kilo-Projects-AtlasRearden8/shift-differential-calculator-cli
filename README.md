# Shift Differential Pay Calculator

A friendly, local-first Python CLI that helps nurses figure out night,
weekend, and holiday shift-differential pay from their own shift logs.

No accounts, no API keys, no network access. Your shift logs stay on your
machine in a simple JSON file, and you can export a CSV whenever you need it
for payroll or your own records.

Built and maintained by **Asdale Dynamics, LLC** (Indiana) — beginner-friendly,
practical tools you can trust.

## Who this is for

Hourly nurses who earn shift differentials (nights, weekends, holidays) and
want to check their pay without juggling phone calculators, paper notebooks,
or messy spreadsheets. If you've ever added up a Friday-night-to-Saturday-morning
shift by hand and wondered whether you missed a premium, this tool is for you.

## Usage

Run with Python 3. Nothing to install:

```bash
python3 shift_diff.py init-config
```

That creates `shift_diff_config.json` with default rates. Open it and change the
values to match your employer's premiums, and add your holiday dates.

Record a shift:

```bash
python3 shift_diff.py add --date 2026-11-03 --start 19:00 --end 07:00 --rate 35.00 --notes "ICU night shift"
```

Record another:

```bash
python3 shift_diff.py add --date 2026-11-07 --start 07:00 --end 15:00 --rate 35.00 --notes "Weekend day shift"
```

List your shifts:

```bash
python3 shift_diff.py list
```

Compute what you're owed:

```bash
python3 shift_diff.py compute
python3 shift_diff.py compute --from 2026-11-01 --to 2026-11-30
```

Export to CSV:

```bash
python3 shift_diff.py export --output november_pay.csv
python3 shift_diff.py export --output november_pay.csv --from 2026-11-01 --to 2026-11-30
```

Open the CSV in any spreadsheet app to review or attach to your timesheet.

## Worked example

You work a Friday night shift, 7 p.m. to 7 a.m., at $40/hour, and Christmas
(Dec 25) is on your holiday list:

```bash
python3 shift_diff.py add --date 2026-12-25 --start 19:00 --end 07:00 --rate 40.00 --notes "Christmas night"
python3 shift_diff.py compute
```

That's 12 hours total:
* Base pay: 12 × $40 = $480.00
* Night differential (15%): 12 × $40 × 0.15 = $72.00
* Holiday differential (20%): 5 hours on Friday × $40 × 0.20 = $40.00
* Weekend differential (10%): 7 hours on Saturday × $40 × 0.10 = $28.00

Total: **$620.00**

Night, weekend, and holiday premiums stack when they apply to the same hours.
If you'd rather they don't stack at your workplace, adjust the rates in your
config file.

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

* `night_start` / `night_end` — your night-shift window (crosses midnight fine).
* `night_rate` / `weekend_rate` / `holiday_rate` — premium as a decimal (0.15 = 15%).
* `holidays` — dates that pay the holiday premium, as `YYYY-MM-DD` strings.

Use a different storage or config file:

```bash
python3 shift_diff.py --storage my_shifts.json --config my_config.json compute
```

## Tests

Rate math is covered by automated tests. Run them offline:

```bash
python3 -m unittest discover tests
```

## Troubleshooting

* **"Invalid date" / "Invalid time" / "Invalid rate"** — Use `YYYY-MM-DD` for
  dates, `HH:MM` for times, and a positive number for the rate.
* **Shift saved on the wrong day** — Shifts that cross midnight are stored under
  the start date and their hours are split across days when computing pay.
* **No shifts show up** — Make sure you're using the same `--storage` file you
  added shifts to (default is `shifts.json`).

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Created by Asdale Dynamics, LLC — beginner-friendly AI education, books, and
practical tools. Dylan Asdale is a registered nurse turned AI author and
founder of Asdale Dynamics, LLC (Indiana, formed Oct 2026).
