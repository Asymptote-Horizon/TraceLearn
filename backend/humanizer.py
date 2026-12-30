"""Text-manipulation indicators: hidden characters, tortured phrases and glossary drift.

Deterministic and offline. It never claims authorship and never returns a probability.
Absence of indicators does not show that text was written by a person.
"""
import json
import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

MIN_WORDS = 20
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
JOINERS = {"\u200c", "\u200d"}


@dataclass(frozen=True)
class Input:
    text: str
    prior_draft: str | None
    glossary: tuple[str, ...] = ()
    code: bool = False


@dataclass(frozen=True)
class Output:
    rewrite_indicators: list[str]
    confidence: float | None
    limitations: list[str]
    level: str = "none"
    findings: list[dict] = field(default_factory=list)
    types_found: int = 0
    types_checked: int = 1


@lru_cache(maxsize=1)
def _terms():
    return json.loads(Path(__file__).with_name("humanizer_terms.json").read_text(encoding="utf8"))


def _script(ch):
    name = unicodedata.name(ch, "")
    for s in ("LATIN", "CYRILLIC", "GREEK"):
        if name.startswith(s):
            return s
    return None


def _hidden(text):
    """Invisible format characters and words that mix Latin with Cyrillic or Greek letters."""
    found = []
    for i, ch in enumerate(text):
        if unicodedata.category(ch) != "Cf" or (i == 0 and ch == "\ufeff"):
            continue
        near = text[max(0, i - 1):i] + text[i + 1:i + 2]
        if ch in JOINERS and not any(c.isascii() and c.isalpha() for c in near):
            continue  # joiners are normal in emoji and in several scripts
        found.append(dict(kind="hidden-character", where=i, detail="U+%04X %s" % (ord(ch), unicodedata.name(ch, "format character"))))
    for m in WORD.finditer(text):
        scripts = {_script(c) for c in m.group()} - {None}
        if "LATIN" in scripts and len(scripts) > 1:
            found.append(dict(kind="lookalike-letters", where=m.start(), detail="Word mixes " + " and ".join(sorted(scripts)).lower() + " letters"))
    return found


def _tortured(words):
    found = []
    for phrase, expected in _terms()["tortured_phrases"].items():
        p = phrase.split()
        for i in range(len(words) - len(p) + 1):
            if words[i:i + len(p)] == p:
                found.append(dict(kind="tortured-phrase", where=i, detail="'%s' (standard term: '%s')" % (phrase, expected)))
    return found


def _drift(words, glossary):
    syn = _terms()["synonyms"]
    found = []
    for term in glossary:
        t = term.lower().split()
        if len(t) < 2:
            continue
        for i in range(len(words) - len(t) + 1):
            window = words[i:i + len(t)]
            if window == t:
                continue
            swaps = [(w, g) for w, g in zip(window, t) if w != g and w in syn.get(g, [])]
            if swaps and len(swaps) + sum(w == g for w, g in zip(window, t)) == len(t):
                found.append(dict(kind="glossary-drift", where=i, detail="'%s' where the course term is '%s'" % (" ".join(window), term)))
    return found


def run(request: Input) -> Output:
    text = request.text or ""
    words = [w.lower() for w in WORD.findall(text)]
    limits = ["Indicators are cues for a reviewer, not proof. Absence of indicators does not mean the text was written by a person.",
              "Non-native writers and templates can trigger word-level cues. Ask the student before drawing a conclusion."]
    findings = _hidden(text)
    short = len(words) < MIN_WORDS
    if request.code:
        types_checked = 1
        limits.append("Word-level checks skipped for code submissions; only hidden and lookalike character checks ran.")
    elif short:
        types_checked = 1
        limits.append("Word-level checks skipped: fewer than %d words." % MIN_WORDS)
    else:
        types_checked = 3
        glossary = tuple(request.glossary) or tuple(_terms()["glossary"])
        tortured = _tortured(words)
        spots = {f["where"] for f in tortured}
        findings += tortured + [f for f in _drift(words, glossary) if f["where"] not in spots]  # one phrase, one finding
    kinds = {f["kind"].replace("lookalike-letters", "hidden-character") for f in findings}
    types_found = len(kinds)
    level = "none" if not kinds else "low" if len(kinds) == 1 else "medium"
    if not findings and (not text.strip() if request.code else short):
        level = "insufficient"
    names = {"hidden-character": "Hidden or lookalike characters", "tortured-phrase": "Tortured phrases", "glossary-drift": "Glossary drift"}
    indicators = []
    for k in names:
        hits = [f for f in findings if f["kind"] == k or (k == "hidden-character" and f["kind"] == "lookalike-letters")]
        if hits:
            indicators.append("%s: %d found. Example: %s." % (names[k], len(hits), hits[0]["detail"]))
    return Output(indicators, None, limits, level, findings, types_found, types_checked)
