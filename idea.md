Problem: Nurses working night, weekend, and holiday shifts earn shift differentials on top of base pay, but calculating total earnings requires manually summing differential rates across mixed shifts; one nurse working a Fri night 7p-7a shift with a 15% night differential plus weekend differential often mis-adds by hand on paper or a phone calculator, causing underpaid or misreported wages on their pay stub.

Who: Hospital and clinic nurses paid hourly with shift-differential premiums who track their own shift logs.

Today: They write shift times in a notebook and compute differentials with phone calculators or spreadsheets by hand, which is slow, error-prone, and produces no auditable record for pay disputes.

Alternatives: 1) Generic spreadsheet templates require building formulas yourself and don't store shift history. 2) Payroll apps like Gusto calculate for employers but don't let a nurse model their own differential pay from personal shift logs.

Why this wins: A local-first Python CLI stores shift logs in JSON, computes night/weekend/holiday differentials automatically, exports CSV for payroll records, needs no account or API keys, and includes tested rate math.

VERDICT: BUILD
