"""Classification systems (nomenclatures) as EAGLE bar codes.

A classification system is a folder of JSON files, one per class, in the format of the
``eagle-barcoding-results`` library (a sibling folder of eagle-eye; set
``EAGLE_BARCODING_RESULTS_DIR`` to use another one)::

    <root>/<SYSTEM>/<class>_barcoded.json
        class_code, class_label, class_description, dataset_name,
        barcoding_result: [{code, name, bcv, excluded}, ...]

``bcv`` is 1 to 5, or null with ``excluded: true`` for the bar code value X. The folder name is
the system's name (CLC, ...). A folder that holds no readable class is not a system.
"""

import json
import os
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

from .vocabulary import Vocabulary, load_vocabulary

EXCLUDED = "X"
DEFAULT_ROOT = Path(__file__).resolve().parents[2] / "eagle-barcoding-results"


def barcoding_root() -> Path:
    return Path(os.environ.get("EAGLE_BARCODING_RESULTS_DIR") or DEFAULT_ROOT)


@dataclass(frozen=True)
class BarCode:
    """Element code -> bar code value ("1".."5", or "X" for excluded)."""

    name: str
    elements: dict[str, str] = field(default_factory=dict, hash=False)

    @property
    def positive(self) -> dict[str, str]:
        return {c: v for c, v in self.elements.items() if v != EXCLUDED}

    @property
    def excluded(self) -> list[str]:
        return [c for c, v in self.elements.items() if v == EXCLUDED]


@dataclass(frozen=True)
class RefClass:
    system: str
    code: str  # "3.2.1"
    label: str  # "Natural grassland"
    description: str
    barcode: BarCode

    @property
    def title(self) -> str:
        return f"{self.code} {self.label}"


@dataclass(frozen=True)
class Nomenclature:
    name: str
    classes: tuple[RefClass, ...]

    def get(self, code: str) -> RefClass:
        return next(c for c in self.classes if c.code == code)


def _read_class(path: Path, system: str, vocab: Vocabulary) -> RefClass | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        elements: dict[str, str] = {}
        for entry in data["barcoding_result"]:
            code = entry["code"]
            if code not in vocab:
                continue
            elements[code] = EXCLUDED if entry.get("excluded") else str(entry["bcv"])
        code, label = str(data["class_code"]), str(data["class_label"])
    except (OSError, ValueError, KeyError, TypeError):
        return None  # not a class file of the library
    return RefClass(system, code, label, str(data.get("class_description") or ""), BarCode(f"{code} {label}", elements))


def _code_key(code: str) -> list:
    return [int(p) if p.isdigit() else p for p in code.replace("-", ".").split(".")]


@cache
def load_nomenclatures(root: Path | None = None) -> dict[str, Nomenclature]:
    """Every classification system found under the library folder, by name."""
    root = root or barcoding_root()
    vocab = load_vocabulary()
    systems: dict[str, Nomenclature] = {}
    if not root.is_dir():
        return systems
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        classes = [c for f in sorted(folder.glob("*_barcoded.json")) if (c := _read_class(f, folder.name, vocab))]
        if classes:
            classes.sort(key=lambda c: _code_key(c.code))
            systems[folder.name] = Nomenclature(folder.name, tuple(classes))
    return systems
