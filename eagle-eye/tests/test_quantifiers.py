"""Qualitative quantifiers ("predominantly", "sparse", "occasional") and how EAGLE represents them."""

import pytest

from eagle_eye.analysis import analyze
from eagle_eye.vocabulary import load_vocabulary

PERCENTAGE_OCCURRENCE = "LCH-9_2_1"  # share of an element in the land unit
SCATTERED = "LCH-8_1_4"  # "occurs only sporadically, is not dominating"


def mention(analysis, word):
    return next(m for m in analysis.mentions if m.text.lower().startswith(word.lower()))


@pytest.mark.parametrize(
    "text, word, code",
    [
        ("Shrubs are predominantly present.", "predominantly", PERCENTAGE_OCCURRENCE),
        ("Dominant tree species are oak and beech.", "dominant", PERCENTAGE_OCCURRENCE),
        ("Mainly grassland.", "mainly", PERCENTAGE_OCCURRENCE),
        ("The majority of the area is forest.", "the majority of", PERCENTAGE_OCCURRENCE),
        ("Sparse vegetation with trees.", "sparse", SCATTERED),
        ("Trees occur occasionally.", "occasionally", SCATTERED),
        ("Shrubs are rare.", "rare", SCATTERED),
    ],
)
def test_quantifier_wording_gets_the_closest_eagle_element(text, word, code):
    m = mention(analyze(text), word)
    assert m.block == "LCH" and m.items[0].code == code
    assert "no EAGLE element for the degree" in m.note  # says that the element only approximates it


def test_quantifier_is_linked_to_the_land_cover_it_describes():
    analysis = analyze("Shrubs are predominantly present.")
    assert analysis.mentions[mention(analysis, "predominantly").applies_to].text == "Shrubs"
    analysis = analyze("Sparse vegetation with occasional trees.")
    assert analysis.mentions[mention(analysis, "occasional").applies_to].text == "trees"


def test_occasional_grazing_stays_a_management_element():
    m = mention(analyze("Pastures with occasional grazing."), "occasional grazing")
    assert m.items[0].code == "LCH-5_1_11_3_4"  # "Occasional Grazing"


def test_the_elements_exist_and_their_definitions_fit():
    vocab = load_vocabulary()
    assert "share" in vocab.get(PERCENTAGE_OCCURRENCE).definition.lower()
    assert "sporadically" in vocab.get(SCATTERED).definition
