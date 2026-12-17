# SolarSabha: notes for coding agents

A website that convinces an apartment block to put solar on its roof and parking. Built for Code4Climate (CHRIST University, Bengaluru), Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## Deadline and rules

- Building runs from 12 PM on 16 Dec to 12 PM on 17 Dec 2026. Target: submit by 11 AM.
- All development happens inside those 24 hours.
- AI tools are allowed as aids, but the team must understand and explain the code. Keep the AI line in the README and the `Co-authored-by` line in commits.
- Submit a GitHub repo with a README (overview, functionality, step-by-step workflow, setup, usage), then the link on Google Classroom. The repo is public, so the judges can open it.
- Judged on relevance, originality, implementation, reasoning, scalability and clarity. Presentation is 10 minutes including Q&A.
- Simulated data is allowed but must be labelled as simulated. Acknowledge every outside source.

## Who you are working with

Isaiah, a first-year CSE student at his first hackathon. He knows school-level Python. Be short and casual. After building something, explain the one function that matters most and give him a question a judge might ask about it. Use plain code he can explain: small functions, clear names, no clever tricks.

## Scope

Later on 16 Dec the site became a single page (`frontend/views/home.py`) with a right-side section menu. The 3D view is three.js in `frontend/web/neighbourhood.html`.

The site's aim is to help residents decide on solar for their shared roof and parking. The main page sticks to benefits. Cost, subsidy and payback are in Ask Sabha and the real examples (the maths is in `backend/money.py` and `backend/finance.py`).

On 16 Dec, Isaiah cut the site down to two pages: Why solar, and Before and after. The roof, money, split, vote, result and committee pages were deleted on purpose (they are in git history). Don't bring them back unless asked.

**Ask Sabha**, the pop-up helper (`frontend/views/assistant.py`, `backend/helper.py`), has ready-made answers plus live Claude answers. The key lives in `.streamlit/secrets.toml` as `GEMINI_API_KEY` or `ANTHROPIC_API_KEY`: never print or commit it.

On 17 Dec the site got a cleaning alert page, a 3D view of any address from OpenStreetMap (the sample block was removed on purpose), societies across India, and Sabha in 19 languages with money plans and on-screen keyboards. Isaiah asked for money talk inside Sabha and in the examples.

Streamlit's filter drops any `<style>` or `<script>` in `frontend/web/page_frame.html` that contains `<` plus a letter. The tests check this.

## Commands

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest                # run before every commit
```

## Rules for this code

- Every fixed number goes in `backend/numbers.py` with its source and an honest status. Don't invent figures.
- `backend/` holds the maths and data and never draws the page. `frontend/` holds the pages (`views/`), their parts (`components/`) and web files (`web/`).
- Check new maths against an answer worked out by hand, and add it as a test.

## To do

Online with a QR code, README, sources, slides and backup video: done. Left: submit the repo link on Google Classroom and rehearse. No new features after 6 AM on 17 Dec.

## Not confirmed yet

- Pension surcharge (₹0.35 a unit) and 9% electricity tax. Need a real BESCOM bill.
- ₹5.80 a unit and ₹150 per kW are checked against the KERC Tariff Order of 27 March 2025.
- Upkeep of 1% and panel wear of 0.5% a year are our own assumptions.

## Limits to admit to judges

- Shade is worked out only for the sample roof. There is no voting and no split comparison.
- The two bill pages don't count the cost of the plant.

- Solar is matched to use by month. The real rule matches by time of day, so evening-heavy flats would save less.
- Gruha Jyothi free electricity is not counted, so savings may be too high for low-use flats.

## Sources

- KERC solar regulations 2026, tariff order from 25 Aug 2026, and BESCOM's virtual net metering procedure: srtpv.bescom.org
- Housing society subsidy: solar.delhi.gov.in/page/central-subsidy
- Plant cost and yearly output: solarsquare.in
- Sunlight data: PVGIS, joint-research-centre.ec.europa.eu/pvgis
