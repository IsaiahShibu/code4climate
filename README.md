# SolarSabha

Shows the people in an apartment block what rooftop and parking solar would do for them.

Built at Code4Climate (AAVARTAN 2026), 16-17 December 2026, for Problem 10: Rooftop Solar Feasibility and Community Decision Support.

**Team 11:** MV Sreelakshmi, Edwin Joji, Gladwin Biju, Isaiah Shibu Devasia

**Built with:** Python and Streamlit, plus JavaScript, HTML and CSS for the 3D view (three.js) and the satellite map.

## What it does

1. **Your space and benefits:** what a roof and a car park could hold, and why it helps.
2. **See it in 3D:** paste a Google Maps link or type any address and pick a suggestion. It builds the real streets and buildings from OpenStreetMap, finds the roofs, sets panels on them, and shows the kW, savings and CO2. Pick a date on the calendar, and the sun, sunset and night follow the real sun path.
3. **Measure your roof:** search for your address to select the whole building, click it with *Auto outline*, or mark the corners yourself. You get the kW, panels and units a month.
4. **Cleaning alert:** live dust, air quality and rain for any address, your surroundings in your own words, a cleaning log, the power dust is costing, the best day to clean, and Google, Apple or Outlook calendar.
5. **Real examples:** L&T South City in detail, then 25 more societies from six cities that went solar, each with its source.
6. **Ask Sabha:** a talking helper in 19 languages, with an on-screen keyboard for each, for money plans, problems and convincing neighbours. Languages other than English need the live AI (see *AI use*).
7. **Feedback:** a button that opens a ready-made email to our team.

Buttons make a soft click and a small vibration. The speaker button turns both off.

**Try it online:** https://solarsabha-team11.streamlit.app

## The problem

Apartments have empty roofs, but rooftop solar projects get stuck. Shade is hard to judge, many owners share one roof, electricity rates are confusing, and neighbours can't agree on what is fair. SolarSabha puts everyone in front of the same facts before the society meeting.

## How to use it, step by step

1. **See it:** paste a Google Maps link or type an address, then press *With solar*.
2. **Measure it:** search for your building, or outline its roof on the satellite map, to get the kW, panels and units.
3. **Compare it:** open *With and without solar*, then enter two numbers from your own bill.
4. **Ask about it:** ask Sabha something like *60 kW for 40 flats*, or *My neighbours don't agree*.
5. **Check it:** read what real societies built, paid and saved.
6. **Look after it:** open the cleaning alert to find the best day to clean the panels.

## How we built it, step by step

1. **Chose the problem:** Problem 10, from the list released on 16 December.
2. **Researched it:** electricity rates, sunlight, subsidy, solar rules, and societies that already have solar.
3. **Built a first version:** five pages with cost splits and voting. It was too complicated, so we cleared it that afternoon and started again.
4. **Built this version:** one main page with the benefits, 3D view, roof map and bill comparison.
5. **Added more:** the cleaning alert, Sabha, any address in 3D, and real societies.
6. **Tested it:** automatic tests, many of them checked against answers worked out by hand.
7. **Organised and launched it:** split the code into frontend and backend, then put it online.

## How the sums work

1. Solar that fits (kW) = roof area x 70% usable, divided by 10 m2 for each kW
2. Units a month = kW x that month's sunlight figure from PVGIS
3. Saving = units used x Rs 5.80, plus units sold x about Rs 2.31
4. Payback = the years until savings, after upkeep, cover the cost minus the subsidy

Every fixed number and its source is in `backend/numbers.py`.

## What it can't do yet

- Shade is worked out only for our sample roof, not for the address you type.
- Solar is matched to use by month. The real rule matches by time of day, so homes that use most power in the evening would save less.
- *With and without solar* and *Your month with solar* compare bills only. They don't count the cost of the plant.
- There is no voting, and no side-by-side comparison of ways to share the power. That is what we would build next.
- The 3D view needs the building to be drawn on OpenStreetMap, and many heights are guessed.

## Set up and run

You need Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

Run the tests with `python -m pytest`.

## Where things are

The code is split in two. **`frontend/`** is everything people see. **`backend/`** is the logic: sums, data and answers. The frontend uses the backend, and the backend never draws on the page (a test checks this). `app.py` starts the app.

### Frontend

| Path | What it does |
|---|---|
| `frontend/views/home.py` | The main page |
| `frontend/views/compare.py`, `monthly.py` | With and without solar, and one flat's bill month by month |
| `frontend/views/cleaning.py`, `examples.py` | The cleaning alert, and the real societies |
| `frontend/views/assistant.py` | Ask Sabha, the pop-up helper on every page |
| `frontend/components/areamap.py`, `areamap.js` | Draw on a satellite map |
| `frontend/components/keyboard.py`, `keyboard.js`, `voice.py`, `voice.js` | On-screen keyboards, microphone and spoken answers |
| `frontend/components/page3d.py` | Puts the 3D page together safely |
| `frontend/components/society_list.py`, `bars.py`, `icons.py`, `photos.py` | The society list, charts, animated pictures and photo credits |
| `frontend/web/page_frame.html`, `feedback.js` | Loading screen, menu, styling, click sounds and vibration |
| `frontend/web/neighbourhood.html`, `scenekit.js` | The 3D view (uses three.js, copied into `frontend/web/vendor/`) |

### Backend

| Path | What it does |
|---|---|
| `backend/numbers.py` | Every fixed number, with its source |
| `backend/money.py`, `finance.py`, `compare.py` | Cost, savings, payback and bills |
| `backend/flats.py`, `roof.py`, `area.py` | The sample flats, shade and kW that fit, and the area you mark |
| `backend/place.py`, `mapslink.py` | Turns an address or Google Maps link into a spot on the map |
| `backend/neighbourhood.py`, `realmap.py` | Reads real buildings, finds roofs and fits panels |
| `backend/dust.py`, `weather.py`, `surroundings.py`, `reminder.py` | The cleaning alert: dust, live weather, your description and calendar files |
| `backend/helper.py`, `knowledge.py`, `languages.py` | What Sabha knows, and its live AI answers |
| `backend/societies.py`, `share.py` | Real societies' figures, and the QR code |
| `data/` | The 20 flats, societies and map shapes |
| `tests/` | Automatic checks |
| `_backup_assets/` | The old logo, and how to bring it back |

## Data

The 20 flats are **simulated**. We made them up to show a realistic mix of small, large and nearly empty homes.

Building outlines in `data/southcity.json` are © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL). The satellite photo is from Esri World Imagery.

The L&T South City figures are reported by [Mercom India](https://www.mercomindia.com/500-kw-rooftop-solar-system-cuts-apartment-power-costs-by-upto-40).

Sources for rates and rules are listed in `backend/numbers.py`.

## Photos

From Wikimedia Commons, cropped and resized, in `photos/`. The cropped versions keep the same licence as the originals.

| File | By | Licence |
|---|---|---|
| [Apartments, Dhaka](https://commons.wikimedia.org/wiki/File:Rooftop_solar_photovoltaic_array_and_apartment_buildings_in_Bashundhara_Residential_Area,_Dhaka.jpg) | A S M Jobaer | CC BY-SA 4.0 |
| [Rooftop, Mehsana](https://commons.wikimedia.org/wiki/File:Rooftop_Solar_panels_on_homes_in_Mehsana,_Gujarat,_India.jpg) | Nizil Shah | CC BY-SA 4.0 |
| [Car park, USA](https://commons.wikimedia.org/wiki/File:American_Public_University_solar_carport_2022-08-07_13-40-16.jpg) | G. Edward Johnson | CC BY 4.0 |

## Third-party code

Python libraries: [Streamlit](https://streamlit.io) (pages, with Altair for the charts), pandas, NumPy, requests, anthropic and pytest.

[segno](https://github.com/heuer/segno) (BSD licence) draws the QR codes.

[three.js](https://threejs.org) r160 (MIT licence, © Three.js Authors): `three.module.js`, `OrbitControls.js` and `RoomEnvironment.js` in `frontend/web/vendor/`, downloaded from cdn.jsdelivr.net.

## AI use

Claude was used as a development aid.

**Ask Sabha**, the pop-up helper, can also use an AI to answer typed questions: Claude (Anthropic) or Gemini (Google). It is given our own facts from `backend/numbers.py`. Its answers are marked as AI and can be wrong. The ready-made answers and the sums are our own and work without it.

### Turning on the live AI

Put **one** of these lines at the top of `.streamlit/secrets.toml` (never commit that file) and restart:

```toml
GEMINI_API_KEY = "your key here"      # free to start, from aistudio.google.com
ANTHROPIC_API_KEY = "your key here"   # paid, from platform.claude.com
```

On Gemini's free tier, Google may use the questions to improve its products. Without a key, Sabha still does sums and answers about 60 topics in English, from solar basics to this project itself.

## Sources

- Roof heat figures: Dominguez, Kleissl and Luvall (2011), summarised by UC San Diego: https://jacobsschool.ucsd.edu/news/release?id=1094
- Monthly sunlight: PVGIS (European Commission), PVcalc v5.3, saved in `data/pvgis-bengaluru.json`: https://re.jrc.ec.europa.eu
- L&T South City figures and the 546 Wp panel: Mercom India, 23 March 2026.
- Home tariff: KERC Combined Tariff Order 2025, dated 27 March 2025 (kerc.karnataka.gov.in).
- Place suggestions: Photon (photon.komoot.io) and Esri's World Geocoding service (used without a key, fine for a demo; a live site would need one). Building outlines: OpenStreetMap API, Overpass as backup. Data © OpenStreetMap contributors.
- Weather and dust: [Open-Meteo](https://open-meteo.com), with dust from the Copernicus Atmosphere Monitoring Service (CAMS).
- Dust model: M. Coello and L. Boyle, "Simple Model for Predicting Time Series Soiling of Photovoltaic Panels" (2019), as described in the pvlib documentation.
- Societies: Mercom India, Punekar News, Energetica India, Telangana Today, Citizen Matters, Free Press Journal, The Better India, Goodreturns, Millennium Post, Saur Energy, The Hans India, SolarSquare, Four Solar and one society's own award slides. Each one is linked on the page.
- Plant cost: SolarSquare's price range, a seller's estimate. Subsidy: PM Surya Ghar, from solar.delhi.gov.in and news reports.
- Satellite pictures: Esri World Imagery.
- CO2 for each unit: Central Electricity Authority figure (0.710 t/MWh) as quoted by Energetica India, July 2026.
- Buildings and streets in the 3D view, live and in `data/start_place.json`: OpenStreetMap contributors (ODbL).
- Address search: Nominatim (OpenStreetMap) and Esri.
- Font: Anek by Ek Type, from Google Fonts (Open Font License).
