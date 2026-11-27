# Bike Sharing Demand App

A Streamlit app showing when people rent bikes in Washington, D.C. (2011–2012),
using the hourly data (`hour.csv`).

**Live app:** [https://bike-sharing-a.streamlit.app/](https://bike-sharing-a.streamlit.app/)

## What the app shows
Seven questions: the typical hour, change over time, daily pattern, casual vs
registered users, correlations, weather, and the busiest weekday-hour slots.

It also has filters (date, hour, season, day type, weather), four KPIs, a written
conclusion and a download of the filtered data.

## Project files
| Path | Content |
|---|---|
| `app.py` | Streamlit app (final communication) |
| `prep.py` | loading and cleaning |
| `notebooks/bike_sharing_eda.ipynb` | full 10-stage analysis |
| `figures/bike_dashboard.png` | one-page summary |
| `data/hour.csv` | data |

## Run it
```bash
uv sync
uv run streamlit run app.py
```
