"""Loading, cleaning and feature preparation for hour.csv."""
import numpy as np
import pandas as pd

SEASONS = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}
WEATHER = {1: "Clear", 2: "Mist / cloudy", 3: "Rain / snow", 4: "Rain / snow"}


def load_data(path):
    df = pd.read_csv(path, parse_dates=["dteday"])

    # The Readme calls season 1 "spring", but its dates run from late
    # December to March, so the labels follow the dates.
    df["season_name"] = df["season"].map(SEASONS)

    # Category 4 has only 3 rows: too few to compare, so it joins category 3.
    df["weather"] = df["weathersit"].map(WEATHER)

    df["year"] = df["yr"].map({0: 2011, 1: 2012})
    df["day_type"] = np.where(
        df["workingday"] == 1, "Working day", "Weekend / holiday"
    )

    # Undo the normalisation described in the Readme.
    df["temp_c"] = df["temp"] * 41
    df["day_name"] = df["dteday"].dt.day_name()
    df["humidity"] = df["hum"] * 100

    # 0% humidity is a sensor or recording error: treat it as missing.
    df.loc[df["humidity"] == 0, "humidity"] = np.nan
    return df
