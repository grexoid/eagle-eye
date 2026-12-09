"""The tidy step before analysis: plain text quirks and Markdown."""

from pathlib import Path

from eagle_eye.analysis import analyze
from eagle_eye.prepare import tidy_for, tidy_markdown, tidy_text

SOIL = Path(__file__).resolve().parent.parent / "config" / "examples" / "soil_lux.txt"


def test_wrapped_lines_are_joined():
    tidied = tidy_text("Areas that are not  \ncovered by vegetation,\nor impervious.\n\nNext paragraph.")
    assert tidied.text == "Areas that are not covered by vegetation, or impervious.\n\nNext paragraph."
    assert any("joined wrapped lines" in n for n in tidied.notes)


def test_a_capitalised_continuation_is_joined_too():
    assert tidy_text("Flows into the Danube\nRiver and the Sava.").text == "Flows into the Danube River and the Sava."


def test_bullets_and_special_spaces():
    tidied = tidy_text("Includes:\n• first\n• second item\n")
    assert tidied.text == "Includes:\n- first\n- second item"
    assert "normalised bullets (2)" in tidied.notes


def test_a_list_item_is_not_joined_to_the_next_capital_line():
    assert tidy_text("- first item\nSecond block.").text == "- first item\nSecond block."


def test_a_heading_is_set_apart():
    tidied = tidy_text("Natural grassland\nAreas covered by grass.")
    assert tidied.text == "Natural grassland\n\nAreas covered by grass."
    assert "set headings apart" in tidied.notes


def test_a_sentence_is_not_taken_for_a_heading():
    assert tidy_text("Short line here.\nAnother sentence.").text == "Short line here.\nAnother sentence."


def test_markdown_is_flattened():
    md = "# Title\n\nSome **bold** text that is\nwrapped, see [link](http://x.y).\n\n* item one\n* item two\n"
    tidied = tidy_for("a.md", md)
    assert tidied.text == "Title\n\nSome bold text that is wrapped, see link.\n\n- item one\n- item two"
    assert "removed Markdown markup" in tidied.notes


def test_markdown_is_sniffed_when_the_name_does_not_say():
    assert "**" not in tidy_for("pasted", "Plain **bold** words").text
    assert tidy_for("a.txt", "Plain **bold** words").text == "Plain **bold** words"  # .txt stays plain text


def test_clean_text_is_left_alone():
    text = "Areas of grass.\n\nSecond paragraph."
    tidied = tidy_text(text)
    assert tidied.text == text and not tidied.notes and tidied.summary == ""


def test_the_analysis_agrees_on_the_wrapped_and_the_tidied_text():
    raw = SOIL.read_text(encoding="utf-8")
    before = {(e.code, e.negated) for e in analyze(raw).entries}
    after = {(e.code, e.negated) for e in analyze(tidy_markdown(raw).text).entries}
    assert before == after
