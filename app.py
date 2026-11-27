from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from prep import load_data

SEASONS = ["Winter", "Spring", "Summer", "Fall"]
WEATHERS = ["Clear", "Mist / cloudy", "Rain / snow"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

st.set_page_config(page_title="Bike Sharing Demand", page_icon="🚲", layout="wide")


@st.cache_data
def get_data():
    return load_data(Path(__file__).parent / "data" / "hour.csv")


df = get_data()

st.title("🚲 When do people rent bikes?")
st.write("Hourly Capital Bikeshare rentals in Washington, D.C., 2011–2012.")

# ---------- Filters ----------
st.sidebar.header("Filters")


def pick(label, column, options):
    return df[column].isin(st.sidebar.multiselect(label, options, default=options))


dates = st.sidebar.date_input(
    "Date range",
    value=(df["dteday"].min().date(), df["dteday"].max().date()),
    min_value=df["dteday"].min().date(),
    max_value=df["dteday"].max().date(),
)
if len(dates) != 2:
    st.info("Choose an end date to continue.")
    st.stop()

hours = st.sidebar.slider("Hour of day", 0, 23, (0, 23))
mask = (
    df["dteday"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
    & df["hr"].between(*hours)
    & pick("Season", "season_name", SEASONS)
    & pick("Day type", "day_type", ["Working day", "Weekend / holiday"])
    & pick("Weather", "weather", WEATHERS)
)
data = df[mask]

if data.empty:
    st.warning("No data matches these filters. Widen your selection.")
    st.stop()

# ---------- KPIs ----------
total = data["cnt"].sum()
peak_hour = data.groupby("hr")["cnt"].mean().idxmax()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total rentals", f"{total:,.0f}")
k2.metric("Average rentals per hour", f"{data['cnt'].mean():,.0f}")
k3.metric("Busiest hour (average)", f"{peak_hour:02d}:00")
k4.metric("Registered users' share", f"{data['registered'].sum() / total:.1%}")
st.caption(f"Based on {len(data):,} hourly records. Charts and KPIs follow the filters.")


def show(fig, y_title="Average rentals per hour"):
    fig.update_layout(yaxis_title=y_title, legend_title_text="")
    st.plotly_chart(fig)


def mean_by(columns, values="cnt"):
    return data.groupby(columns, as_index=False)[values].mean()


# ---------- Questions ----------
st.header("1. What does a typical hour look like?")
show(px.histogram(data, x="cnt", nbins=50, labels={"cnt": "Rentals in one hour"}),
     "Number of hours")
st.caption(f"Median: {data['cnt'].median():,.0f}. Mean: {data['cnt'].mean():,.0f}.")

st.header("2. How did demand change over time?")
monthly = mean_by(["year", "mnth"])
monthly["year"] = monthly["year"].astype(str)
show(px.line(monthly, x="mnth", y="cnt", color="year", markers=True,
             labels={"mnth": "Month"}))
st.subheader("By season")
show(px.bar(mean_by("season_name"), x="season_name", y="cnt",
            category_orders={"season_name": SEASONS},
            labels={"season_name": "Season"}))

st.header("3. When during the day is demand highest?")
show(px.line(mean_by(["hr", "day_type"]), x="hr", y="cnt", color="day_type",
             markers=True, labels={"hr": "Hour of day"}))

st.header("4. How do casual and registered users differ?")
users = mean_by(["day_type", "hr"], ["casual", "registered"]).melt(
    id_vars=["day_type", "hr"], var_name="user_type", value_name="rentals"
)
show(px.bar(users, x="hr", y="rentals", color="user_type", facet_col="day_type",
            labels={"hr": "Hour of day"}))

st.header("5. Which numeric factors move with demand?")
names = {"temp_c": "Temperature", "humidity": "Humidity",
         "windspeed": "Wind speed", "hr": "Hour", "cnt": "Rentals"}
corr = data[list(names)].rename(columns=names).corr()
if corr["Rentals"].drop("Rentals").isna().all():
    st.info("There is not enough variation in this selection to measure correlation.")
else:
    st.plotly_chart(px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1,
                              color_continuous_scale="RdBu_r", aspect="auto"))
st.caption("Correlation shows straight-line association, not cause.")

st.header("6. How does weather relate to demand at each hour?")
day_choice = st.radio("Compare within", ["Working day", "Weekend / holiday"],
                      horizontal=True)
same_day = data[data["day_type"] == day_choice]
if same_day.empty:
    st.info("The current filters have no data for this day type.")
else:
    by_weather = same_day.groupby(["hr", "weather"], as_index=False)["cnt"].mean()
    show(px.line(by_weather, x="hr", y="cnt", color="weather", markers=True,
                 category_orders={"weather": WEATHERS},
                 labels={"hr": "Hour of day"}))
st.subheader("Temperature")
temps = data.assign(band=(data["temp_c"] // 5 * 5).astype(int))
temps = temps.groupby("band", as_index=False).agg(
    cnt=("cnt", "mean"), hours=("cnt", "size"))
show(px.bar(temps, x="band", y="cnt", hover_data=["hours"],
            labels={"band": "Temperature, °C (start of 5° band)"}))
st.caption("Bars based on few hours are less reliable.")

st.header("7. Which weekday and hour slots are busiest?")
week = data.pivot_table(index="day_name", columns="hr", values="cnt", aggfunc="mean")
week = week.reindex([d for d in DAYS if d in week.index])
st.plotly_chart(px.imshow(week, aspect="auto", color_continuous_scale="YlGnBu",
                          labels={"x": "Hour of day", "y": "", "color": "Average rentals"}))

# ---------- Conclusion ----------
st.header("Conclusion")
st.info("This conclusion describes the full 2011–2012 data and does not change with the filters.")
st.markdown("""
- **Demand grew.** Total rentals rose about **65%** from 2011 to 2012.
- **Typical hour:** the median is **142** rentals; peak hours go far higher.
- **Working days have two peaks**, around **08:00** and **17:00**, which fits commuting.
  On weekends and holidays, demand is highest from about **12:00 to 16:00**.
- **Registered users made about 81% of rentals.** Casual users are relatively
  more active on weekends and holidays.
- **Bad weather goes with fewer rentals.** Comparing the same hour and day type,
  rain or snow typically had about **half** the average rentals of clear weather.
- **Warmer hours are generally busier**, but the rise stops in the hottest conditions.
- **Busiest slot:** Tuesday at **17:00**, with about **544** rentals on average.

**What I recommend:** have bikes in place before the 07:00–09:00 and 16:00–19:00
working-day peaks, schedule maintenance between 00:00 and 05:00, and test weekend
midday offers aimed at casual users.

**Limits:** two years from one city. These are associations, not proof of cause.
The data has no station information, so it cannot show *where* bikes are needed.
It counts rentals, so demand that went unmet is not visible.
""")

with st.expander("About the data and cleaning"):
    st.markdown("""
- 17,379 hourly rows. 165 hours in the two years have no row; they were not filled in.
- Season labels follow the dates and the UCI page (1 = winter), not the Readme.
- The 3 rows of the most severe weather category are grouped with rain / snow.
- 22 readings of 0% humidity are treated as missing.
- °C = temp × 41, as in the dataset Readme. The UCI page gives a different
  formula, so treat exact temperatures with caution.
- Source: Fanaee-T, H. and Gama, J. (2013), *Event labeling combining ensemble
  detectors and background knowledge*, Progress in Artificial Intelligence.
  doi:10.1007/s13748-013-0040-3. Original data: Capital Bikeshare.
""")
    st.download_button("Download filtered data (CSV)",
                       data.to_csv(index=False), "filtered_bike_data.csv", "text/csv")
