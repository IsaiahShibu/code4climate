import unicodedata

import pytest

from frontend.components.keyboard import keyboard_for
from backend.languages import LANGUAGES


def every_key(language):
    return [key for keys in keyboard_for(language).values() for key in keys]


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_every_language_has_a_full_keyboard(language):
    keys = every_key(language)
    assert len(keys) > 50 and all(keys)
    assert "?" in keys and "1" in keys


@pytest.mark.parametrize("language, word", [
    ("ಕನ್ನಡ (Kannada)", "ಸೌರಶಕ್ತಿ"), ("ತುಳು (Tulu)", "ನಮಸ್ಕಾರ"), ("हिन्दी (Hindi)", "सौर ऊर्जा"), ("தமிழ் (Tamil)", "சூரிய சக்தி"),
    ("తెలుగు (Telugu)", "సౌర శక్తి"), ("മലയാളം (Malayalam)", "സൗരോർജ്ജം"), ("मराठी (Marathi)", "सोलर बिल किती"), ("কোন (Bengali)", "সৌর বিদ্যুৎ"),
    ("ગુજરાતી (Gujarati)", "સૌર ઊર્જા"), ("ਪੰਜਾਬੀ (Punjabi)", "ਸੂਰਜੀ ਊਰਜਾ"), ("ଓଡ଼ିଆ (Odia)", "ସୌର ଶକ୍ତି"), ("कोंकणी (Konkani)", "सोलार वीज"),
    ("اردو (Urdu)", "شمسی توانائی"), ("العربية (Arabic)", "الطاقة الشمسية"), ("日本語 (Japanese)", "たいようこう"), ("Deutsch (German)", "größe"),
    ("Español (Spanish)", "energía"), ("Français (French)", "énergie"), ("English", "solar"),
])
def test_a_real_word_can_be_typed(language, word):
    keys = set(every_key(language))
    missing = [letter for letter in unicodedata.normalize("NFC", word) if letter != " " and letter not in keys]
    assert not missing


def test_no_letters_from_another_script():
    kannada = [key for name, keys in keyboard_for("ಕನ್ನಡ (Kannada)").items() if name != "123" for key in keys]
    assert all("KANNADA" in unicodedata.name(letter) for key in kannada for letter in key)
