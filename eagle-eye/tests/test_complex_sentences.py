"""Longer sentences: wrapped lines, limits ("does not exceed"), cases handed to another class, restated exclusions."""

from pathlib import Path

from eagle_eye.analysis import analyze
from eagle_eye.textnorm import sentence_spans, soft_wraps

SOIL = Path(__file__).resolve().parent.parent / "config" / "examples" / "soil_lux.txt"


def entry(analysis, code, negated=None):
    return [e for e in analysis.entries if e.code == code and (negated is None or e.negated == negated)]


def test_wrapped_lines_are_told_from_real_breaks():
    text = "Areas that are not  \ncovered by vegetation,\nor impervious.\nNext line\n- list item\n\nParagraph"
    wraps = soft_wraps(text)
    assert text.index("not  \n") + 5 in wraps  # the sentence runs on to its full stop
    assert text.index("vegetation,\n") + 11 in wraps  # a comma at the end of the line
    river = "Water flows into the Danube\nRiver and the Sava. Next."
    assert river.index("\n") in soft_wraps(river)  # even before a capital letter
    assert len(sentence_spans(river)) == 2
    assert text.index("impervious.\n") + 11 not in wraps  # the sentence ends
    assert text.index("Next line\n") + 9 not in wraps  # a list marker follows
    spans = sentence_spans("Bare soil that is not\r\ncovered by vegetation. Trees.")
    assert len(spans) == 2


def test_negation_reaches_over_a_wrapped_line():
    wrapped = analyze("Surfaces that are not  \ncovered by vegetation or buildings.")
    flat = analyze("Surfaces that are not covered by vegetation or buildings.")
    for analysis in (wrapped, flat):
        assert entry(analysis, "LCC-2", negated=True) and not entry(analysis, "LCC-2", negated=False)
        assert entry(analysis, "LCC-1_1_1_1", negated=True)


def test_a_limit_is_not_an_exclusion():
    analysis = analyze("Areas where the cover does not exceed 10%.")
    percent = entry(analysis, "LCH-9_2_1")
    assert percent and not percent[0].negated and percent[0].bcv != "X"


def test_a_case_handed_to_another_class_is_set_aside():
    text = "If an area of bare soil is covered by vegetation, it should instead be classified as herbaceous vegetation."
    analysis = analyze(text)
    assert analysis.mentions and all(m.muted for m in analysis.mentions)
    assert not analysis.entries
    assert "should instead be classified" in analysis.mentions[0].section_title


def test_assigned_to_this_class_is_not_a_hand_over():
    analysis = analyze("Areas with grassland are assigned to this class.")
    assert not any(m.muted for m in analysis.mentions)


def test_a_restated_exclusion_does_not_leave_a_second_entry():
    analysis = analyze("Areas not covered by vegetation, where vegetation cover is low.")
    assert [e.negated for e in entry(analysis, "LCC-2")] == [True]


def test_a_contrast_keeps_the_stated_element():
    analysis = analyze("Areas without trees, but with scattered trees along roads.")
    assert entry(analysis, "LCC-2_1_1", negated=True) and entry(analysis, "LCC-2_1_1", negated=False)


def test_construction_activities_are_areas_under_construction():
    analysis = analyze("Areas associated with construction activities are not included in this class.")
    assert [e.bcv for e in entry(analysis, "LUA-6_1")] == ["X"]


def test_open_soil_example_from_luxembourg():
    analysis = analyze(SOIL.read_text(encoding="utf-8"))
    vegetation = entry(analysis, "LCC-2")
    assert [e.negated for e in vegetation] == [True]  # one entry: vegetation is excluded
    assert [e.bcv for e in entry(analysis, "LCC-1_2_2_2")] == ["3"]  # bare soil
    assert [e.bcv for e in entry(analysis, "LCC-1_1_1")] == ["X"]  # impervious materials
    assert [e.bcv for e in entry(analysis, "LUA-6_1")] == ["X"]  # construction activities
    assert not entry(analysis, "LCC-2_2")  # "herbaceous vegetation" is the other class
    assert not entry(analysis, "LCC-1_1", negated=True)
    assert any(m.muted for m in analysis.mentions)
