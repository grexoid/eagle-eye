"""Tokenising and stemming shared by vocabulary and text matching.

Everything is compared case-insensitively on stems, so "Grasslands", "grassland" and
"GRASSLAND" are one token, and "irrigated" / "irrigation", "fertilised" / "fertilization"
meet. `lemma` is kept as the name of the normal form used throughout.
"""

import re
from functools import lru_cache
from typing import NamedTuple

import snowballstemmer

_LINE_END = re.compile(r"[.!?:;][\"'”’)\]]*$")
_LIST_OR_HEADING = re.compile(r"[-•*–·▪]\s|\d+[.)]\s|#")


def soft_wraps(text: str) -> frozenset[int]:
    """Positions of the line breaks that only wrap a sentence (text copied from a PDF or a hard-wrapped file).

    A sentence runs on to its next full stop (or "!", "?", ":", ";"), even across lines and even if that
    full stop belongs to an abbreviation: a wrong join does less harm than a cut through the middle of a
    sentence. So a line break is a wrap unless the line ends like a sentence, a blank line follows, or the
    next line starts a list item or a Markdown heading (or the line itself is one).
    """
    wraps = set()
    for m in re.finditer(r"\n", text):
        line = text[text.rfind("\n", 0, m.start()) + 1 : m.start()].strip()
        nxt = text[m.end() :].lstrip(" \t\r")
        if not line or not nxt or nxt[0] == "\n" or _LINE_END.search(line):
            continue
        if line.startswith("#") or _LIST_OR_HEADING.match(nxt):
            continue
        if _LIST_OR_HEADING.match(line) and nxt[0].isupper():
            continue  # a list item is a unit of its own; only a lower case line continues it
        wraps.add(m.start())
    return frozenset(wraps)


_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"(\[])|\n+")


def sentence_spans(text: str) -> list[tuple[int, int]]:
    """(start, end) of the sentences. A line break that only wraps a sentence does not end it."""
    wraps = soft_wraps(text)
    spans, start = [], 0
    for m in _SENTENCE_BREAK.finditer(text):
        if m.group() == "\n" and m.start() in wraps:
            continue
        spans.append((start, m.start()))
        start = m.end()
    spans.append((start, len(text)))
    return [s for s in spans if s[1] > s[0]]


# Hyphens and punctuation separate tokens, so "Grass-Like" and "grass like" match alike.
_WORD = re.compile(r"[^\W_]+")

_STEMMER = snowballstemmer.stemmer("english")
_IRREGULAR = {"leaves": "leaf", "mown": "mow", "lichens": "lichen", "algae": "algae", "analyses": "analysis"}
_BRITISH = re.compile(r"is(e|ed|es|ing|ation|ations|er|ers)$")
_NOT_BRITISH = frozenset("otherwise promise promised promises exercise exercised exercises comprise comprised surprise advise".split())
# "grassland", "woodland": the first part is what the EAGLE labels and definitions talk about
_COMPOUND = re.compile(r"^(\w{4,})lands?$")


class Token(NamedTuple):
    text: str
    lemma: str
    start: int
    end: int


@lru_cache(maxsize=50_000)
def lemma(word: str) -> str:
    """Case-insensitive stem: plural and verb endings, "-ise" / "-ize" spellings."""
    w = word.lower()
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if len(w) > 6 and w not in _NOT_BRITISH:
        w = _BRITISH.sub(lambda m: "iz" + m.group(1), w)
    return _STEMMER.stemWord(w)


def tokenize(text: str) -> list[Token]:
    return [Token(m.group(), lemma(m.group()), m.start(), m.end()) for m in _WORD.finditer(text)]


def lemmas(phrase: str) -> tuple[str, ...]:
    return tuple(t.lemma for t in tokenize(phrase))


def compound_heads(word: str) -> list[str]:
    """Stems of the parts a compound is made of ("grassland" -> "grass"), for similarity matching."""
    m = _COMPOUND.match(word.lower())
    return [lemma(m.group(1))] if m else []
