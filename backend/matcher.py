"""Baseline record matcher (standard library only).

Scores a pair of business records in [0, 1] from name and address similarity.
Swap `score_pair` for a trained model later without changing the server.
"""
import re
import unicodedata
from difflib import SequenceMatcher

ABBREVIATIONS = {
    "corporation": "corp", "limited": "ltd", "private": "pvt", "company": "co",
    "incorporated": "inc", "road": "rd", "street": "st", "avenue": "ave",
    "and": "", "the": "",
}


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text or "")).casefold()
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("&", " ")
    tokens = re.findall(r"\w+", text)
    return [ABBREVIATIONS.get(t, t) for t in tokens if ABBREVIATIONS.get(t, t)]


def _similarity(a, b):
    ta, tb = normalize(a), normalize(b)
    if not ta or not tb:
        return None
    seq = SequenceMatcher(None, " ".join(ta), " ".join(tb)).ratio()
    sa, sb = set(ta), set(tb)
    jac = len(sa & sb) / len(sa | sb)
    return 0.5 * seq + 0.5 * jac


def score_pair(a, b, name_weight=0.7):
    """Similarity of two records (dicts with business_name/business_address)."""
    name = _similarity(a.get("business_name"), b.get("business_name"))
    if name is None:
        return 0.0
    addr = _similarity(a.get("business_address"), b.get("business_address"))
    if addr is None:
        return name
    return name_weight * name + (1 - name_weight) * addr
