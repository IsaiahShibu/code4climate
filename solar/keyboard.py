"""An on-screen keyboard for every language Sabha speaks.

Indian scripts sit in Unicode in matching blocks: KA is always 0x15 places after
the start of its block, whichever the script. So we list the places once and
build each script's keys from them.
"""

import unicodedata
from pathlib import Path

import streamlit as st

BLOCKS = {"Devanagari": 0x900, "Bengali": 0x980, "Gurmukhi": 0xA00, "Gujarati": 0xA80, "Odia": 0xB00,
          "Tamil": 0xB80, "Telugu": 0xC00, "Kannada": 0xC80, "Malayalam": 0xD00}
VOWELS, LETTERS, SIGNS, DIGITS = range(0x05, 0x15), range(0x15, 0x3A), [*range(0x3E, 0x4D), 0x01, 0x02, 0x03, 0x4D], range(0x66, 0x70)
# Letters that are often joined, written in Devanagari and moved to each script.
JOINED = "क्ष ज्ञ त्र श्र प्र क्र ग्र स्त स्थ स्व न्त न्द क्क च्च ट्ट त्त द्द न्न प्प म्म ल्ल".split()
EXTRA = {
    "Devanagari": "ज़ ड़ ढ़ फ़ ॐ ।",
    "Bengali": "ড় ঢ় য় ৎ ।",
    "Gurmukhi": "ੱ ੰ ਖ਼ ਗ਼ ਜ਼ ਫ਼ ੜ ਸ਼ ਲ਼ ੴ ।",
    "Odia": "ଡ଼ ଢ଼ ୟ ୱ ।",
    "Tamil": "ஃ க்ஷ ஸ்ரீ",
    "Malayalam": "ൗ ൺ ൻ ർ ൽ ൾ ന്റ ങ്ങ ഞ്ഞ ങ്ക ഞ്ച ണ്ട മ്പ",
    "Telugu": "ఱ",
    "Kannada": "",
    "Gujarati": "।",
}
RARE = {"DEVANAGARI LETTER SHORT E", "DEVANAGARI LETTER SHORT O", "DEVANAGARI VOWEL SIGN SHORT E", "DEVANAGARI VOWEL SIGN SHORT O",
        "DEVANAGARI LETTER NNNA", "DEVANAGARI LETTER LLLA"}
MARKS = "? ! . , ' \" ₹ % ( ) - / : @ + =".split()

SCRIPT_OF = {"Kannada": "Kannada", "Tulu": "Kannada", "Hindi": "Devanagari", "Marathi": "Devanagari", "Konkani": "Devanagari", "Tamil": "Tamil",
             "Telugu": "Telugu", "Malayalam": "Malayalam", "Bengali": "Bengali", "Gujarati": "Gujarati", "Punjabi": "Gurmukhi", "Odia": "Odia"}
LATIN = [list("qwertyuiop"), list("asdfghjkl"), list("zxcvbnm")]
ACCENTS = {"English": "", "Spanish": "ñ á é í ó ú ü ¿ ¡", "French": "é è ê ë à â ç ù û ü î ï ô œ « »", "German": "ä ö ü ß"}
ARABIC = "ض ص ث ق ف غ ع ه خ ح ج د ش س ي ب ل ا ت ن م ك ط ئ ء ؤ ر ى ة و ز ظ ذ أ إ آ لا".split()
URDU = "ا آ ب پ ت ٹ ث ج چ ح خ د ڈ ذ ر ڑ ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن ں و ؤ ہ ھ ء ی ئ ے".split()
HIRAGANA = "あ い う え お か き く け こ さ し す せ そ た ち つ て と な に ぬ ね の は ひ ふ へ ほ ま み む め も や ゆ よ ら り る れ ろ わ を ん".split()
HIRAGANA_MORE = "が ぎ ぐ げ ご ざ じ ず ぜ ぞ だ ぢ づ で ど ば び ぶ べ ぼ ぱ ぴ ぷ ぺ ぽ ゃ ゅ ょ っ ぁ ぃ ぅ ぇ ぉ".split()
KANJI = "太陽光 電気 発電 屋上 料金 管理組合 住民 費用 円 年 月 日".split()


def real(code):
    """The character at this place, or None where the script has none."""
    name = unicodedata.name(chr(code), "")
    return chr(code) if name and name not in RARE else None


def moved(text, start):
    """Text in Devanagari, moved to another script, or None if a letter is missing there."""
    letters = [real(start + ord(letter) - BLOCKS["Devanagari"]) for letter in text]
    return "".join(letters) if all(letters) else None


def indian_pages(script):
    start = BLOCKS[script]
    def keys(places):
        return [real(start + place) for place in places if real(start + place)]

    joined = [word for word in (moved(word, start) for word in JOINED) if word]
    return {
        "Letters": keys(LETTERS),
        "Vowels": keys(VOWELS),
        "Signs": keys(SIGNS),
        "Joined": list(dict.fromkeys(joined + EXTRA[script].split())),
        "123": keys(DIGITS) + list("1234567890") + MARKS,
    }


def keyboard_for(language):
    """The pages of keys for a language named as in languages.py, such as "ಕನ್ನಡ (Kannada)"."""
    name = language.split("(")[-1].rstrip(")")
    numbers = list("1234567890") + MARKS
    if name in SCRIPT_OF:
        return indian_pages(SCRIPT_OF[name])
    if name == "Arabic":
        return {"حروف": ARABIC, "123": list("٠١٢٣٤٥٦٧٨٩") + numbers[:10] + ["؟", "،", *MARKS]}
    if name == "Urdu":
        return {"حروف": URDU, "123": list("۰۱۲۳۴۵۶۷۸۹") + numbers[:10] + ["؟", "،", "۔", *MARKS]}
    if name == "Japanese":
        shift = ord("ア") - ord("あ")  # katakana sits a fixed distance after hiragana
        return {"あ": HIRAGANA, "が": HIRAGANA_MORE, "ア": [chr(ord(k) + shift) for k in HIRAGANA], "ガ": [chr(ord(k) + shift) for k in HIRAGANA_MORE] + ["ー"],
                "漢字": KANJI, "123": numbers + ["、", "。", "「", "」"]}
    return {"abc": [key for row in LATIN for key in row] + ACCENTS[name].split(), "ABC": [key.upper() for row in LATIN for key in row] + [a.upper() for a in ACCENTS[name].split() if a.upper() != "SS"], "123": numbers}


_KEYBOARD = st.components.v2.component(
    "solar_keyboard",
    html="""
<button class="open" aria-expanded="false"></button>
<div class="board" hidden>
  <div class="pages" role="tablist"></div>
  <div class="keys"></div>
  <div class="last"><button data-do="delete" aria-label="Delete the last letter">⌫</button><button data-do="space" aria-label="Space">␣</button><button data-do="send">Send</button></div>
</div>
""",
    css="""
* { box-sizing: border-box; }
button { font: 600 14px "Anek Latin", system-ui; border: 0; border-radius: 8px; cursor: pointer; background: #24504A; color: #F4FBF9; }
button:hover { background: #32685F; } button:active { background: #FBBF24; color: #0B2B28; }
button:focus-visible { outline: 3px solid #FBBF24; outline-offset: 1px; }
.open { width: 100%; min-height: 38px; background: transparent; border: 1px solid #5E8C84; }
.board { margin-top: 8px; }
.pages { display: flex; gap: 4px; margin-bottom: 6px; } .pages button { flex: 1; min-height: 36px; padding: 0 2px; }
.pages button[aria-selected="true"] { background: #FBBF24; color: #0B2B28; }
.keys { display: grid; grid-template-columns: repeat(auto-fill, minmax(34px, 1fr)); gap: 4px; max-height: 214px; overflow-y: auto; }
.keys button { min-height: 40px; padding: 0 2px; font-size: 18px; font-weight: 500;
  font-family: "Anek Kannada", "Anek Devanagari", "Anek Tamil", "Anek Telugu", "Anek Malayalam", "Anek Bangla", "Anek Gujarati", "Anek Gurmukhi", "Anek Odia", "Anek Latin", system-ui; }
.keys button.wide { grid-column: span 2; }
.keys.latin { grid-template-columns: repeat(10, 1fr); } .keys.latin button:nth-child(11), .keys.latin button:nth-child(20) { grid-column-start: 1; }  /* rows as on a normal keyboard */
@media (max-height: 800px) { .keys { max-height: 172px; } }
.last { display: flex; gap: 4px; margin-top: 6px; } .last button { min-height: 42px; font-size: 16px; padding: 0 16px; }
.last [data-do="space"] { flex: 1; } .last [data-do="send"] { background: #FBBF24; color: #0B2B28; }
""",
    js=(Path(__file__).parent / "keyboard.js").read_text(),
)


def on_screen_keyboard(language):
    """Show the keyboard button. The keys type into Sabha's question box."""
    _KEYBOARD(key="keyboard", data={"language": language, "pages": list(keyboard_for(language).items())})  # a list, because JavaScript would put "123" first
