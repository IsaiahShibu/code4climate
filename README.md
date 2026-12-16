# SolarSabha

Shows the people in an apartment block what rooftop and parking solar would do for them.

Built at Code4Climate (AAVARTAN 2026), 16-17 December 2026, for Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## What it does

1. **Your space and benefits:** what a roof and a car park could hold, and why it helps.
2. **See it in 3D:** paste a Google Maps link or type any address. It builds the real streets and buildings from OpenStreetMap, finds the roofs, sets panels on them, and shows the kW, savings and CO2. The sun, sunset and night follow the real sun path.
3. **Measure your roof:** outline a building on a satellite map and get the kW, panels and units a month.
4. **Cleaning alert:** live dust, air quality and rain for any address, your surroundings in your own words, a cleaning log, the power dust is costing, the best day to clean, and Google, Apple or Outlook calendar.
5. **Real examples:** L&T South City in detail, then sixteen more societies in ten cities, each with its source, including one whose bill went up.
6. **Ask Sabha:** a talking helper in 19 languages, with an on-screen keyboard for each, for money plans, problems and convincing neighbours.

Buttons make a soft click and a small vibration. The speaker button turns both off.

**Try it online:** https://solarsabha-team11.streamlit.app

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
| `solar/place.py`, `solar/mapslink.py` | Turns an address or a Google Maps link into a spot on the map |
| `solar/neighbourhood.py`, `solar/neighbourhood.html` | Reads the real buildings, finds roofs, fits panels, and draws it in 3D |
| `solar/page3d.py` | Puts the 3D page together safely |
| `solar/scenekit.js` | Sun, moon, sky and panels for the 3D view |
| `solar/dust.py`, `solar/weather.py`, `views/cleaning.py` | Cleaning alert: the dust model, live weather, and the page |
| `solar/knowledge.py` | What Sabha knows about solar basics and this project |
| `solar/share.py` | Sabha's QR code command, which opens the online site on a phone |
| `solar/surroundings.py` | Reads a description of the surroundings and judges the dust |
| `solar/reminder.py` | The calendar links and alarm file |
| `views/examples.py` | South City and the other real examples |
| `solar/keyboard.py`, `solar/keyboard.js` | The on-screen keyboards |
| `solar/societies.py`, `data/societies.json` | Real societies with their sources |
| `solar/finance.py` | What a plant costs a society and when it pays back |
| `solar/languages.py` | Sabha's languages |
| `solar/feedback.js` | Click sounds and vibration |
| `_backup_assets/` | The old logo, and how to bring it back |
| `solar/realmap.py` | L&T South City building outlines, shown on the satellite map |
| `views/compare.py` | The whole building with and without solar |
| `views/monthly.py` | One flat's bill, month by month |
| `solar/area.py`, `solar/areamap.py`, `solar/areamap.js` | Draw on a satellite map and get the solar power (needs internet) |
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

[segno](https://github.com/heuer/segno) (BSD licence) draws the QR codes.

[three.js](https://threejs.org) r160 (MIT licence, © Three.js Authors): `three.module.js`, `OrbitControls.js` and `RoomEnvironment.js` in `solar/vendor/`, downloaded from cdn.jsdelivr.net.

## AI use

Claude was used as a development aid.

**Ask Sabha**, the pop-up helper, can also use an AI to answer typed questions: Claude (Anthropic) or Gemini (Google). It is given our own facts from `solar/numbers.py`. Its answers are marked as AI and can be wrong. The ready-made answers and the sums are our own and work without it.

### Turning on the live AI

Put **one** of these lines at the top of `.streamlit/secrets.toml` (never commit that file) and restart:

```toml
GEMINI_API_KEY = "your key here"      # free to start, from aistudio.google.com
ANTHROPIC_API_KEY = "your key here"   # paid, from platform.claude.com
```

On Gemini's free tier, Google may use the questions to improve its products. Without a key, Sabha still does sums and answers about 60 topics in English, from solar basics to this project itself.

- Roof heat figures: Dominguez, Kleissl and Luvall (2011), summarised by UC San Diego: https://jacobsschool.ucsd.edu/news/release?id=1094
- Monthly sunlight: PVGIS (European Commission), PVcalc v5.3, saved in `data/pvgis-bengaluru.json`: https://re.jrc.ec.europa.eu
- L&T South City figures and the 546 Wp panel: Mercom India, 23 March 2026.
- Home tariff: KERC Combined Tariff Order 2025, dated 27 March 2025 (kerc.karnataka.gov.in).
- Place suggestions: Photon (photon.komoot.io) and Esri's World Geocoding service (used without a key, fine for a demo; a live site would need one). Building outlines: OpenStreetMap API, Overpass as backup. Data © OpenStreetMap contributors.
- Weather and dust: [Open-Meteo](https://open-meteo.com), with dust from the Copernicus Atmosphere Monitoring Service (CAMS).
- Dust model: M. Coello and L. Boyle, "Simple Model for Predicting Time Series Soiling of Photovoltaic Panels" (2019), as described in the pvlib documentation.
- Societies: Mercom India, Punekar News, Energetica India, Telangana Today, Citizen Matters, SolarSquare and CAG Chennai. Each one is linked on the page.
- CO2 for each unit: Central Electricity Authority figure (0.710 t/MWh) as quoted by Energetica India, July 2026.
- Buildings and streets in the 3D view, live and in `data/start_place.json`: OpenStreetMap contributors (ODbL).
- Address search: Nominatim (OpenStreetMap) and Esri.
- Font: Anek by Ek Type, from Google Fonts (Open Font License).
