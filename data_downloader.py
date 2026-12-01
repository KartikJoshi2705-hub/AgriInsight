"""
Authentic Dataset Downloader for AgriInsight.

Downloads verified historical crop yield and production data from FAOSTAT
(via Our World in Data's open FAOSTAT repository) and meteorological data
from the NASA POWER Agroclimatology API (https://power.larc.nasa.gov/).

Every record saved by this script is a real, unmodified observation or
exact arithmetic unit conversion (e.g., mm/day to monthly/annual mm).
No synthetic, interpolated, or fabricated values are generated.
"""

from pathlib import Path
import calendar
import requests
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Representative agricultural belt coordinates (Latitude, Longitude, Macro-Region, ISO3)
# NASA POWER uses a 0.5 x 0.625 degree grid; these coordinates sample major agricultural zones.
AGRICULTURAL_LOCATIONS = {
    "India": {
        "iso": "IND",
        "region": "South Asia",
        "lat": 26.85,
        "lon": 80.95,
        "zone": "Indo-Gangetic Plain (Lucknow/UP belt)",
    },
    "China": {
        "iso": "CHN",
        "region": "East Asia",
        "lat": 34.75,
        "lon": 113.65,
        "zone": "North China Plain (Zhengzhou/Henan belt)",
    },
    "United States": {
        "iso": "USA",
        "region": "North America",
        "lat": 41.88,
        "lon": -93.10,
        "zone": "US Corn Belt (Iowa)",
    },
    "Brazil": {
        "iso": "BRA",
        "region": "South America",
        "lat": -12.64,
        "lon": -55.42,
        "zone": "Mato Grosso Soy/Maize Belt",
    },
    "France": {
        "iso": "FRA",
        "region": "Europe",
        "lat": 48.44,
        "lon": 1.49,
        "zone": "Beauce Plain (Paris Basin)",
    },
    "Germany": {
        "iso": "DEU",
        "region": "Europe",
        "lat": 51.96,
        "lon": 10.55,
        "zone": "Lower Saxony / Central Plains",
    },
    "Australia": {
        "iso": "AUS",
        "region": "Oceania",
        "lat": -34.18,
        "lon": 142.16,
        "zone": "Murray-Darling Basin",
    },
    "Canada": {
        "iso": "CAN",
        "region": "North America",
        "lat": 50.45,
        "lon": -104.62,
        "zone": "Saskatchewan Prairies",
    },
    "Indonesia": {
        "iso": "IDN",
        "region": "Southeast Asia",
        "lat": -7.25,
        "lon": 110.40,
        "zone": "Central Java Rice Belt",
    },
    "Pakistan": {
        "iso": "PAK",
        "region": "South Asia",
        "lat": 30.81,
        "lon": 73.45,
        "zone": "Punjab Indus Basin",
    },
    "Bangladesh": {
        "iso": "BGD",
        "region": "South Asia",
        "lat": 23.81,
        "lon": 90.41,
        "zone": "Bengal Delta",
    },
    "Argentina": {
        "iso": "ARG",
        "region": "South America",
        "lat": -33.68,
        "lon": -60.45,
        "zone": "Humid Pampas",
    },
    "Mexico": {
        "iso": "MEX",
        "region": "North America",
        "lat": 20.67,
        "lon": -101.35,
        "zone": "Bajio Agricultural Region",
    },
    "Nigeria": {
        "iso": "NGA",
        "region": "Sub-Saharan Africa",
        "lat": 11.99,
        "lon": 8.52,
        "zone": "Northern Savanna (Kano belt)",
    },
    "Ethiopia": {
        "iso": "ETH",
        "region": "Sub-Saharan Africa",
        "lat": 8.55,
        "lon": 39.27,
        "zone": "Central Rift / Oromia Highlands",
    },
}

OWID_YIELD_URL = (
    "https://ourworldindata.org/grapher/key-crop-yields.csv"
    "?v=1&csvType=full&useColumnShortNames=true"
)

OWID_PRODUCTION_URLS = {
    "Wheat": (
        "https://ourworldindata.org/grapher/wheat-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "wheat__00000015__production__005510__tonnes",
    ),
    "Rice": (
        "https://ourworldindata.org/grapher/rice-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "rice__00000027__production__005510__tonnes",
    ),
    "Maize": (
        "https://ourworldindata.org/grapher/maize-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "maize__00000056__production__005510__tonnes",
    ),
    "Soybeans": (
        "https://ourworldindata.org/grapher/soybean-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "soybeans__00000236__production__005510__tonnes",
    ),
    "Potatoes": (
        "https://ourworldindata.org/grapher/potato-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "potatoes__00000116__production__005510__tonnes",
    ),
    "Barley": (
        "https://ourworldindata.org/grapher/barley-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "barley__00000044__production__005510__tonnes",
    ),
    "Cassava": (
        "https://ourworldindata.org/grapher/cassava-production.csv"
        "?v=1&csvType=full&useColumnShortNames=true",
        "cassava__00000125__production__005510__tonnes",
    ),
}

YIELD_COLUMN_MAP = {
    "Wheat": "wheat__00000015__yield__005412__tonnes_per_hectare",
    "Rice": "rice__00000027__yield__005412__tonnes_per_hectare",
    "Maize": "maize__00000056__yield__005412__tonnes_per_hectare",
    "Soybeans": "soybeans__00000236__yield__005412__tonnes_per_hectare",
    "Potatoes": "potatoes__00000116__yield__005412__tonnes_per_hectare",
    "Barley": "barley__00000044__yield__005412__tonnes_per_hectare",
    "Cassava": "cassava__00000125__yield__005412__tonnes_per_hectare",
}


def get_meteorological_season(month: int) -> str:
    """
    Map a calendar month number (1-12) to a standard meteorological quarter.

    Args:
        month: Integer month from 1 (January) to 12 (December).

    Returns:
        Season label string.
    """
    if month in (12, 1, 2):
        return "Dec-Feb (DJF)"
    if month in (3, 4, 5):
        return "Mar-May (MAM)"
    if month in (6, 7, 8):
        return "Jun-Aug (JJA)"
    return "Sep-Nov (SON)"


def fetch_nasa_power_monthly(
    country: str,
    lat: float,
    lon: float,
    start_year: int = 2000,
    end_year: int = 2023,
) -> pd.DataFrame:
    """
    Fetch real monthly agroclimatological observations from NASA POWER API.

    Args:
        country: Country name matching AGRICULTURAL_LOCATIONS.
        lat: Latitude of representative agricultural zone.
        lon: Longitude of representative agricultural zone.
        start_year: First year to query.
        end_year: Last year to query.

    Returns:
        DataFrame with monthly Temperature (C), Max/Min Temp (C),
        Precipitation (mm), and Relative Humidity (%).
    """
    url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
    params = {
        "parameters": "T2M,T2M_MAX,T2M_MIN,PRECTOTCORR,RH2M",
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": start_year,
        "end": end_year,
        "format": "JSON",
    }
    response = requests.get(url, params=params, timeout=45)
    response.raise_for_status()
    payload = response.json()

    param_data = payload["properties"]["parameter"]
    t2m = param_data.get("T2M", {})
    t2m_max = param_data.get("T2M_MAX", {})
    t2m_min = param_data.get("T2M_MIN", {})
    precip = param_data.get("PRECTOTCORR", {})
    rh2m = param_data.get("RH2M", {})

    rows = []
    meta = AGRICULTURAL_LOCATIONS[country]

    for ym_key, temp_val in t2m.items():
        if len(ym_key) != 6:
            continue
        year = int(ym_key[:4])
        month = int(ym_key[4:6])
        # NASA POWER includes month 13 as the annual summary key; skip it here
        if month < 1 or month > 12:
            continue

        days_in_month = calendar.monthrange(year, month)[1]
        precip_rate = precip.get(ym_key, -999.0)
        rh_val = rh2m.get(ym_key, -999.0)
        tmax_val = t2m_max.get(ym_key, -999.0)
        tmin_val = t2m_min.get(ym_key, -999.0)

        # NASA POWER uses -999.0 as its missing-value sentinel
        clean_temp = None if temp_val == -999.0 else float(temp_val)
        clean_tmax = None if tmax_val == -999.0 else float(tmax_val)
        clean_tmin = None if tmin_val == -999.0 else float(tmin_val)
        clean_rh = None if rh_val == -999.0 else float(rh_val)
        clean_rain = (
            None
            if precip_rate == -999.0
            else round(float(precip_rate) * days_in_month, 2)
        )

        rows.append(
            {
                "Country": country,
                "ISO_Code": meta["iso"],
                "Region": meta["region"],
                "Agro_Zone": meta["zone"],
                "Latitude": lat,
                "Longitude": lon,
                "Year": year,
                "Month": month,
                "Season": get_meteorological_season(month),
                "Temperature_C": clean_temp,
                "Max_Temperature_C": clean_tmax,
                "Min_Temperature_C": clean_tmin,
                "Rainfall_mm": clean_rain,
                "Humidity_pct": clean_rh,
            }
        )

    return pd.DataFrame(rows)


def download_and_build_datasets(
    start_year: int = 2000,
    end_year: int = 2023,
) -> tuple[Path, Path]:
    """
    Download authentic FAOSTAT crop data and NASA POWER weather data,
    then merge them into verified CSV files inside data/.

    Args:
        start_year: Earliest year to include.
        end_year: Latest year to include.

    Returns:
        Tuple of paths: (main_dataset_path, monthly_weather_path).
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "AgriInsight-Academic-Analytics/1.0"}

    print("Downloading FAOSTAT crop yields...")
    yield_df = pd.read_csv(OWID_YIELD_URL)

    # Download each crop's authentic production table
    production_frames = {}
    for crop_name, (prod_url, col_name) in OWID_PRODUCTION_URLS.items():
        print(f"Downloading FAOSTAT {crop_name} production...")
        df_prod = pd.read_csv(prod_url)
        df_prod = df_prod[["entity", "year", col_name]].rename(
            columns={"entity": "Country", "year": "Year", col_name: "Production_Tonnes"}
        )
        production_frames[crop_name] = df_prod

    # Build long-format authentic FAOSTAT crop records for the selected countries
    target_countries = list(AGRICULTURAL_LOCATIONS.keys())
    yield_filtered = yield_df[
        (yield_df["entity"].isin(target_countries))
        & (yield_df["year"] >= start_year)
        & (yield_df["year"] <= end_year)
    ].copy()

    crop_records = []
    for crop_name, yield_col in YIELD_COLUMN_MAP.items():
        if yield_col not in yield_filtered.columns:
            continue
        sub = yield_filtered[["entity", "year", yield_col]].rename(
            columns={
                "entity": "Country",
                "year": "Year",
                yield_col: "Yield_Tonnes_per_Ha",
            }
        )
        sub["Crop"] = crop_name
        prod_df = production_frames.get(crop_name)
        if prod_df is not None:
            sub = sub.merge(prod_df, on=["Country", "Year"], how="left")
        else:
            sub["Production_Tonnes"] = pd.NA

        # Only keep records where FAOSTAT actually reported a yield observation
        sub = sub.dropna(subset=["Yield_Tonnes_per_Ha"])
        crop_records.append(sub)

    crops_long = pd.concat(crop_records, ignore_index=True)

    # Exact derived harvested area only where both FAOSTAT production & yield exist
    crops_long["Area_Hectares"] = pd.NA
    valid_area_mask = (
        crops_long["Production_Tonnes"].notna()
        & crops_long["Yield_Tonnes_per_Ha"].notna()
        & (crops_long["Yield_Tonnes_per_Ha"] > 0)
    )
    crops_long.loc[valid_area_mask, "Area_Hectares"] = (
        crops_long.loc[valid_area_mask, "Production_Tonnes"]
        / crops_long.loc[valid_area_mask, "Yield_Tonnes_per_Ha"]
    ).round(2)

    # Fetch NASA POWER monthly weather for each agricultural location
    weather_frames = []
    for country, meta in AGRICULTURAL_LOCATIONS.items():
        print(f"Fetching NASA POWER monthly weather for {country}...")
        w_df = fetch_nasa_power_monthly(
            country=country,
            lat=meta["lat"],
            lon=meta["lon"],
            start_year=start_year,
            end_year=end_year,
        )
        weather_frames.append(w_df)

    monthly_weather = pd.concat(weather_frames, ignore_index=True)
    monthly_path = DATA_DIR / "nasa_power_monthly_weather.csv"
    monthly_weather.to_csv(monthly_path, index=False)

    # Aggregate authentic monthly weather to annual + seasonal indicators
    annual_weather = (
        monthly_weather.groupby(
            ["Country", "ISO_Code", "Region", "Agro_Zone", "Latitude", "Longitude", "Year"],
            as_index=False,
        )
        .agg(
            Mean_Temperature_C=("Temperature_C", "mean"),
            Max_Temperature_C=("Max_Temperature_C", "max"),
            Min_Temperature_C=("Min_Temperature_C", "min"),
            Annual_Rainfall_mm=("Rainfall_mm", "sum"),
            Relative_Humidity_pct=("Humidity_pct", "mean"),
        )
    )

    jun_sep_rain = (
        monthly_weather[monthly_weather["Month"].isin([6, 7, 8, 9])]
        .groupby(["Country", "Year"], as_index=False)["Rainfall_mm"]
        .sum()
        .rename(columns={"Rainfall_mm": "Jun_Sep_Rainfall_mm"})
    )
    oct_mar_rain = (
        monthly_weather[monthly_weather["Month"].isin([10, 11, 12, 1, 2, 3])]
        .groupby(["Country", "Year"], as_index=False)["Rainfall_mm"]
        .sum()
        .rename(columns={"Rainfall_mm": "Oct_Mar_Rainfall_mm"})
    )

    annual_weather = annual_weather.merge(jun_sep_rain, on=["Country", "Year"], how="left")
    annual_weather = annual_weather.merge(oct_mar_rain, on=["Country", "Year"], how="left")

    for col in [
        "Mean_Temperature_C",
        "Max_Temperature_C",
        "Min_Temperature_C",
        "Annual_Rainfall_mm",
        "Relative_Humidity_pct",
        "Jun_Sep_Rainfall_mm",
        "Oct_Mar_Rainfall_mm",
    ]:
        annual_weather[col] = annual_weather[col].round(2)

    merged = crops_long.merge(annual_weather, on=["Country", "Year"], how="inner")
    merged["Data_Source"] = "FAOSTAT (2025) & NASA POWER AG v2"

    ordered_cols = [
        "Year",
        "Country",
        "ISO_Code",
        "Region",
        "Agro_Zone",
        "Latitude",
        "Longitude",
        "Crop",
        "Area_Hectares",
        "Production_Tonnes",
        "Yield_Tonnes_per_Ha",
        "Annual_Rainfall_mm",
        "Jun_Sep_Rainfall_mm",
        "Oct_Mar_Rainfall_mm",
        "Mean_Temperature_C",
        "Max_Temperature_C",
        "Min_Temperature_C",
        "Relative_Humidity_pct",
        "Data_Source",
    ]
    merged = merged[ordered_cols].sort_values(["Country", "Crop", "Year"]).reset_index(drop=True)

    main_path = DATA_DIR / "authentic_crop_weather_sample.csv"
    merged.to_csv(main_path, index=False)
    print(f"Saved main dataset: {main_path} ({len(merged)} rows)")
    print(f"Saved monthly weather dataset: {monthly_path} ({len(monthly_weather)} rows)")
    return main_path, monthly_path


if __name__ == "__main__":
    download_and_build_datasets()
