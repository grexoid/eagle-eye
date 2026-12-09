"""Does the ranking find the class a description came from? (44 CLC classes of the library.)

Each class description is analysed, and the 44 classes are ranked against the resulting bar code.
This checks how well the text analysis plus the matching recover a class from its own description
(a consistency check: the descriptions are what the expert bar codes were made from). With --lists
the bullet lists of the description are read as well (CLCplus practice).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eagle_eye.analysis import analyze
from eagle_eye.matching import Matcher, barcode_of
from eagle_eye.nomenclature import load_nomenclatures
from eagle_eye.vocabulary import load_vocabulary


def main(system_name: str = "CLC", verbose: bool = False) -> None:
    vocab = load_vocabulary()
    matcher = Matcher(vocab)
    system = load_nomenclatures()[system_name]
    hits = {1: 0, 3: 0, 5: 0}
    mrr = 0.0
    for c in system.classes:
        ranked = matcher.rank(barcode_of(analyze(c.description, vocab)), system)
        pos = next(r.rank for r in ranked if r.ref.code == c.code)
        mrr += 1 / pos
        for k in hits:
            hits[k] += pos <= k
        if verbose or pos > 3:
            print(f"{c.title:45s} rank {pos:2d}  top: " + ", ".join(f"{r.ref.code} ({r.match.score:.2f})" for r in ranked[:3]))
    n = len(system.classes)
    print(f"\n{system_name}: {n} classes; top-1 {hits[1]/n:.0%}, top-3 {hits[3]/n:.0%}, top-5 {hits[5]/n:.0%}, MRR {mrr/n:.2f}")


if __name__ == "__main__":
    main(verbose="-v" in sys.argv)
