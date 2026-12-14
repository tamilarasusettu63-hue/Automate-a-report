# Automate a report

## What I did
Wrote a Python script (`generate_report.py`) that builds the same sales report every time I run it: it loads a CSV with pandas, cleans it (duplicates, blank and messy region names), summarises with `groupby` and `pivot_table`, draws charts with Matplotlib, and saves a finished HTML report with a bottom-line sentence, KPI cards, tables and a data cleaning log.

## Files
- `sales_raw.csv` messy sample data
- `generate_report.py` the script
- `output/sales_report.html` the report (open in a browser)
- `output/summary_region_category.csv` summary table
- `output/run-log.txt` what the script printed
- `run_report.bat` double-click to run on Windows
- `screenshots/` my screenshots of running it and the report

## How to run
`pip install -r requirements.txt` then `python generate_report.py` (or `python generate_report.py new_data.csv` for a new file).

## How to schedule it (every Monday 9 am)
- Windows: Task Scheduler > Create Basic Task > Weekly > Start a program > `run_report.bat`
- Mac/Linux: `0 9 * * 1 cd /path/to/folder && python generate_report.py` in `crontab -e`

## Choices I made
(explain in your own words: why a script instead of a notebook, why a cleaning log, why HTML as the output)

## One thing I would do differently
(write one thing in your own words)
