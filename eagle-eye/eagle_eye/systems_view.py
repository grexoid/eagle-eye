"""The "Matching" tab of the page: best matching class (and, not wired in yet, the comparison inside a
system and between two systems). The logic is in eagle_eye.matching; this only lays it out."""

import html

import streamlit as st

from .analysis import Analysis
from .matching import Match, Matcher, Ranked, barcode_of
from .nomenclature import Nomenclature, load_nomenclatures
from .vocabulary import Vocabulary


def _names(vocab: Vocabulary, codes, limit: int = 6) -> str:
    codes = list(dict.fromkeys(codes))
    shown = ", ".join(vocab.get(c).label for c in codes[:limit])
    return shown + (f" (+{len(codes) - limit} more)" if len(codes) > limit else "")


def _conflict_text(vocab: Vocabulary, match: Match, first: str, second: str) -> str:
    """Elements one side requires and the other excludes."""
    who = {"a": first, "b": second}
    return "; ".join(f"{vocab.get(c).label} (excluded by {who[w]})" for c, w in match.conflicts)


ONLY_CLASS, ONLY_DESCRIPTION = "◆", "▤"  # keys of the "Class vs. Description" column
DESCRIPTION_COLOUR, CLASS_COLOUR = "#3b82f6", "#f59e0b"  # the two dots of the dumbbell

_STYLE = f"""<style>
.ee-rank {{ width: 100%; table-layout: fixed; border-collapse: collapse; font-size: .85rem; }}
.ee-rank .bubble.conflict {{ white-space: normal; border-radius: 10px; line-height: 1.25; padding: 1px 8px; }}
.ee-rank th {{ text-align: left; font-weight: 600; padding: 4px 8px; border-bottom: 1px solid rgba(128,128,128,.4); vertical-align: bottom; }}
.ee-rank th .key {{ display: block; }}
.ee-rank td {{ padding: 5px 8px; border-bottom: 1px solid rgba(128,128,128,.18); vertical-align: top; }}
.ee-rank td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.ee-rank .bubble {{ display: inline-block; margin: 1px 3px 2px 0; padding: 0 8px; border-radius: 999px; border: 1px solid rgba(128,128,128,.45);
                    background: rgba(128,128,128,.1); white-space: nowrap; cursor: help; }}
.ee-rank .bubble.class {{ border-color: {CLASS_COLOUR}; background: {CLASS_COLOUR}22; }}
.ee-rank .bubble.description {{ border-color: {DESCRIPTION_COLOUR}; background: {DESCRIPTION_COLOUR}22; }}
.ee-rank .bubble.conflict {{ border-color: #dc2626; background: #dc262622; }}
.ee-rank .key {{ opacity: .7; font-weight: 400; }}
.ee-rank .dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin: 0 3px 0 6px; }}
.ee-rank .score {{ display: inline-block; height: 6px; border-radius: 3px; background: #23904f; margin-left: 6px; }}
.ee-rank .dumbbell {{ position: relative; display: block; width: 110px; height: 16px; margin: 3px 6px; border-bottom: 1px solid rgba(128,128,128,.35); box-sizing: content-box; }}
.ee-rank .dumbbell .bar {{ position: absolute; top: 7px; height: 3px; border-radius: 2px; background: rgba(128,128,128,.8); }}
.ee-rank .dumbbell .dot-d {{ position: absolute; top: 3px; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; }}
</style>"""


def dumbbell(description_covered: float, class_covered: float) -> str:
    """Inline dumbbell on a 0..1 line: a dot per coverage joined by a bar; each dot has its value as hover text.

    Plain HTML and CSS: the sanitiser behind st.html removes SVG.
    """
    lo, hi = sorted((description_covered, class_covered))
    dot = lambda value, colour, tip: (  # noqa: E731
        f'<span class="dot-d" style="left:{value * 100:.1f}%;background:{colour}" title="{html.escape(tip)}"></span>'
    )
    return (
        f'<span class="dumbbell" title="{html.escape(f"Description covered: {description_covered:.2f} · Class covered: {class_covered:.2f}")}">'
        f'<span class="bar" style="left:{lo * 100:.1f}%;width:{(hi - lo) * 100:.1f}%"></span>'
        + dot(description_covered, DESCRIPTION_COLOUR, f"Description covered by the class: {description_covered:.2f}")
        + dot(class_covered, CLASS_COLOUR, f"Class covered by the description: {class_covered:.2f}")
        + "</span>"
    )


def _bubble(vocab: Vocabulary, code: str, kind: str = "", tip: str = "") -> str:
    label = html.escape(vocab.get(code).label)
    key = {"class": ONLY_CLASS, "description": ONLY_DESCRIPTION}.get(kind, "")
    title = html.escape(f"{code} {vocab.get(code).label}" + (f" – {tip}" if tip else ""))
    return f'<span class="bubble {kind}" title="{title}">{label}{f" {key}" if key else ""}</span>'


def difference_bubbles(vocab: Vocabulary, match: Match) -> str:
    """The elements of the comparison as label bubbles: shared ones plain, the others with the key of their side."""
    shared = [_bubble(vocab, a, tip=("also in the class" if a == b else f"class has {vocab.get(b).label}") + f" (credit {credit:.2f})") for a, b, credit in match.shared]
    only_class = [_bubble(vocab, c, "class", "only in the class") for c in dict.fromkeys(match.only_b)]
    only_description = [_bubble(vocab, c, "description", "only in the description") for c in dict.fromkeys(match.only_a)]
    return "".join(shared + only_class + only_description) or "–"


def ranking_table(ranked: list[Ranked], vocab: Vocabulary) -> str:
    """The best matching classes as an HTML table (a dataframe cannot draw dumbbells or bubbles)."""
    head = (
        "<tr><th style=\"width:2rem\">#</th><th style=\"width:15%\">Class</th><th style=\"width:4.5rem\">Score</th>"
        f'<th style=\"width:150px\">Statistics <span class="key"><span class="dot" style="background:{DESCRIPTION_COLOUR}"></span>description covered'
        f'<span class="dot" style="background:{CLASS_COLOUR}"></span>class covered</span></th>'
        f'<th>Class vs. Description <span class="key">{ONLY_CLASS} only in class · {ONLY_DESCRIPTION} only in description</span></th>'
        "<th style=\"width:14%\">Conflicts</th></tr>"
    )
    rows = []
    for r in ranked:
        m = r.match
        conflicts = "".join(
            f'<span class="bubble conflict" title="{html.escape("excluded by " + ("the description" if who == "a" else r.ref.code))}">{html.escape(vocab.get(c).label)}</span>'
            for c, who in m.conflicts
        )
        rows.append(
            f"<tr><td class=\"num\">{r.rank}</td>"
            f'<td title="{html.escape(r.ref.code)}"><b>{html.escape(r.ref.label)}</b> <span class="key">{html.escape(r.ref.code)}</span></td>'
            f'<td class="num">{m.score:.2f}<span class="score" style="width:{round(m.score * 40)}px"></span></td>'
            f"<td>{dumbbell(m.precision, m.recall)}</td>"
            f"<td>{difference_bubbles(vocab, m)}</td>"
            f"<td>{conflicts or '–'}</td></tr>"
        )
    return _STYLE + f'<table class="ee-rank">{head}{"".join(rows)}</table>'


def render(analysis: Analysis, vocab: Vocabulary) -> None:
    """The "Matching" tab: the classes of a classification system that fit the description best.

    `_within` (classes of one system that overlap) and `_across` (crosswalk between two systems) are
    not shown yet: they are meant to come back as a tab of their own.
    """
    systems = load_nomenclatures()
    if not systems:
        st.caption("No classification system found. Put bar coded classes in eagle-barcoding-results/<SYSTEM>/ (see README).")
        return
    _best_match(analysis, vocab, Matcher(vocab), systems)


def _labelled(label: str, control):
    """A control on the line of its label ("Classes shown: [slider]"); `control` gets the column to draw in."""
    label_col, control_col, _ = st.columns([2, 3, 5], vertical_alignment="center")
    label_col.markdown(label)
    return control(control_col)


def _best_match(analysis: Analysis, vocab: Vocabulary, matcher: Matcher, systems: dict[str, Nomenclature]) -> None:
    name = _labelled("Classification system:", lambda col: col.selectbox("Classification system", list(systems), key="match_system", label_visibility="collapsed"))
    system = systems[name]
    barcode = barcode_of(analysis)
    if not barcode.positive:
        st.caption("Nothing to compare yet: the description has no bar coded elements.")
        return
    ranked = matcher.rank(barcode, system)
    best = ranked[0]
    clear = len(ranked) < 2 or best.match.score - ranked[1].match.score >= 0.05
    st.markdown(
        f"**Best match: {best.ref.title}** · score {best.match.score:.2f}"
        + ("" if clear else f" · close to {ranked[1].ref.title} ({ranked[1].match.score:.2f})")
    )
    st.caption("Shared elements count fully, parent, child or sibling elements in part, elements the class excludes (X) against it.")
    top = _labelled("Classes shown:", lambda col: col.slider("Classes shown", 3, min(15, len(ranked)), 8, key="match_top", label_visibility="collapsed"))
    st.html(ranking_table(ranked[:top], vocab))


def _within(vocab: Vocabulary, matcher: Matcher, systems: dict[str, Nomenclature]) -> None:
    name = st.selectbox("Classification system", list(systems), key="within_system")
    system = systems[name]
    threshold = st.slider("Show pairs at least this similar", 0.3, 1.0, 0.6, 0.05, key="within_threshold")
    pairs = matcher.internal(system, threshold)
    st.caption(
        f"{len(pairs)} of {len(system.classes) * (len(system.classes) - 1) // 2} class pairs reach {threshold:.2f}. "
        "Similarity 1.00 means the bar codes say the same: the classes are not told apart by their EAGLE elements."
    )
    st.dataframe(
        [
            {
                "class": x.title,
                "overlaps with": y.title,
                "similarity": m.score,
                "shared": _names(vocab, [c for c, _, _ in m.shared]),
                "only in the first": _names(vocab, m.only_a),
                "only in the second": _names(vocab, m.only_b),
                "conflicts": _conflict_text(vocab, m, x.code, y.code),
            }
            for x, y, m in pairs
        ],
        hide_index=True,
        width="stretch",
        column_config={"similarity": st.column_config.ProgressColumn("similarity", min_value=0.0, max_value=1.0, format="%.2f")},
    )
    unique = matcher.uniqueness(system)
    with st.expander("Uniqueness of each class (1 minus the similarity to the nearest other class)"):
        st.dataframe(
            sorted(
                (
                    {"class": c.title, "uniqueness": unique[c.code][0], "nearest class": unique[c.code][1].title if unique[c.code][1] else "–"}
                    for c in system.classes
                ),
                key=lambda row: row["uniqueness"],
            ),
            hide_index=True,
            width="stretch",
        )


def _across(vocab: Vocabulary, matcher: Matcher, systems: dict[str, Nomenclature]) -> None:
    if len(systems) < 2:
        st.info(
            f"Only one classification system is available ({', '.join(systems)}). Add another folder with bar coded "
            "classes to eagle-barcoding-results (the same JSON format) to compare systems."
        )
        return
    names = list(systems)
    first, second = st.columns(2)
    source = first.selectbox("From", names, key="across_source")
    target = second.selectbox("To", names, index=1, key="across_target")
    crosswalk = matcher.crosswalk(systems[source], systems[target], top=3)
    rows = []
    for ref in systems[source].classes:
        near = crosswalk[ref.code]
        rows.append(
            {
                f"{source} class": ref.title,
                f"closest in {target}": f"{near[0].ref.title} ({near[0].match.score:.2f})",
                "next": "; ".join(f"{r.ref.title} ({r.match.score:.2f})" for r in near[1:]),
                "score": near[0].match.score,
            }
        )
    st.dataframe(rows, hide_index=True, width="stretch")
