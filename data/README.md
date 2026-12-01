# AgriInsight Data Documentation

This directory stores verified open-access agricultural and meteorological datasets used as the built-in authentic sample data in **AgriInsight**.

> **Strict Data Authenticity Statement:** No artificial, synthetic, interpolated, or fabricated observations are stored in this folder. Every record comes directly from FAOSTAT or NASA POWER, or is an exact arithmetic unit conversion explicitly documented below.

---

## 1. Included Authentic Sample Datasets

### A. `authentic_crop_weather_sample.csv`
- **Rows:** 2,193 annual crop-country observations
- **Time Period:** 2000 – 2023 (24 years)
- **Geographical Coverage:** 15 major agricultural countries across 6 macro-regions (India, China, United States, Brazil, France, Germany, Australia, Canada, Indonesia, Pakistan, Bangladesh, Argentina, Mexico, Nigeria, Ethiopia)
- **Crops Covered:** Wheat, Rice, Maize, Soybeans, Potatoes, Barley, Cassava (only country-crop pairs with reported FAOSTAT observations are included)
- **Primary Sources:**
  1. **Crop Yield & Production:** Food and Agriculture Organization of the United Nations (FAOSTAT, 2025), retrieved via Our World in Data open grapher datasets (`key-crop-yields`, `wheat-production`, `rice-production`, `maize-production`, `soybean-production`, `potato-production`, `barley-production`, `cassava-production`).
  2. **Weather Observations:** NASA Langley Research Center (LaRC) POWER Project Agroclimatology (`community=AG`, version 2), monthly point API (`T2M`, `T2M_MAX`, `T2M_MIN`, `PRECTOTCORR`, `RH2M`).

#### Column Definitions & Units
| Column | Unit | Description & Provenance |
|---|---|---|
| `Year` | Calendar Year | Observation year (2000–2023) |
| `Country` | Text | Country name (FAOSTAT entity) |
| `ISO_Code` | ISO 3166-1 alpha-3 | Three-letter country code |
| `Region` | Text | Macro geographic region |
| `Agro_Zone` | Text | Representative agricultural belt sampled for weather |
| `Latitude`, `Longitude` | Decimal Degrees | Exact coordinates queried from NASA POWER |
| `Crop` | Text | Crop commodity name |
| `Area_Hectares` | Hectares (ha) | Derived strictly as `Production_Tonnes / Yield_Tonnes_per_Ha` |
| `Production_Tonnes` | Metric Tonnes (t) | Official FAOSTAT annual production |
| `Yield_Tonnes_per_Ha` | Tonnes / Hectare (t/ha) | Official FAOSTAT annual crop yield |
| `Annual_Rainfall_mm` | Millimeters (mm) | Sum of NASA POWER monthly precipitation (`PRECTOTCORR * days_in_month`) |
| `Jun_Sep_Rainfall_mm` | Millimeters (mm) | Cumulative rainfall from June to September |
| `Oct_Mar_Rainfall_mm` | Millimeters (mm) | Cumulative rainfall from October to March |
| `Mean_Temperature_C` | Degrees Celsius (°C) | Annual mean of monthly 2-meter air temperature (`T2M`) |
| `Max_Temperature_C` | Degrees Celsius (°C) | Annual maximum of monthly `T2M_MAX` |
| `Min_Temperature_C` | Degrees Celsius (°C) | Annual minimum of monthly `T2M_MIN` |
| `Relative_Humidity_pct` | Percentage (%) | Annual mean of monthly 2-meter relative humidity (`RH2M`) |
| `Data_Source` | Text | Source attribution tag |

---

### B. `nasa_power_monthly_weather.csv`
- **Rows:** 4,320 monthly observations (`15 countries × 24 years × 12 months`)
- **Time Period:** January 2000 – December 2023
- **Purpose:** Enables genuine intra-annual seasonal weather variation analysis (DJF, MAM, JJA, SON) without fabricating seasonal crop yields.

---

## 2. Known Scientific Limitations
1. **Spatial Scale Mismatch:** FAOSTAT yields and production are national annual aggregates, whereas NASA POWER point queries represent a `0.5° × 0.625°` satellite/reanalysis grid cell in one major agricultural belt per country.
2. **Confounding Factors Not Captured:** Crop yield is strongly influenced by irrigation, fertilizer application, cultivar genetics, soil quality, mechanization, and farm management—none of which are fully controlled by weather alone.
3. **Derived Area:** `Area_Hectares` is computed arithmetically from FAOSTAT `Production_Tonnes / Yield_Tonnes_per_Ha` rather than downloaded as a separate land-use table.
4. **Correlation vs. Causation:** Associations observed in this dataset do not prove that weather alone caused yield changes.

---

## 3. How to Obtain Additional Authentic Datasets for Upload
Users can upload their own CSV or Excel (`.xlsx`) datasets on the **Dataset Upload and Exploration** page:
1. **Government of India Open Data (`https://data.gov.in/`):** Search for *"District-wise, season-wise crop production statistics"* or *"Sub-divisional monthly rainfall"* to analyze Indian state/district production (`State_Name`, `District_Name`, `Crop_Year`, `Season`, `Crop`, `Area`, `Production`).
2. **FAOSTAT (`https://www.fao.org/faostat/`):** Download `Production -> Crops and livestock products (QCL)` CSV files for additional countries or crops.
3. **NASA POWER (`https://power.larc.nasa.gov/data-access-viewer/`):** Export daily or monthly CSV weather data (`T2M`, `PRECTOTCORR`, `RH2M`) for any latitude/longitude.

To regenerate the included authentic sample files from scratch, run:
```bash
python utils/data_downloader.py
```
