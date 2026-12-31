"""Shared corpus and serving transformations."""

import re
from functools import lru_cache

from fitrat import LanguageDetector

from ml.src.normalization import normalize, script_of

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<!\d)\+?998(?:[ ()-]*\d){9}(?!\d)")


# Bounded character conversion keeps long informal spellings linear in length.
_ALPHABET = dict(
    zip(
        "абвгғдеёжзийкқлмнопрстуўфхҳцчшщъыьэюя",
        (
            "a",
            "b",
            "v",
            "g",
            "g‘",
            "d",
            "e",
            "yo",
            "j",
            "z",
            "i",
            "y",
            "k",
            "q",
            "l",
            "m",
            "n",
            "o",
            "p",
            "r",
            "s",
            "t",
            "u",
            "o‘",
            "f",
            "x",
            "h",
            "ts",
            "ch",
            "sh",
            "shch",
            "’",
            "i",
            "",
            "e",
            "yu",
            "ya",
        ),
    )
)
_TRANSLATE = str.maketrans(
    _ALPHABET | {k.upper(): v.capitalize() for k, v in _ALPHABET.items()}
)
_INITIAL_E = re.compile(r"(^|[^А-Яа-яЁёҚқҒғҲҳЎў]|[аеёиоуўъьюяАЕЁИОУЎЪЬЮЯ])([Ее])")


def latinize(text):
    text = _INITIAL_E.sub(lambda m: m[1] + ("Ye" if m[2] == "Е" else "ye"), text)
    return text.translate(_TRANSLATE)


@lru_cache(maxsize=1)
def detector():
    return LanguageDetector()


def prepare(text):
    clean = normalize(PHONE.sub("[telefon]", EMAIL.sub("[email]", text)))
    script = script_of(clean)
    if not clean:
        return clean, "unknown", script
    label = detector().predict(clean)[0]
    language = {
        "__label__uz_lat": "uz",
        "__label__uz_cyr": "uz",
        "__label__rus": "ru",
    }.get(label, "unknown")
    if script == "mixed":
        language = "mixed"
    if language == "uz" and script == "cyrillic":
        clean = normalize(latinize(clean))
    return clean, language, script

def phone_review_text(original):
    """Supplement review evidence without modifying the prepared model text."""
    if script_of(original) != "cyrillic":
        return None
    without_phone = PHONE.sub(" ", original)
    if without_phone == original:
        return None
    clean, language, script = prepare(without_phone)
    # Match the local phone-free language policy; only existing Uzbek
    # Cyrillic normalization can supply this supplemental cue.
    return clean if language == "uz" and script == "cyrillic" else None
