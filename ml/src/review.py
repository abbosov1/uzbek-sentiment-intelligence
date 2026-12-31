"""Explain why a three-class prediction benefits from a human check."""

import re

CONTRAST = re.compile(r"\b(?:lekin|ammo|biroq|but|но|однако)\b", re.IGNORECASE)
NEGATION = re.compile(
    r"\b(?:yo[\x27‘’ʻʼ`´]q|йўқ|emas(?:man|san|miz|siz)?|\w*(?:madim|madi|maydi|magan))\b", re.IGNORECASE
)
MESSAGES = {
    "negation": "Matnda inkorli ifoda bor. Model uning ma’nosini xato baholashi mumkin.",
    "low_confidence": "Model ishonchi past. Sharhni tekshiring.",
    "mixed_script": "Matnda lotin va kirill aralashgan. Natijani tekshiring.",
    "language": "Matn tili bo‘yicha model ishonchi cheklangan.",
    "no_letters": "Matnda tahlil uchun yetarli harfli mazmun yo‘q.",
    "contrast": "Matnda qarama-qarshi fikr bo‘lishi mumkin. Har ikki qismini tekshiring.",
}


def review_reasons(text, language, script, confidence, threshold, *, cue_text=None):
    reasons = []
    if confidence < threshold:
        reasons.append("low_confidence")
    if script == "undetermined":
        reasons.append("no_letters")
    elif script == "mixed":
        reasons.append("mixed_script")
    elif language in {"ru", "unknown"}:
        reasons.append("language")
    if NEGATION.search(text) or (cue_text and NEGATION.search(cue_text)):
        reasons.append("negation")
    if CONTRAST.search(text) or (cue_text and CONTRAST.search(cue_text)):
        reasons.append("contrast")
    return reasons
