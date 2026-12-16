"""The question helper: ready-made answers, and live answers from Claude (an AI).

The ready-made answers need no internet. The AI gets the same facts, so both
use the numbers in numbers.py.
"""

import re

import anthropic

from solar.numbers import (
    AI_MODEL,
    CEILING_COOLER_C,
    COST_PER_KW,
    ELECTRICITY_TAX,
    FIXED_CHARGE_PER_KW,
    GRUHA_JYOTHI_UNITS,
    MIN_SHARED_PLANT_KW,
    MONTHLY_UNITS_PER_KW,
    PARKING_BAY_M2,
    PENSION_SURCHARGE,
    PLANT_LIFE_YEARS,
    RETAIL_RATE,
    ROOF_HEAT_CUT,
    ROOF_M2_PER_KW,
    SURPLUS_RATE,
    UNITS_PER_KW_YEAR,
)

BEST_MONTH, WORST_MONTH = max(MONTHLY_UNITS_PER_KW), min(MONTHLY_UNITS_PER_KW)  # March and July

# Each one: group, question, words that point to it, answer.
READY = [
    ("Good to know", "Is my building good for solar?", ["good for", "suitable", "enough space", "how much space", "how many panels"],
     f"You need open roof with no shade from about 9 AM to 3 PM. Every **{ROOF_M2_PER_KW} m²** fits about 1 kW, which makes "
     f"about **{UNITS_PER_KW_YEAR / 12:.0f} units a month** in Bengaluru.\n\nTry **Measure your roof** on this page to check your own building."),
    ("Good to know", "How does it cut my bill?", ["bill", "save", "saving", "rate", "tariff"],
     f"Every solar unit you use is one you don't buy at **₹{RETAIL_RATE:.2f}**. Units left over at the end of the month are sold to BESCOM "
     f"for only about **₹{SURPLUS_RATE:.2f}**, so solar helps most when you use it yourself.\n\nThe fixed charge on your bill stays."),
    ("Good to know", "I already get free power. Is it useful?", ["free power", "free electricity", "gruha", "jyothi"],
     f"If your flat gets up to {GRUHA_JYOTHI_UNITS} free units under Gruha Jyothi, your own saving will be small. The building can still "
     "gain, because lifts, pumps and common lights are on a separate bill that everyone shares."),
    ("Good to know", "Can parking have panels too?", ["parking", "car park", "carport"],
     f"Yes, on a raised steel roof. One parking bay is about {PARKING_BAY_M2} m², so it fits a little over 1 kW and keeps the cars in shade.\n\n"
     "Ask BESCOM first whether your parking roof qualifies, and have an engineer design the frame for wind."),
    ("Fix a problem", "My neighbours don't agree", ["agree", "neighbour", "neighbor", "against", "convince", "association", "permission", "vote"],
     "1. Ask each person what worries them: leaks, looks, cost or fairness.\n"
     "2. Measure the roof here and share the result, so everyone talks about the same numbers.\n"
     "3. Invite someone from a building that already has solar.\n"
     "4. Put one clear proposal to a vote at an association meeting, and write down how the power will be shared.\n\n"
     "A shared roof or car park needs the association's permission."),
    ("Fix a problem", "Part of our roof is shaded", ["shade", "shadow", "tree", "tank", "tall building"],
     "1. Note which parts are shaded between 9 AM and 3 PM. Check again in December, when shadows are longest.\n"
     "2. Leave those parts empty. Even a little shade on one panel can pull down others wired with it.\n"
     "3. Ask the installer about small inverters or optimisers on each panel, which limit that loss.\n"
     "4. Use the parking area if the roof is too shaded."),
    ("Fix a problem", "Our panels make less power", ["less power", "low", "dropped", "not working", "stopped", "fault", "dust", "dirty", "clean"],
     f"1. **Check the month.** It's normal for 1 kW to make about {WORST_MONTH:.0f} units in July but {BEST_MONTH:.0f} in March.\n"
     "2. **Look for dust or bird droppings** and have the panels cleaned early in the morning, when they're cool.\n"
     "3. **Look for new shade**, such as a grown tree or a new tank.\n"
     "4. **Read the inverter's screen.** Note any red light or error code and call your installer.\n\n"
     "Don't open the inverter or touch the wiring: it can be live even when the mains is off."),
    ("Fix a problem", "No power during a power cut", ["power cut", "outage", "current goes", "no current", "backup", "battery"],
     "That's normal. Ordinary rooftop solar switches off in a power cut, so it can't send power into lines that people may be repairing.\n\n"
     "To keep lights or a lift running you need a battery and an inverter made for backup. Ask the installer to price this separately."),
    ("Fix a problem", "Will the roof leak?", ["leak", "water", "waterproof", "crack", "damage", "weight"],
     "It shouldn't, if it's fitted properly. Before work starts:\n\n"
     "1. Have an engineer check that the roof can carry the weight and the wind load.\n"
     "2. Fix old cracks and waterproofing first.\n"
     "3. Ask for a frame that doesn't drill through the waterproofing, or for sealed fixings.\n"
     "4. Get the installer's promise to repair leaks in writing."),
]

RULES = """You are the question helper on SolarSabha, a student project that helps people in Bengaluru apartments decide about solar on their shared roof and parking.

Answer in the language the person writes in. Use simple words, because many readers are not technical. Keep it under 150 words, with short numbered steps when there is something to do.

When someone describes a problem, say the most likely cause, what they can safely check, and who to call. If you can't tell without one more detail, ask for it.

Take figures only from the facts below. If a figure isn't there, say you don't have it and who would know, such as BESCOM, the installer or the association. Say when a figure is an estimate. Rules and prices change, so tell people to confirm before they sign or pay.

Electricity and roofs can kill. Never guide anyone through opening an inverter, touching wiring or climbing an unsafe roof. Send them to a licensed electrician or the installer. For fire, sparks or shock, tell them to keep away and call 112 first.

Panels don't protect a building from lightning: the plant needs its own lightning arrester and earthing.

Stay on solar, electricity bills and how a building decides together. For anything else, say kindly that you only help with those."""


def facts():
    """Our own numbers, written out for the AI."""
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    by_month = ", ".join(f"{name} {units:.0f}" for name, units in zip(months, MONTHLY_UNITS_PER_KW))
    lines = [
        f"BESCOM home rate 2026-27: Rs {RETAIL_RATE:.2f} a unit, plus Rs {FIXED_CHARGE_PER_KW} a month per kW of sanctioned load (checked on the official KERC order).",
        f"Also on the bill: pension surcharge Rs {PENSION_SURCHARGE} a unit and {ELECTRICITY_TAX:.0%} tax (from a third-party summary, not confirmed).",
        f"Units left over at the end of the month earn about Rs {SURPLUS_RATE:.2f} each (our reading of the KERC 2026 rules).",
        f"1 kW makes about {UNITS_PER_KW_YEAR:.0f} units a year in Bengaluru (PVGIS estimate). By month: {by_month}.",
        f"1 kW needs about {ROOF_M2_PER_KW} m2 of roof without shade from 9 AM to 3 PM. One parking bay is about {PARKING_BAY_M2} m2.",
        f"Flats can share one plant of {MIN_SHARED_PLANT_KW} kW or more (KERC 2026 rules).",
        f"A plant costs very roughly Rs {COST_PER_KW:,} per kW before any subsidy (one seller's estimate).",
        f"Panels are planned for {PLANT_LIFE_YEARS} years.",
        f"Gruha Jyothi homes can get up to {GRUHA_JYOTHI_UNITS} units free, so solar saves them much less.",
        f"Panels can cut daytime heat reaching the roof by about {ROOF_HEAT_CUT:.0%} and cool the ceiling by up to {CEILING_COOLER_C} C (measured in San Diego, not Bengaluru).",
        "A shared roof or car park needs the association's permission. BESCOM must confirm that a parking roof qualifies.",
        "This page has: Measure your roof (satellite map), a 3D block, a with and without solar comparison, and a month-by-month bill.",
    ]
    answers = [f"Q: {question}\nA: {answer}" for _, question, _, answer in READY]
    return "Facts:\n- " + "\n- ".join(lines) + "\n\nAnswers already on the page:\n\n" + "\n\n".join(answers)


def ready_answer(question):
    """The ready-made answer that fits best, or None.

    Longer matches count for more, so "power cut" beats "stopped".
    """
    text = question.lower()
    best, best_score = None, 0
    for _, title, words, answer in READY:
        score = 1000 if text == title.lower() else sum(len(word) for word in words if re.search(rf"\b{word}", text))
        if score > best_score:
            best, best_score = answer, score
    return best


class AIUnavailable(Exception):
    """The AI can't answer now: no key, no internet, or the service is busy."""


def ask_ai(messages, api_key=None):
    """Send the chat to Claude and hand back the answer piece by piece.

    `messages` is a list of {"role": "user" or "assistant", "content": text}.
    Without `api_key`, the package looks for a key or sign-in on this computer.
    """
    try:
        client = anthropic.Anthropic(api_key=api_key, timeout=60)
        with client.beta.messages.stream(
            model=AI_MODEL,
            max_tokens=3000,  # room for thinking as well as the short answer
            output_config={"effort": "low"},  # simple questions, so answer quickly
            system=f"{RULES}\n\n{facts()}",
            messages=messages,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",  # if this model declines, another one may answer
        ) as stream:
            yield from stream.text_stream
            if stream.get_final_message().stop_reason == "refusal":
                yield "Sorry, I can't help with that one. Ask me about solar, your bill or your building."
    except TypeError as problem:  # how the package says that no key was found
        raise AIUnavailable("no key") from problem
    except anthropic.APIError as problem:  # wrong key, no credit, busy or no internet
        raise AIUnavailable(type(problem).__name__) from problem
