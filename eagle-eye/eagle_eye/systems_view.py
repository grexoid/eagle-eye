"""The "Classification systems" section of the page: best matching class, internal comparison,
comparison of two systems. The logic is in eagle_eye.matching; this only lays it out."""

import streamlit as st

from .analysis import Analysis
from .matching import Match, Matcher, barcode_of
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


def render(analysis: Analysis, vocab: Vocabulary) -> None:
    systems = load_nomenclatures()
    st.subheader("Classification systems", anchor=False)
    if not systems:
        st.caption("No classification system found. Put bar coded classes in eagle-barcoding-results/<SYSTEM>/ (see README).")
        return
    matcher = Matcher(vocab)
    match_tab, inside_tab, across_tab = st.tabs(["Best matching class", "Compare within a system", "Compare two systems"])
    with match_tab:
        _best_match(analysis, vocab, matcher, systems)
    with inside_tab:
        _within(vocab, matcher, systems)
    with across_tab:
        _across(vocab, matcher, systems)


def _best_match(analysis: Analysis, vocab: Vocabulary, matcher: Matcher, systems: dict[str, Nomenclature]) -> None:
    name = st.selectbox("Classification system", list(systems), key="match_system")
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
    st.caption(
        "Ranked by how well the EAGLE elements of the description fit the bar code of each class: "
        "a shared element counts fully, a parent, child or sibling element in part, and an element "
        "the class excludes (value X) counts against it."
    )
    top = st.slider("Classes shown", 3, min(15, len(ranked)), 8, key="match_top")
    st.dataframe(
        [
            {
                "#": r.rank,
                "code": r.ref.code,
                "class": r.ref.label,
                "score": r.match.score,
                "description covered": r.match.precision,  # how much of the description the class bar code covers
                "class covered": r.match.recall,  # how much of the class bar code the description covers
                "class has, description lacks": _names(vocab, r.match.only_b),
                "description has, class lacks": _names(vocab, r.match.only_a),
                "conflicts": _conflict_text(vocab, r.match, "the description", r.ref.code),
            }
            for r in ranked[:top]
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "score": st.column_config.ProgressColumn("score", min_value=0.0, max_value=1.0, format="%.2f"),
            "description covered": st.column_config.NumberColumn(format="%.2f"),
            "class covered": st.column_config.NumberColumn(format="%.2f"),
        },
    )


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
