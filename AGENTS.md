# SolarSabha: notes for coding agents

A website that helps an apartment block agree on how to share rooftop solar. Built for Code4Climate (CHRIST University, Bengaluru), Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## Deadline and rules

- Building runs from 12 PM on 16 Dec to 12 PM on 17 Dec 2026. Target: submit by 11 AM.
- All development happens inside those 24 hours.
- AI tools are allowed as aids, but the team must understand and explain the code. Keep the AI line in the README and the `Co-authored-by` line in commits.
- Submit a GitHub repo with a README (overview, functionality, step-by-step workflow, setup, usage), then the link on Google Classroom. The repo is private now and must be open to the judges before submitting.
- Judged on relevance, originality, implementation, reasoning, scalability and clarity. Presentation is 10 minutes including Q&A.
- Simulated data is allowed but must be labelled as simulated. Acknowledge every outside source.

## Who you are working with

Isaiah, a first-year CSE student at his first hackathon. He knows school-level Python. Be short and casual. After building something, explain the one function that matters most and give him a question a judge might ask about it. Use plain code he can explain: small functions, clear names, no clever tricks.

## The main idea

In Karnataka, two or more flats can share one solar plant (virtual net metering). They choose the sharing ratio and can normally change it once a year. A solar unit a flat uses saves about ₹5.80. A left-over unit sells for about ₹2.31. So the split changes how much the whole building saves, not only who gets it. At 30 kW, an equal split loses ₹28,269 a year compared with splitting by electricity use.

The split and the vote are the star. The roof and 3D view support them.

## Commands

```bash
source .venv/bin/activate
pip install -r requirements.txt
python3 setup_login.py          # once, makes .streamlit/secrets.toml
streamlit run app.py
python -m pytest                # run before every commit
```

## Rules for this code

- Every fixed number goes in `solar/numbers.py` with its source and an honest status. Don't invent figures.
- `solar/` holds the maths and has no page layout. `views/` holds one file per page.
- Any slider or button whose choice must survive a page change uses `remember()` from `solar/remember.py`. Passing `index=` or `value=` from session state made controls ignore every second click.
- Splits live in the `SPLITS` dictionary in `solar/split.py`. Every page reads it, so a new split shows up everywhere.
- Votes are stored per plant size. A link ending in `?kw=30` sets the size on a phone.
- Never commit, print or screenshot `.streamlit/secrets.toml` or the flat codes.
- Check new maths against an answer worked out by hand, and add it as a test.

## Done

Money, Split, Vote, Result and Committee pages, login with flat codes, live results, 34 tests.

## To do, in order

1. **Roof rent (waiting for the team's yes).** A fourth split, "By use + roof rent": flats taking more than an equal share pay a little to flats taking less. Payments must add up to zero, so the building still saves the full amount. Without it, splitting by use gives every flat its fastest payback and the vote is too easy.
2. **Roof page.** Roof length and width, water tank, a neighbouring building, shading by season, and how many kW fit. Then a simple 3D view made of boxes in Plotly, with a time slider that moves the shadows. The slider on this page is a stand-in until then.
3. **PVGIS data for Bengaluru** in place of the flat 1,400 units per kW. Save the data in `data/` so the demo works without Wi-Fi.
4. **Put it online** with Streamlit Community Cloud and show a QR code. Paste the contents of `secrets.toml` into its secrets settings. Votes may be lost if the online app restarts.
5. **Votes for flats nobody is playing in the demo.** If they are simulated, say so on screen.
6. README, sources, slides, three timed rehearsals and a backup demo video.

No new features after 6 AM on 17 Dec.

## Not confirmed yet

- ₹5.80 per unit. Needs a real BESCOM bill.
- That the ₹3.08 tariff applies to this kind of shared plant.
- Upkeep of 1% and panel wear of 0.5% a year are our own assumptions.

## Limits to admit to judges

- Solar is matched to use by month. The real rule matches by time of day, so evening-heavy flats would save less.
- Whoever has a flat's code can vote for it. Refreshing the page signs you out.
- Using the common roof still needs the association's permission.
- The 2026 rules are unclear on whether apartments can use ordinary net metering (clauses 4.1.1 and 4.5.1). We use virtual net metering, which is clearly allowed.

## Sources

- KERC solar regulations 2026, tariff order from 25 Aug 2026, and BESCOM's virtual net metering procedure: srtpv.bescom.org
- Housing society subsidy: solar.delhi.gov.in/page/central-subsidy
- Plant cost and yearly output: solarsquare.in
- Sunlight data: PVGIS, joint-research-centre.ec.europa.eu/pvgis
