"""Tidy a text before it is analysed.

Texts come from PDFs, Word, hard-wrapped files and the web, and carry quirks that the analysis
reads as structure: a line break in the middle of a sentence, "•" bullets, non-breaking spaces,
Markdown markup, a heading that is not set apart from the sentence below it. This step cleans the
most common ones up front, so the analysis works on one sentence per sentence, one list item per
line and nothing but words. The tidied text replaces the document (it is what the Edit tab shows),
so highlights, manual changes and the export all refer to it.

* `tidy_text`: plain text.
* `tidy_markdown`: Markdown is parsed (markdown-it-py) and flattened: markup removed, headings and
  list items on their own lines, wrapped paragraph lines joined.
* `tidy_for`: picks by file name, and sniffs for Markdown when the name does not say.
"""

import re
from dataclasses import dataclass, field

from markdown_it import MarkdownIt

from .textnorm import soft_wraps

_INVISIBLE = re.compile("[﻿­​‌‍⁠]")
_ODD_SPACE = re.compile("[      \t]")
_BULLET = re.compile(r"^[ ]*[•·▪◦‣●■□○–—][ ]+")
_HEADING_END = re.compile(r"[.!?:;,]$")
_LIST_START = re.compile(r"[-•*–·▪]\s|\d+[.)]\s|#")
# a line with one of these in it reads as the start of a sentence, not as a title
_SENTENCE_WORDS = frozenset("the a an is are was were be that which who with by to into in on for from as it its this these those has have".split())
_MARKDOWN = re.compile(r"^#{1,6}\s|\*\*\S|__\S|\]\(|^\s*>\s|^\s*\|.+\|\s*$|^\s*```", re.MULTILINE)


@dataclass
class Tidied:
    text: str
    notes: list[str] = field(default_factory=list)

    @property
    def summary(self) -> str:
        return "Tidied the text: " + ", ".join(self.notes) + "." if self.notes else ""


def _count(notes: list[str], n: int, what: str) -> None:
    if n:
        notes.append(f"{what} ({n})" if n > 1 else what)


def _heading_like(lines: list[str], i: int) -> bool:
    """A short line without sentence punctuation that opens a block and is followed by a sentence."""
    line = lines[i].strip()
    if not line or len(line.split()) > 8 or _SENTENCE_WORDS & set(line.lower().split()) or _HEADING_END.search(line) or not (line[0].isupper() or line[0].isdigit()):
        return False
    if i > 0 and lines[i - 1].strip() and not re.search(r"[.!?:;][\"'”’)\]]*$", lines[i - 1].strip()):
        return False  # in the middle of a block
    if i + 1 >= len(lines):
        return False
    nxt = lines[i + 1].strip()
    return bool(nxt) and nxt[0].isupper() and not _LIST_START.match(nxt)


def tidy_text(text: str) -> Tidied:
    """Plain text: characters, bullets, headings, wrapped lines."""
    notes: list[str] = []
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = _ODD_SPACE.sub(" ", _INVISIBLE.sub("", text))
    if cleaned != text:
        notes.append("replaced special spaces and invisible characters")
    lines = [re.sub(r" {2,}", " ", ln.rstrip()) for ln in cleaned.split("\n")]

    bullets = 0
    for i, ln in enumerate(lines):
        if _BULLET.match(ln):
            lines[i], bullets = "- " + _BULLET.sub("", ln), bullets + 1
    _count(notes, bullets, "normalised bullets")

    out, headings = [], 0
    for i, ln in enumerate(lines):
        out.append(ln)
        if _heading_like(lines, i):
            out.append("")  # a blank line keeps the heading apart from the sentence below it
            headings += 1
    _count(notes, headings, "set headings apart")

    result = "\n".join(out)
    wraps = sorted(soft_wraps(result), reverse=True)
    for pos in wraps:
        result = result[:pos].rstrip() + " " + result[pos + 1 :].lstrip()
    _count(notes, len(wraps), "joined wrapped lines")
    result = re.sub(r"\n{3,}", "\n\n", result).strip()
    return Tidied(result, notes)


def _inline_text(token) -> str:
    parts = []
    for child in token.children or []:
        if child.type in ("text", "code_inline"):
            parts.append(child.content)
        elif child.type in ("softbreak", "hardbreak"):
            parts.append("\n")  # a hard break (two trailing spaces) in a sentence is a wrap, joined below
        elif child.type == "image":
            parts.append(child.content)
    return "".join(parts)


def tidy_markdown(text: str) -> Tidied:
    """Markdown: parsed and flattened to plain text, then tidied like plain text."""
    tokens = MarkdownIt("commonmark").enable("table").parse(text.replace("\r\n", "\n"))
    flat = _join_blocks(tokens)
    notes = ["removed Markdown markup"] if flat != text.strip() else []
    inner = tidy_text(flat)
    return Tidied(inner.text, [*notes, *inner.notes])


def _join_blocks(tokens) -> str:
    """Block texts with a blank line between paragraphs and headings and none between list items."""
    out: list[str] = []
    last_was_item = False
    in_item, first_in_item, in_cell = 0, False, False
    row: list[str] = []
    for tok in tokens:
        if tok.type == "list_item_open":
            in_item, first_in_item = in_item + 1, True
        elif tok.type == "list_item_close":
            in_item -= 1
        elif tok.type in ("th_open", "td_open"):
            in_cell = True
        elif tok.type in ("th_close", "td_close"):
            in_cell = False
        elif tok.type == "tr_close":
            out.append("; ".join(row))
            row, last_was_item = [], True
        elif tok.type == "inline":
            body = _inline_text(tok)
            if in_cell:
                row.append(body.strip())
                continue
            if in_item and first_in_item:
                if out and not last_was_item:
                    out.append("")
                out.append("- " + body)
                first_in_item, last_was_item = False, True
            else:
                if out and not (in_item and last_was_item):
                    out.append("")
                out.append(body)
                last_was_item = bool(in_item)
        elif tok.type in ("fence", "code_block"):
            out.extend(["", tok.content.rstrip("\n")])
            last_was_item = False
    return "\n".join(out)


def tidy_for(name: str, text: str) -> Tidied:
    """Tidy by file type; text of unknown type is Markdown when it looks like it."""
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if extension == "md" or (extension != "txt" and _MARKDOWN.search(text)):
        return tidy_markdown(text)
    return tidy_text(text)
