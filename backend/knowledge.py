"""More things Sabha knows: small talk, solar basics, and this project itself.

Each one is: topic, question, words that point to it, answer. A topic of "" means
it has no button, so people find it by asking. The AI is given all of these too.
"""

from backend.numbers import (
    CO2_KG_PER_UNIT,
    PANEL_WATTS,
    PLANT_LIFE_YEARS,
    RETAIL_RATE,
    ROOF_M2_PER_KW,
    SURPLUS_RATE,
    UNITS_PER_KW_YEAR,
)

A_DAY = UNITS_PER_KW_YEAR / 365  # units one kW makes on an average day

SMALL_TALK = [
    ("", "Hello", ["hi", "hello", "hey", "namaste", "namaskara", "namaskar", "vanakkam", "good morning", "good evening", "good afternoon"],
     "Hello! I'm Sabha, your solar helper ☀️ Ask me anything about solar, your electricity bill, or getting your building to agree.\n\n"
     "Not sure where to start? Tell me how many flats you have, or how many units your building uses in a month."),
    ("", "How are you?", ["how are you", "how r u", "what's up", "whats up"],
     "Sunny, thank you! How can I help your building today?"),
    ("", "Thank you", ["thank", "thanks", "dhanyavad", "dhanyavada", "great", "awesome", "nice", "super"],
     "Happy to help! If you're talking to your neighbours next, I can write you a WhatsApp message or a 1-minute speech."),
    ("", "Bye", ["bye", "goodbye", "see you", "good night"],
     "Bye! May your roof catch plenty of sunshine."),
    ("", "Who are you?", ["who are you", "what are you", "your name", "are you a robot", "are you human", "are you an ai", "what can you do", "help me"],
     "I'm **Sabha**, the helper on Solar Sabha. *Sabha* means an assembly, like the meeting where a building decides things together.\n\n"
     "I can explain solar simply, work out cost and payback, help with problems, and help you convince your neighbours. I'm a computer program, so please check big decisions with an installer and BESCOM."),
]

BASICS = [
    ("", "How long does it take to install?", ["how long will it take", "how long does it take to install", "time to install", "installation time", "how many days", "how many weeks", "how many months"],
     "It depends on the size and the approvals. Putting the panels up is usually the quick part. Getting neighbours to agree, comparing quotes and BESCOM's approval take longer.\n\n"
     "Ask each installer for dates in writing: for the application, the building work, and the day the meter goes live."),
    ("Basics", "How does solar power work?", ["how does solar", "how do solar", "how do panels", "what is solar", "solar energy", "solar power work", "solar work", "explain solar", "photovoltaic"],
     "1. **Sunlight hits the panel.** Its cells are made of silicon, and light pushes tiny charges through them. That flow is electricity.\n"
     "2. **The inverter** turns it into the kind of power your lights and lifts use.\n"
     "3. **The building uses it first.** If you need more, the grid adds it. If you make extra, it goes out to the grid.\n"
     "4. **A two-way meter** counts both.\n\nIt uses the sun's *light*, not its heat. There are no moving parts, no fuel and no noise."),
    ("", "What parts does a plant have?", ["parts", "components", "equipment", "what is needed", "made of"],
     "- **Panels** that make the power\n- **A frame** that holds them at a slight tilt\n- **An inverter** that makes the power usable\n- **Cables, switches and earthing** for safety\n- **A two-way meter** from BESCOM\n\nA battery is extra, and only needed if you want power during cuts."),
    ("", "On-grid, off-grid or hybrid?", ["on-grid", "on grid", "off-grid", "off grid", "hybrid", "types of solar", "kinds of solar"],
     "- **On-grid:** connected to BESCOM, no battery. Cheapest, and the usual choice for apartments. It switches off in a power cut.\n"
     "- **Off-grid:** runs only on batteries. For places with no grid.\n- **Hybrid:** on-grid with a battery. Costs more, and keeps some things running in a cut."),
    ("", "Why should we go solar?", ["why solar", "why should", "benefit", "advantage", "what do we get", "good idea"],
     f"- **Lower common bills:** every unit you use from the roof saves ₹{RETAIL_RATE:.2f}.\n- **Cooler top floor and cars**, because panels give shade.\n"
     f"- **Cleaner air:** each unit avoids about {CO2_KG_PER_UNIT:.2f} kg of CO₂.\n- **It lasts:** plants are planned for {PLANT_LIFE_YEARS} years, and pay for themselves long before that.\n- **Nothing new to buy:** it uses a roof that is doing nothing today."),
    ("", "What are the downsides?", ["downside", "disadvantage", "drawback", "cons", "bad side", "negative", "risk", "problem with solar"],
     f"Honestly:\n\n- It costs a lot **at the start**, unless a company owns it.\n- It makes **nothing at night**, and stops in a power cut unless you add a battery.\n- It needs **cleaning** and an inverter change some day.\n"
     f"- If you build **more than you use**, the extra earns only about ₹{SURPLUS_RATE:.2f} a unit.\n- A **shaded or weak roof** may not suit it.\n\nThat's why we say: size it to what you use in the daytime."),
    ("", "What can 1 kW run?", ["what can 1 kw", "can it run", "run an ac", "air conditioner", "run a lift", "run the lift", "fridge", "enough for"],
     f"1 kW makes about **{A_DAY:.0f} units on an average day** in Bengaluru. Very roughly, that could run a fridge all day plus lights and fans in a small flat, or one AC for about three hours.\n\n"
     "Lifts and pumps vary a lot, so use your common-area bill instead of guessing. Tell me its units, like *4,000 units a month*, and I'll size a plant."),
    ("", "Does more heat mean more power?", ["heat", "hotter", "hot weather", "temperature", "summer"],
     "No, it's a common mix-up. Panels run on **light**, and very hot panels make slightly *less*. March is Bengaluru's best month because the sky is clear, not because it's hot.\n\nA small gap between the panels and the roof lets air cool them."),
    ("", "How heavy are panels?", ["heavy", "weight", "load on roof", "roof strength"],
     f"A big {PANEL_WATTS} W panel is about 2.6 m² and needs two people to lift. The frame, and any concrete blocks that hold it down, add more.\n\n"
     "Ask the installer for the total weight on each square metre, and have a structural engineer check that **your** roof can take it, especially in an older building."),
    ("", "Can I do it for my flat alone?", ["only my flat", "my own flat", "for my flat", "just me", "alone", "individual", "balcony"],
     "Usually not by yourself, because the roof belongs to everyone. Two ways that work:\n\n1. **A common plant** for lifts, pumps and lights, so everyone's maintenance falls.\n"
     "2. **A shared plant** where the flats that join get units credited on their own bills (virtual net metering).\n\nBoth need the association's yes. I can help you ask for it."),
    ("", "How do I clean panels?", ["how to clean", "how do i clean", "clean the panels", "cleaning tips", "wash"],
     "- Early morning or evening, when they're **cool**. Cold water on hot glass can crack it.\n- **Plain water and a soft cloth or brush** on a long pole. No detergent, nothing rough.\n- **Never step on a panel**, and don't go up alone or on a wet roof.\n\n"
     "Open **Cleaning alert** to see how much dust is costing you and the best day to do it."),
    ("", "What is BESCOM, KERC, RWA...?", ["bescom", "kerc", "discom", "rwa", "what is agm", "mnre", "full form", "stands for"],
     "- **BESCOM:** the company that supplies Bengaluru's electricity. Such companies are called DISCOMs.\n- **KERC:** Karnataka's regulator. It sets the rates and rules.\n- **MNRE:** the central ministry for renewable energy.\n"
     "- **RWA:** your residents' welfare association.\n- **AGM:** the yearly general meeting where members vote.\n- **PM Surya Ghar:** the central scheme that gives the subsidy."),
    ("", "What is sanctioned load?", ["sanctioned load", "fixed charge", "read my bill", "understand my bill", "on my bill"],
     "**Sanctioned load** is the most power your connection is allowed to draw at once, in kW. You pay a fixed charge for it every month, even if you use nothing.\n\n"
     f"The rest of the bill is **units used** times the rate (₹{RETAIL_RATE:.2f}), plus taxes and surcharges. Solar cuts the units, not the fixed charge."),
    ("", "Is it good for the environment?", ["environment", "climate", "carbon", "co2", "pollution", "green", "recycle", "eco"],
     f"Yes. Each solar unit avoids about {CO2_KG_PER_UNIT:.2f} kg of CO₂, because less coal is burnt. So 10 kW avoids about {10 * UNITS_PER_KW_YEAR * CO2_KG_PER_UNIT / 1000:.0f} tonnes a year.\n\n"
     "Making panels does use energy, but they give back far more over their life. At the end, they should go to an e-waste recycler, not the bin. Ask the installer who will take them."),
]

PROJECT = [
    ("About", "What problem are you solving?", ["problem statement", "problem 10", "what problem", "which problem", "problem are you", "problem you", "problem does", "the challenge", "theme"],
     "We're working on **Problem 10: Rooftop Solar Feasibility and Community Decision Support**, at Code4Climate.\n\n"
     "Here is how we understand it. Apartment roofs sit empty, but a roof shared by many families raises two hard questions:\n\n"
     "1. **Feasibility:** will it work on *our* roof? How big, how much power, how much money?\n"
     "2. **Decision:** how do we *all* agree? One family's doubt about leaks, cost or fairness can stop everyone.\n\n"
     "Many solar tools answer only the first, for a single house. We try to answer both."),
    ("About", "What is your solution?", ["your solution", "solution", "what is solar sabha", "what is solarsabha", "solarsabha", "solar sabha", "this website", "this site", "this app", "this project", "your project", "what does it do"],
     "**Solar Sabha** takes a building from *\"will it work?\"* to *\"let's do it\"*, and looks after the plant afterwards:\n\n"
     "1. **See it:** paste a Google Maps link and see your real street in 3D, with and without panels.\n2. **Measure it:** outline your roof and get the kW, units and panels.\n3. **Work out the money:** subsidy, payback and each flat's share.\n"
     "4. **Agree on it:** I write meeting speeches and messages, and answer worries. With the live AI on, I can do it in 19 languages.\n5. **Trust it:** real societies that did it, with sources, and one where it went wrong.\n6. **Look after it:** live dust and rain tell you the best day to clean."),
    ("About", "What makes it different?", ["different", "unique", "original", "better than", "innovation", "innovative", "special", "competitor", "new about", "why is this"],
     "- It's built for **buildings that decide together**, not for one house owner.\n- It shows **your own street**, from real map data, not a stock picture.\n- It helps with the **people** side: speeches, messages and answers to objections.\n"
     "- It stays useful **after** the panels go up, with the cleaning alert.\n- It's **honest**: it shows sources, marks guesses as guesses, and includes a society whose bill went up."),
    ("About", "How accurate is it?", ["accurate", "accuracy", "reliable", "trust", "correct", "where do you get", "data source", "sources", "real data"],
     "They're good estimates, not a quotation. What we use:\n\n- **Rates:** the official KERC tariff order\n- **Sunlight:** PVGIS, from the European Commission\n- **Buildings:** OpenStreetMap. Many heights are guessed, and we say how many.\n"
     "- **Weather and dust:** live from Open-Meteo, with a published dust model\n- **Societies:** news reports, each one linked\n\nOur own assumptions are labelled on the page. Always get a site visit and three quotes before deciding."),
    ("About", "Show a QR code for my phone", ["qr", "qr code", "scan"],  # the chat draws the code itself: see share.py
     "Ask me for a **QR code** and I'll draw one that opens this site on a phone."),
    ("", "What are its limits?", ["limitation", "limitations", "limits", "weakness", "can't do", "cannot do", "not do", "shortcoming"],
     "We'd rather tell you:\n\n- We match solar to use **by month**. Real rules look at the time of day, so buildings that use most power in the evening would save less.\n- The 3D view needs the building to be drawn on **OpenStreetMap**, and guesses many heights.\n"
     "- It doesn't check **shade from nearby buildings** on your marked roof, or how strong the roof is.\n- Dust readings are for an area, not your street.\n- It can't replace an engineer's visit."),
    ("", "Who made this?", ["who made", "who built", "who created", "developer", "your team", "the team", "creator", "hackathon", "code4climate", "christ"],
     "A student team built Solar Sabha for **Code4Climate** (AAVARTAN 2026), a 24-hour hackathon at CHRIST University, Bengaluru, on 16 and 17 December 2026."),
    ("", "What is it built with?", ["technology", "tech stack", "built with", "built using", "which language", "programming", "python", "code", "streamlit", "how was it made"],
     "- **Python and Streamlit** for the pages and all the sums\n- **three.js** for the 3D view\n- **OpenStreetMap, Esri and Open-Meteo** for maps, satellite pictures and weather\n- **An AI** (Gemini or Claude), when a key is connected, for open questions\n\n"
     "AI tools also helped us write the code. Automatic tests check the sums."),
    ("", "Can it grow to other cities?", ["scale", "scalable", "scalability", "other cities", "other city", "whole india", "other states", "future", "next step", "what's next", "expand"],
     "Yes. The 3D view, roof map, weather and dust already work across India, wherever the buildings have been mapped.\n\n"
     "**What each city needs:** its own electricity rate and sunlight figures. Today those are Bengaluru's, so money figures elsewhere are rougher.\n\n"
     "**Next we'd like to add:** rates for each state, saved plans that a whole society can open and vote on, and readings from real plants to check our estimates."),
    ("", "Who is it for?", ["who is it for", "who can use", "target", "users", "audience", "who should use"],
     "Anyone in a shared building: a resident with the idea, a committee member who has to answer questions, or a neighbour who isn't sure. You don't need to know anything about solar, and you don't need an account."),
    ("", "Is it free? Is my data safe?", ["free to use", "is it free", "privacy", "my data", "data safe", "sign up", "login", "account"],
     "It's free, with no sign-up, and we don't store your chat or roof in a database. A place you look up is remembered on the server for up to a day, without your name, so it opens faster.\n\n"
     "To work, some things do go out: a place you type goes to map services, its rough position to a weather service, and typed questions may go to an AI. So please don't type personal details here."),
    ("", "How do I use this site?", ["how to use", "how do i use", "where do i start", "where to start", "guide me", "get started", "first step"],
     "A good first five minutes:\n\n1. **See it in 3D:** paste your building's Google Maps link and press *With solar*.\n2. **Measure your roof:** outline it to get the kW.\n3. **Ask me:** *payback for 60 kW with 40 flats*, with your own numbers.\n"
     "4. **Real examples:** see what similar societies saved.\n5. **Ask me** for a WhatsApp message, and send it to your group."),
    ("", "Why this problem?", ["why did you choose", "why this problem", "why did you pick", "why does it matter", "why is this important", "motivation", "inspired"],
     "Because the roof is already there, and so is the sun. What's often missing is a way for many families to look at the same facts and decide.\n\n"
     "A single house needs one person to say yes. An apartment needs a whole meeting to. That gap is what Problem 10 is about, and what we built for."),
    ("", "Is it live data?", ["real time", "real-time", "live data", "is it live", "updated", "up to date", "latest data"],
     "Some of it:\n\n- **Live:** weather, rain, dust and air quality, and the map of any place you look up.\n"
     "- **Fixed:** electricity rates, sunlight by month and the society examples. Each shows where it came from.\n- **Made up, and labelled:** the sample 20-flat building, and the dusty-spell demo."),
    ("", "What is the cleaning alert?", ["dust alert", "cleaning alert", "alert work", "soiling", "best day to clean", "when to clean", "when should we clean", "how often"],
     "It tells you when dust is costing enough to be worth a clean.\n\n1. It reads **live dust and rain** for your address.\n2. You add what's around your building and when you last cleaned.\n"
     "3. It works out the **power lost**, and picks the best day. If good rain is coming, it says to wait.\n4. You add that day to your calendar.\n\nOpen it from the **Cleaning alert** button."),
    ("", "Show me real examples", ["real example", "examples", "case study", "case studies", "south city", "who has done", "any society", "other societies", "proof", "success stor"],
     "**L&T South City, Bengaluru** is our main one: 500 kW for 1,998 flats, about ₹50 lakh saved a year (reported by Mercom India as an estimate).\n\n"
     "Others include SNN Raj Greenbay in Electronic City (342 kW), Godrej Infinity in Pune (400 kW), Kalpataru Riverside in Navi Mumbai (300 kW), and a small Chennai block whose bill went **up**. See **Real examples** for all of them, with links."),
    ("", "How will it make money?", ["earn money from this", "business model", "make money from this", "revenue", "monetise", "monetize", "will you charge"],
     "Today it's a free student project, and we haven't settled on a business model. The helpful part, knowing whether your roof works, should stay free for residents."),
]

MORE = [*BASICS, *PROJECT, *SMALL_TALK]
