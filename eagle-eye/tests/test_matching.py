"""Classification systems: loading, ranking classes for a description, comparing classes."""

import json

import pytest

from eagle_eye.analysis import analyze
from eagle_eye.matching import Matcher, barcode_of
from eagle_eye.nomenclature import BarCode, load_nomenclatures
from eagle_eye.vocabulary import load_vocabulary
from tests.texts import NATURAL_GRASSLAND

vocab = load_vocabulary()


def write_class(folder, code, label, elements, description=""):
    result = [
        {"code": c, "name": vocab.get(c).label, "bcv": None if v == "X" else int(v), "excluded": v == "X"}
        for c, v in elements.items()
    ]
    (folder / f"{code}_barcoded.json").write_text(
        json.dumps({"class_code": code, "class_label": label, "class_description": description, "barcoding_result": result}),
        encoding="utf-8",
    )


@pytest.fixture
def library(tmp_path):
    load_nomenclatures.cache_clear()
    for system, classes in {
        "AAA": {
            "1": ("Grassland", {"LCC-2_2_1": "3", "LCH-5_1_11": "2"}),
            "2": ("Forest", {"LCC-2_1_1": "3"}),
            "3": ("Woodland", {"LCC-2_1_1": "3"}),  # same bar code as the forest: not told apart
            "4": ("Arable", {"LCC-2_2_1": "3", "LCH-5_1_4_1": "X"}),
        },
        "BBB": {"B1": ("Meadow", {"LCC-2_2_1": "3"})},
    }.items():
        (tmp_path / system).mkdir()
        for code, (label, elements) in classes.items():
            write_class(tmp_path / system, code, label, elements)
    (tmp_path / "empty").mkdir()
    (tmp_path / "empty" / "notes.json").write_text("{}", encoding="utf-8")
    yield load_nomenclatures(tmp_path)
    load_nomenclatures.cache_clear()


def test_loads_one_system_per_folder_with_classes(library):
    assert list(library) == ["AAA", "BBB"]
    grass = library["AAA"].get("4")
    assert grass.label == "Arable" and grass.barcode.positive == {"LCC-2_2_1": "3"} and grass.barcode.excluded == ["LCH-5_1_4_1"]


def test_same_bar_code_is_similarity_one_and_hierarchy_counts_in_part(library):
    m = Matcher(vocab)
    assert m.compare(library["AAA"].get("2").barcode, library["AAA"].get("3").barcode).score == 1.0
    woody = BarCode("x", {"LCC-2_1": "3"})  # "Woody Vegetation" is the parent of the forest's element
    assert 0 < m.compare(woody, library["AAA"].get("2").barcode).score < 1.0
    assert m.closeness("LCC-2_1", "LCC-2_1_1") == m.closeness("LCC-2_1_1", "LCC-2_1")
    assert m.closeness("LCC-2_1_1", "LCC-2_2_1") == 0


def test_excluded_element_counts_against_a_class(library):
    m = Matcher(vocab)
    ploughed = BarCode("x", {"LCC-2_2_1": "3", "LCH-5_1_4_1": "3"})
    arable, meadow = library["AAA"].get("4"), library["BBB"].get("B1")
    with_exclusion = m.compare(ploughed, arable.barcode)
    assert with_exclusion.conflicts == [("LCH-5_1_4_1", "b")]
    assert with_exclusion.score < m.compare(ploughed, meadow.barcode).score


def test_ranking_puts_the_fitting_class_first(library):
    m = Matcher(vocab)
    ranked = m.rank(BarCode("text", {"LCC-2_2_1": "3", "LCH-5_1_11": "2"}), library["AAA"])
    assert [r.rank for r in ranked] == [1, 2, 3, 4]
    assert ranked[0].ref.label == "Grassland" and ranked[0].match.score == 1.0
    assert m.best(BarCode("text", {"LCC-2_1_1": "3"}), library["AAA"]).ref.label in {"Forest", "Woodland"}


def test_internal_comparison_finds_classes_that_are_not_told_apart(library):
    m = Matcher(vocab)
    pairs = m.internal(library["AAA"], 0.9)
    assert [(x.label, y.label) for x, y, _ in pairs] == [("Forest", "Woodland")]
    unique = m.uniqueness(library["AAA"])
    assert unique["2"][0] == 0.0 and unique["1"][0] > 0.0


def test_crosswalk_gives_closest_classes_of_the_other_system(library):
    m = Matcher(vocab)
    walk = m.crosswalk(library["AAA"], library["BBB"], top=1)
    assert walk["4"][0].ref.label == "Meadow" and walk["2"][0].match.score == 0.0


def test_barcode_of_an_analysed_text():
    bc = barcode_of(analyze(NATURAL_GRASSLAND))
    assert bc.positive and all(v in "12345" for v in bc.positive.values())


def test_airport_description_finds_the_airport_class_in_the_clc_library():
    systems = load_nomenclatures()
    if "CLC" not in systems:
        pytest.skip("the eagle-barcoding-results library is not next to eagle-eye")
    clc = systems["CLC"]
    airports = clc.get("1.2.4")
    ranked = Matcher(vocab).rank(barcode_of(analyze(airports.description)), clc)
    assert ranked[0].ref.code == airports.code


def test_ranking_table_has_dumbbells_and_keyed_bubbles():
    from eagle_eye.systems_view import ONLY_CLASS, ONLY_DESCRIPTION, ranking_table

    systems = load_nomenclatures()
    if not systems:
        pytest.skip("the eagle-barcoding-results library is not next to eagle-eye")
    vocab = load_vocabulary()
    ranked = Matcher(vocab).rank(barcode_of(analyze(NATURAL_GRASSLAND)), next(iter(systems.values())))[:3]
    table = ranking_table(ranked, vocab)
    assert table.count('class="dumbbell"') == 3 and "Description covered by the class" in table
    assert ONLY_CLASS in table and ONLY_DESCRIPTION in table
    assert "Class vs. Description" in table
