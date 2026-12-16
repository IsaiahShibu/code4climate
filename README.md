# SolarSabha

Shows the people in an apartment block what rooftop and parking solar would do for them.

Built at Code4Climate (AAVARTAN 2026), 16-17 December 2026, for Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## What it does

1. **Your space and benefits:** what a roof and a car park could hold, and why it helps.
2. **See it in 3D:** a sample block, and a real courtyard block in Kengeri built from OpenStreetMap shapes. Add panels and move the sun through the day.
3. **Measure your roof:** find your building on a satellite map, outline it, and get the kW, panels and units a month.
4. **Cleaning alert:** live dust and rain for that place, the power dust is costing, the best day to clean, and a calendar alarm.
5. **Real examples:** eight societies in seven cities, each with its source, including one whose bill went up.
6. **Ask Sabha:** a talking helper in 19 languages for money plans, problems and convincing neighbours.

Buttons make a soft click and a small vibration. The speaker button turns both off.

## Set up and run

You need Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

Run the tests with `python -m pytest`.

## Where things are

| Path | What it does |
|---|---|
| `app.py` | Starts the app and sets up the menu |
| `views/home.py` | The one page |
| `solar/photos.py` | The real photos and their credits |
| `solar/page_frame.html` | Loading screen, scroll-aware menu and styling |
| `solar/numbers.py` | Every fixed number, with its source |
| `solar/flats.py` | Loads the demo building |
| `solar/money.py` | Cost, savings and payback |
| `solar/roof.py` | Shade on the roof and how many kW fit |
| `solar/scene3d.py`, `solar/scene3d.html` | 3D view of the demo block (uses three.js, copied into `solar/vendor/`) |
| `solar/realblock.py`, `solar/realblock.html` | The real Kengeri block in 3D, and the panels that fit on it |
| `solar/scenekit.js` | Sun, sky and panels, shared by both 3D views |
| `solar/dust.py`, `solar/weather.py`, `views/cleaning.py` | Cleaning alert: the dust model, live weather, and the page |
| `solar/reminder.py` | The calendar alarm file |
| `solar/societies.py`, `data/societies.json` | Real societies with their sources |
| `solar/finance.py` | What a plant costs a society and when it pays back |
| `solar/languages.py` | Sabha's languages |
| `solar/feedback.js` | Click sounds and vibration |
| `backup/old-look/` | The old logo, and how to bring it back |
| `solar/realmap.py` | L&T South City building outlines, shown on the satellite map |
| `views/compare.py` | The whole building with and without solar |
| `views/monthly.py` | One flat's bill, month by month |
| `solar/area.py`, `solar/areamap.py`, `solar/areamap.js` | Draw on a satellite map and get the solar power (needs internet) |
| `solar/mapslink.py` | Opens links shared from the Google Maps app |
| `solar/compare.py` | The bill without solar and with it |
| `views/assistant.py` | Ask Sabha, the pop-up helper on every page |
| `solar/voice.py`, `solar/voice.js` | Its microphone and spoken answers |
| `solar/helper.py` | The question helper: ready-made answers and live AI answers |
| `solar/icons.py` | The animated pictures on the benefit cards |
| `data/flats.csv` | The 20 flats |
| `tests/` | Automatic checks |

## Data

The 20 flats are **simulated**. We made them up to show a realistic mix of small, large and nearly empty homes.

Building outlines in `data/southcity.json` are © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL). The satellite photo is from Esri World Imagery.

The L&T South City figures are reported by [Mercom India](https://www.mercomindia.com/500-kw-rooftop-solar-system-cuts-apartment-power-costs-by-upto-40).

Sources for rates and rules are listed in `solar/numbers.py`.

## Photos

From Wikimedia Commons, cropped and resized, in `photos/`. The cropped versions keep the same licence as the originals.

| File | By | Licence |
|---|---|---|
| [Apartments, Dhaka](https://commons.wikimedia.org/wiki/File:Rooftop_solar_photovoltaic_array_and_apartment_buildings_in_Bashundhara_Residential_Area,_Dhaka.jpg) | A S M Jobaer | CC BY-SA 4.0 |
| [Rooftop, Mehsana](https://commons.wikimedia.org/wiki/File:Rooftop_Solar_panels_on_homes_in_Mehsana,_Gujarat,_India.jpg) | Nizil Shah | CC BY-SA 4.0 |
| [Car park, USA](https://commons.wikimedia.org/wiki/File:American_Public_University_solar_carport_2022-08-07_13-40-16.jpg) | G. Edward Johnson | CC BY 4.0 |

## Third-party code

[three.js](https://threejs.org) r160 (MIT licence, © Three.js Authors): `three.module.js`, `OrbitControls.js` and `RoomEnvironment.js` in `solar/vendor/`, downloaded from cdn.jsdelivr.net.

## AI use

Claude was used as a development aid.

**Ask Sabha**, the pop-up helper, also uses Claude (model `claude-opus-5-5`, through Anthropic's API) to answer typed questions. It is given our own facts from `solar/numbers.py`. Its answers are marked as AI and can be wrong. The ready-made answers are written by us and work without it.

### Turning on the live AI

Create an API key at platform.claude.com, then put this line in `.streamlit/secrets.toml` (never commit that file) and restart:

```toml
ANTHROPIC_API_KEY = "your key here"
```

Without a key, typed questions get the closest ready-made answer.

- Roof heat figures: Dominguez, Kleissl and Luvall (2011), summarised by UC San Diego: https://jacobsschool.ucsd.edu/news/release?id=1094
- Monthly sunlight: PVGIS (European Commission), PVcalc v5.3, saved in `data/pvgis-bengaluru.json`: https://re.jrc.ec.europa.eu
- L&T South City figures and the 546 Wp panel: Mercom India, 23 March 2026.
- Home tariff: KERC Combined Tariff Order 2025, dated 27 March 2025 (kerc.karnataka.gov.in).
- Place suggestions: Photon (photon.komoot.io) and Esri's World Geocoding service (used without a key, fine for a demo; a live site would need one). Building outlines: OpenStreetMap API, Overpass as backup. Data © OpenStreetMap contributors.
- Weather and dust: [Open-Meteo](https://open-meteo.com), with dust from the Copernicus Atmosphere Monitoring Service (CAMS).
- Dust model: M. Coello and L. Boyle, "Simple Model for Predicting Time Series Soiling of Photovoltaic Panels" (2019), as described in the pvlib documentation.
- Societies: Mercom India, Punekar News, Energetica India, Telangana Today and CAG Chennai. Each one is linked on the page.
- CO2 for each unit: Central Electricity Authority figure (0.710 t/MWh) as quoted by Energetica India, July 2026.
- Kengeri building and street shapes in `data/kengeri.json`: OpenStreetMap contributors (ODbL).
- Font: Anek by Ek Type, from Google Fonts (Open Font License).
