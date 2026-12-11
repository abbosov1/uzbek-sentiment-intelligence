"""Conservative text representation, separate from the duplicate grouping key."""

import re
import unicodedata

# Preserve quotation marks outside words. For O/G use the base tokenizer's spelling.
MARKS = "'‘’ʻʼ`´"
AFTER_OG = re.compile(rf"(?<=[OoGg])[{MARKS}](?=[^\W\d_])")
INSIDE_WORD = re.compile(rf"(?<=[^\W\d_])[{MARKS}](?=[^\W\d_])")
LATIN = re.compile(r"[A-Za-z\u00C0-\u024F]")
CYRILLIC = re.compile(r"[\u0400-\u052F]")


def normalize(text):
    text = " ".join(unicodedata.normalize("NFC", text).split())
    # Apply the general rule first, then disambiguate the O/G letter.
    return AFTER_OG.sub("‘", INSIDE_WORD.sub("’", text))


def script_of(text):
    latin, cyrillic = bool(LATIN.search(text)), bool(CYRILLIC.search(text))
    if latin and cyrillic:
        return "mixed"
    if latin:
        return "latin"
    return "cyrillic" if cyrillic else "undetermined"
