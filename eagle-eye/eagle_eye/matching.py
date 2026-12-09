"""Compare bar codes: rank classes, find overlaps and conflicts, harmonise classification systems.

One measure serves four questions: how well does a described class fit a class of a
classification system (best match and ranking), how much do two classes of one system overlap
(internal comparison), and which classes of two systems correspond (cross-system comparison).

The measure is a soft F1 over the elements with a positive bar code value. An element counts
fully when the other bar code has it too, and partly when it has an ancestor or descendant in the
EAGLE hierarchy (a class that says "Woody Vegetation" is close to one that says "Trees") or a
sibling. All three blocks weigh the same (tried: weighting land characteristics down did not help
on the 44 CLC classes; see scripts/evaluate_ranking.py). An element one side excludes (bar code value X) while the other side
requires it is a conflict, and lowers the score.
"""

from dataclasses import dataclass, field

from .analysis import Analysis
from .nomenclature import EXCLUDED, BarCode, Nomenclature, RefClass
from .vocabulary import Vocabulary

# 5 = one of several alternatives; 2 and 4 depend on a partner: they say less than 1 and 3.
BCV_WEIGHT = {"1": 1.0, "3": 1.0, "2": 0.75, "4": 0.75, "5": 0.5}
RELATED_DECAY = 0.7  # credit per step up or down the hierarchy
SIBLING_CREDIT = 0.2
CONFLICT_PENALTY = 0.5  # of the weight of a conflicting element, subtracted from the score


def barcode_of(analysis: Analysis, name: str = "text") -> BarCode:
    """The bar code of an analysed text: its entries with their (possibly edited) values."""
    elements: dict[str, str] = {}
    for e in analysis.entries:
        if not e.code or e.bcv is None:
            continue
        elements[e.code] = max(elements.get(e.code, e.bcv), e.bcv, key=_rank) if e.code in elements else e.bcv
    return BarCode(name, elements)


def _rank(value: str) -> int:  # an element that is excluded in one place and required in another stays excluded
    return 9 if value == EXCLUDED else int(value)


@dataclass
class Match:
    score: float
    precision: float  # how much of what the first bar code says the second also says
    recall: float  # how much of what the second says the first also says
    shared: list[tuple[str, str, float]] = field(default_factory=list)  # (code in a, code in b, credit)
    only_a: list[str] = field(default_factory=list)
    only_b: list[str] = field(default_factory=list)
    conflicts: list[tuple[str, str]] = field(default_factory=list)  # (code, who excludes it: "a" or "b")


@dataclass
class Ranked:
    ref: RefClass
    match: Match
    rank: int = 0


class Matcher:
    def __init__(self, vocab: Vocabulary):
        self.vocab = vocab
        self._paths: dict[str, list[str]] = {}

    def _path(self, code: str) -> list[str]:
        if code not in self._paths:
            self._paths[code] = [c.code for c in self.vocab.path(code)]
        return self._paths[code]

    def closeness(self, a: str, b: str) -> float:
        """1 for the same element, less for ancestors, descendants and siblings, else 0."""
        if a == b:
            return 1.0
        pa, pb = self._path(a), self._path(b)
        if a in pb or b in pa:
            return RELATED_DECAY ** abs(len(pa) - len(pb))
        if len(pa) == len(pb) >= 3 and pa[:-1] == pb[:-1]:
            return SIBLING_CREDIT
        return 0.0

    def _weight(self, code: str, value: str) -> float:
        return BCV_WEIGHT.get(value, 1.0)

    def _best(self, code: str, others: dict[str, str]) -> tuple[str | None, float]:
        best, credit = None, 0.0
        for other in others:
            c = self.closeness(code, other)
            if c > credit:
                best, credit = other, c
        return best, credit

    def compare(self, a: BarCode, b: BarCode) -> Match:
        pa, pb = a.positive, b.positive
        shared: list[tuple[str, str, float]] = []
        only_a, only_b = [], []
        num_a = den_a = num_b = den_b = 0.0
        for code, value in pa.items():
            w = self._weight(code, value)
            den_a += w
            other, credit = self._best(code, pb)
            num_a += w * credit
            (shared.append((code, other, credit)) if credit else only_a.append(code))
        for code, value in pb.items():
            w = self._weight(code, value)
            den_b += w
            other, credit = self._best(code, pa)
            num_b += w * credit
            if not credit:
                only_b.append(code)
        precision = num_a / den_a if den_a else 0.0
        recall = num_b / den_b if den_b else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

        conflicts: list[tuple[str, str]] = []
        penalty = 0.0
        for who, req, exc in (("b", pa, b.excluded), ("a", pb, a.excluded)):
            for code, value in req.items():  # required on one side, excluded (or a part of it) on the other
                if any(self.closeness(code, x) >= RELATED_DECAY and (code == x or code in self._path(x)) for x in exc):
                    conflicts.append((code, who))
                    penalty += CONFLICT_PENALTY * self._weight(code, value)
        scale = max(den_a, den_b, 1e-9)
        score = max(0.0, f1 - penalty / scale)
        return Match(round(score, 4), round(precision, 4), round(recall, 4), shared, only_a, only_b, conflicts)

    # ---------------------------------------------------------------- the questions

    def rank(self, barcode: BarCode, system: Nomenclature, top: int | None = None) -> list[Ranked]:
        """The classes of a system ordered by how well they fit the bar code (best first)."""
        scored = [Ranked(c, self.compare(barcode, c.barcode)) for c in system.classes]
        scored.sort(key=lambda r: (-r.match.score, r.ref.code))
        for i, r in enumerate(scored, 1):
            r.rank = i
        return scored[:top] if top else scored

    def best(self, barcode: BarCode, system: Nomenclature) -> Ranked | None:
        ranked = self.rank(barcode, system, 1)
        return ranked[0] if ranked else None

    def internal(self, system: Nomenclature, threshold: float = 0.5) -> list[tuple[RefClass, RefClass, Match]]:
        """Pairs of classes of one system that overlap (score at or above the threshold), most similar first."""
        pairs = []
        for i, x in enumerate(system.classes):
            for y in system.classes[i + 1 :]:
                m = self.compare(x.barcode, y.barcode)
                if m.score >= threshold:
                    pairs.append((x, y, m))
        pairs.sort(key=lambda p: -p[2].score)
        return pairs

    def uniqueness(self, system: Nomenclature) -> dict[str, tuple[float, RefClass | None]]:
        """For each class: 1 minus its similarity to the nearest other class, and that class."""
        out: dict[str, tuple[float, RefClass | None]] = {}
        for x in system.classes:
            nearest, top = None, 0.0
            for y in system.classes:
                if y is x:
                    continue
                s = self.compare(x.barcode, y.barcode).score
                if s > top:
                    nearest, top = y, s
            out[x.code] = (round(1 - top, 4), nearest)
        return out

    def crosswalk(self, source: Nomenclature, target: Nomenclature, top: int = 3) -> dict[str, list[Ranked]]:
        """For each class of the source system the closest classes of the target system."""
        return {c.code: self.rank(c.barcode, target, top) for c in source.classes}
