# Heat-Shift Roster

![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
![Tests 13/13 passing](https://img.shields.io/badge/tests-13%2F13_passing-brightgreen)
![Cost ₹0](https://img.shields.io/badge/cost-%E2%82%B90-brightgreen)

**One line:** Every morning, the construction site roster is rebuilt from real heat (WBGT) — heavy work in the cool hours, full daily wage protected, with a compliance log.

## Demo video

The demo video (in Sat's own voice) is not recorded yet — the link goes
here as soon as he records it.

## How to run

```bash
git clone https://github.com/satyampatelz/heat-shift-roster.git
cd heat-shift-roster
pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens at http://localhost:8501. On the first run it asks for an email — press Enter to skip. Use `python -m streamlit` — plain `streamlit` may not be found if the Scripts folder is not on PATH.

Default date is 29 May 2024 (the hottest day). Switch language (English / Hindi) at the top.

Run the tests with `python3 -m unittest discover -s tests` (13 tests).

## Sample site file

Upload one CSV with workers first, a blank line, then tasks
([`samples/1-sample-correct.csv`](samples/1-sample-correct.csv)):

| Name | Age | Work Type | Experience | Daily Wage | Heat Illness Before |
| --- | --- | --- | --- | --- | --- |
| Imran Ansari | 36 | heavy | experienced | 650 | no |
| Bhola Ram | 54 | heavy | experienced | 700 | yes |
| Chandan Kumar | 26 | light | new | 550 | no |

| Task Name | Work Type | Hours |
| --- | --- | --- |
| Concrete pouring | heavy | 4 |
| Plaster | light | 3 |

A file with only tasks (no workers) still parses the tasks and does not crash; the crew list simply stays empty.

More samples to try: [`samples/2-sample-excel.xlsx`](samples/2-sample-excel.xlsx) (Excel), [`samples/3-sample-alag-format.csv`](samples/3-sample-alag-format.csv) (columns in a different order), and [`samples/4-sample-bigger.csv`](samples/4-sample-bigger.csv) (12 workers, 8 tasks).

Daily Wage is in rupees per day — `650` means ₹650 for the full day.
Columns are read by name, so their order can change. Heat Illness
Before is only `yes` / `no` — a `yes` worker is always High risk and
never gets heavy afternoon work. Bad rows are shown with the reason,
not skipped silently — for example a row like
`Ramesh Kumar, , heavy, new, 600, no` is flagged
"age missing or not a number" instead of being dropped.

## What is real

- **Weather — REAL:** Patna, May–June 2024, 1,464 hourly rows ([`data/patna_weather_2024_may_june.csv`](data/patna_weather_2024_may_june.csv)). Max temp 42.6°C, max WBGT 35.22°C on 29 May 2024, 12:00. Source: Open-Meteo archive, Patna (25.6, 85.1).
- **WBGT formula — REAL:** WBGT = 0.7 × wet bulb + 0.2 × globe + 0.1 × air temp. Wet bulb uses the Stull formula, globe temp comes from solar radiation.
- **ML forecast — REAL:** LightGBM predicts next-day hourly WBGT, trained on real weather. **MAE = 0.72°C** (last 7 days test, June 2024). Not a fake score.
- **Roster optimiser — REAL:** PuLP (CBC solver). Heavy work only in cool slots (06–11, 16–20), 12–16 break, zero heavy work 11–12.
- **Risk score — RULE + ML:** Score from age + heavy/light work + new/experienced + WBGT. A RandomForest classifier is trained on rule-based labels — train accuracy is 1.0 because the labels come from rules (demo, stated honestly).

## What is demo

- **Site:** Patna Bypass Road Site-1 — demo name, not a real contractor site.
- **Workers:** 25 workers, names and ages are demo. No real health data (privacy).
- **Tasks:** 8 demo tasks. Roster and risk run on this demo data.

## What is in the app

1. WBGT graph — heat through the day, with 28 and 32 lines
2. Old vs new roster — side by side
3. Worker risk list — High / Medium / Low
4. Morning brief — Hindi + English
5. Compliance PDF download — Hindi first, English below (OSH Code log)

## Interview story

"I rebuilt a construction site roster around heat. I took WBGT from real Patna weather (1,464 rows), predicted tomorrow's heat with LightGBM (MAE 0.72°C), moved heavy work to cool hours with a PuLP optimiser, kept the full daily wage, and built an OSH Code compliance PDF. The demo is on the 29 May 2024 heatwave — WBGT was 35.22°C that day."

## Note

This is not medical advice. See a doctor if you feel unwell.
