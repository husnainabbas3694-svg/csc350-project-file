# CSC350 Semester Project: Flight Delays, US December 2025

**Course:** CSC350 Programming for AI, BS Computer Science, 5th Semester (A)
**Instructor:** Muhammad Zeeshan Javed, Department of Computer Science, University of Narowal

## 1. Group members

| Name | Roll number | Part of the work |
|---|---|---|
| (name) | (roll no.) | (e.g. cleaning and Q1, Q2) |
| (name) | (roll no.) | (e.g. Q3, Q4 and charts) |
| (name) | (roll no.) | (e.g. Q5, README and slides) |

## 2. Dataset

- **Name:** US on-time flight summaries, December 2025 (`us_ontime_2025_12.csv`)
- **Link:** (add the download link you used, e.g. data.gov or the BTS site)
- **Rows:** 44,954 (raw). After cleaning: 44,954 (no duplicates found).
- **Columns:** 12 raw, 17 after cleaning.
- **What one row means:** one month of flights for one airline, one flight number, one origin and one destination. It is a **monthly summary**, not a single flight. This limits what we can say (see section 7).

## 3. Our 5 questions

1. Which airline is late by 30+ minutes most often, and does it also cancel most?
2. Which departure airports cancel the largest share of their flights?
3. Do busy routes have a smaller share of late flights than small routes?
4. Is the typical arrival delay (median) different from the average (mean), and why?
5. Are the busiest 10% of routes more punctual than the rest?

## 4. Findings (one sentence per question)

1. **Q1:** OH (25.2%), B6 (24.5%) and NK (23.5%) have the highest late share, while WN (14.2%) and UA (14.5%) are the least late; the airlines with the most late flights do not cancel the most (NK cancels 3.7% of flights, DL 2.7%, UA 0.4%).
2. **Q2:** Among airports with at least 1,000 departing flights, BUF (5.5%), LGA (4.8%) and JFK (4.0%) cancel the largest share of their flights.
3. **Q3:** Routes with 1 to 25 flights in the month are late about 21% of the time, while routes with 26 or more flights are late about 17%.
4. **Q4:** The average of the route averages is 16.1 minutes, but the median of the medians is -2.0 minutes, because a few very long delays pull the mean up; 66.5% of rows have a mean above their median.
5. **Q5:** The busiest 10% of routes are slightly **less** on time (71.6%) than the other routes (72.1%), so busy routes are not more punctual in this data.

## 5. Cleaning (what was wrong and how we fixed it)

| Problem | Count | What we did |
|---|---|---|
| Missing `arr_delay_mean` and `arr_delay_median` | 165 rows | Kept as empty. These rows had no arrived flight (all cancelled or diverted), so an average does not exist. |
| Counts that do not add up: `on_time + late_30 + cancelled + diverted` is not equal to `flights` | 24,664 rows | Not changed. We added a column `unaccounted_flights` so the gap is visible. The reason is not in the data (see section 7). |
| Text codes with spaces or lower case | 0 | Checked; we strip and upper-case codes anyway. |
| Month stored as text | all | Converted to a date. |
| Duplicate rows | 0 | Checked and removed if found. |
| Rate columns | - | Added on-time, late and cancelled percentages from the counts. |

Before and after: 44,954 rows before cleaning, 44,954 rows after (no row was dropped), 16 columns plus the `route` and `unaccounted_flights` columns.

## 6. Charts

| File | Type | Question |
|---|---|---|
| `charts/q1_late_by_airline.png` | Bar | Q1 |
| `charts/q2_cancel_by_airport.png` | Horizontal bar | Q2 |
| `charts/q3_late_by_route_size.png` | Line | Q3 |
| `charts/q4_delay_distribution.png` | Histogram | Q4 |
| `charts/q5_ontime_vs_route_size.png` | Scatter (log scale) | Q5 |

## 7. Honest limits of this data

- Rows are monthly summaries, so we cannot see single flights, times of day, or reasons for delay (weather, security, crew).
- Only one month (December 2025), so we cannot say whether delays are rising or falling over time.
- The counts do not add up to the number of flights for 24,664 rows. We do not know which category is missing (the most likely reason is delays of 15 to 29 minutes, but the data does not say so). Our answers use `late_30` as given.
- The mean of means in Q4 gives every route the same weight, so it is not a flight-weighted average.

## 8. How to run

```
pip install -r requirements.txt
python analysis.py
```

The script reads `data/raw.csv`, writes `data/clean.csv`, prints the answers, and saves the 5 charts in `charts/`. Requires Python 3.9 or newer.

## 9. Project structure

```
csc350-project-flightdelay/
  README.md
  requirements.txt
  analysis.py          # DataAnalyzer class: load, explore, clean, answer_q1..q5, charts
  DATA_NOTES.txt       # notes on the source data
  data/
    raw.csv            # source data, not changed
    clean.csv          # output of the cleaning step
    sample_5000.csv    # random sample of 5,000 rows (random_state=42)
  charts/              # 5 labelled PNG charts
```

## 10. Who did what

- (member 1): ...
- (member 2): ...
- (member 3): ...

Each member must have at least 3 commits of their own in this repository.
