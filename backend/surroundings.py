"""Reads a description of a building's surroundings and judges how dusty it is.

It looks for things that are known to raise dust, checks the words around them
("heavy", "far away", "no"), and adds up their effect. 1 means ordinary air, 3
means three times the dust. How much each thing counts is our own assumption.
"""

import re

# What it is, the words for it (also in Kannada, Hindi and their Roman spellings), how much dust it adds
DUSTY = [
    ("building or metro work", r"construct\w*|building work|demoli\w*|excavat\w*|metro|renovat\w*|cement|concrete|drilling|digging|nirman|kattada|ಕಟ್ಟಡ|ಮೆಟ್ರೋ|निर्माण|मेट्रो", 2.0),
    ("a quarry, kiln or factory", r"quarry|quarries|kiln|stone crush\w*|crusher|factory|factories|industr\w*|power plant|foundry|karkhana|ಕಾರ್ಖಾನೆ|कारखाना|फैक्ट्री", 2.0),
    ("a dirt road or bare ground", r"dirt road|mud road|unpaved|kachcha|kaccha|untarred|bare ground|open ground|playground|empty plot|vacant|potholes?|ಮಣ್ಣಿನ ರಸ್ತೆ|कच्ची सड़क", 1.3),
    ("traffic", r"traffic|highway|main road|ring road|busy road|flyover|junction|signal|trucks?|lorr(?:y|ies)|buses|bus stand|vehicles?|ಟ್ರಾಫಿಕ್|ಹೆದ್ದಾರಿ|ट्रैफिक|हाईवे", 1.0),
    ("burning", r"burn\w*|garbage|landfill|dump\w*|smoke|smoky|bonfire|ಕಸ|कचरा", 0.8),
    ("farm fields", r"farms?|farmland|fields?|plough\w*|harvest\w*|ಹೊಲ|खेत", 0.6),
    ("trees and flowers", r"trees?|flower\w*|pollen|leaves|leafy|gulmohar|ಮರ\w*|पेड़", 0.3),
    ("birds", r"birds?|pigeons?|crows?|droppings|ಪಕ್ಷಿ|ಪಾರಿವಾಳ|कबूतर|पक्षी", 0.3),
    ("sea air", r"sea|beach|coast\w*|ocean|salt\w*", 0.3),
]
CLEAN = [("a quiet or green area", r"quiet|calm|peaceful|parks?|lakes?|gated|low traffic|clean air|greenery|ನಿಶ್ಯಬ್ದ|शांत", 0.2)]
STRONG = r"heavy|heavily|very|huge|big|massive|lots?|constant\w*|24x7|next to|beside|right outside|in front|opposite|too much|tumba|bahut|ತುಂಬಾ|बहुत"
WEAK = r"little|light|small|some|far|away|distant|occasional\w*|sometimes|behind|minor|few"
NONE = r"no|not|without|never|isn't|aren't|stopped|finished|completed|over now"
TIPS = {
    "trees and flowers": "Trees can also shade the panels, so check between 9 AM and 3 PM.",
    "birds": "Bird droppings block whole cells and rain may not remove them, so look for spots even when the dust is low.",
    "sea air": "Salt sticks, so rinse with plain water more often.",
}


def read_surroundings(text):
    """(how many times the usual dust, what we noticed, tips) for a description."""
    factor, noticed, tips = 1.0, [], []
    for part in re.split(r"[,.;\n]|\band\b|\bbut\b|\bplus\b", text.lower()[:600]):
        strength = 1.5 if re.search(rf"\b(?:{STRONG})\b", part) else 0.5 if re.search(rf"\b(?:{WEAK})\b", part) else 1.0
        absent = re.search(rf"\b(?:{NONE})\b", part)
        for (name, words, dust), sign in [(thing, 1) for thing in DUSTY] + [(thing, -1) for thing in CLEAN]:
            if name in [seen for seen, _ in noticed] or not re.search(rf"(?<!\w)(?:{words})(?!\w)", part) or absent:
                continue
            if sign < 0 or (name == "traffic" and "low traffic" in part):
                factor -= 0 if name == "traffic" else dust
                if name == "traffic":
                    continue
            else:
                factor += dust * strength
            noticed.append((name, {1.5: "a lot", 1.0: "", 0.5: "a little"}[strength] if sign > 0 else ""))
            if name in TIPS:
                tips.append(TIPS[name])
    return min(max(round(factor, 1), 0.6), 6.0), noticed, tips
