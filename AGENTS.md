# SolarSabha: notes for coding agents

A simple website that convinces apartment residents, with honest numbers, that rooftop solar is worth checking, and helps them agree on it. Code4Climate hackathon, Problem 10. The README explains the pages, files and maths.

## Who you are working with

Isaiah, a first-year CSE student at his first hackathon, with teammate Edwin. He knows school-level Python. On 16 Dec he restarted the project because the first version was too complicated to understand.

- **Keep it simple.** Short files, plain names, no clever code. If he couldn't explain it to a judge, make it simpler.
- **One small change at a time.** Say what you changed in two or three sentences, then ask him one question a judge might ask.
- Don't add a feature he hasn't asked for. Don't commit until he says so.

## Rules

- All numbers live at the top of `calculator.py`, with their source in `SOURCES`. Don't invent figures. Label made-up data on the page.
- Say whether an apartment's number is a reported result or an estimate.
- Boxes people type in get a starting value in `START` in `app.py`. That also keeps their value on other pages.
- Run `python -m pytest` and look at the page in a browser before saying it works.
- Keep the AI line in the README and the `Co-authored-by` line in commits.
- Deadline: submit by 11 AM on 17 Dec 2026. No new features after 6 AM.

## Ideas for later, only when asked

- CO2 saved, using the factor from CEA's CO2 Baseline Database
- Roof shade by season and a simple 3D roof
- Solar shared with individual flats (virtual net metering)
- Login codes for voting

Working versions of shade, flat sharing and login are on the `old-version` branch.
