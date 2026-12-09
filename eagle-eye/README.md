<p align="center">
  <img src="images/eagle-eye-logo.jpg" alt="EAGLE Eye Logo" width="400"/>
</p>

# 🦅 EAGLE Eye

Paste or upload a land cover / land use class description and see which parts of it
speak about the three EAGLE building blocks:

| Block | Meaning | Colour |
| --- | --- | --- |
| **LCC** | Land Cover Components | green |
| **LUA** | Land Use Attributes | purple |
| **LCH** | Land Characteristics (parameters, patterns, management, status) | gold |

Left: the text, with every recognised term highlighted. Right: the element pane with the
EAGLE elements found. Click a highlight to light up its class on the right, or click a
class to light up all its mentions in the text.

How it came about (inputs, preparation, mapping, ISO output): [docs/process.md](docs/process.md).

## Run

```bash
uv run streamlit run app.py
```

Tests: `uv run pytest` (they include the bar coding manual's worked examples)

## Hosted deployment (e.g. render.com)

* **Password.** Set the environment variable `APP_PASSWORD` and visitors must enter it
  before anything of the app is shown (`eagle_eye/auth.py`). Without the variable the app is
  open, which is what you want for local runs. There is no default password. It is one
  shared password, a barrier against casual visitors and not a user management.
* **Loading.** A small server needs a while to start: the page shows its title at once with
  a spinner while the analysis code is imported and the vocabulary and language models are
  loaded (once per server start). The XML converter loads in the background; until it is
  ready the *Export to LCHS* panel says so and shows the download button as soon as it can.

## Examples

The *Example* menu lists the `.txt` and `.md` files in `config/examples/`; choosing one
replaces the description. The file name (without extension) is the label, the list is
sorted by name. The page starts with an empty description, so a first visit is quick and
visitors choose what to look at. The folder is read on
every interaction, so adding, editing or removing a file needs no restart. Files starting
with `.` or `_`, README files and empty files are skipped. Set `EAGLE_EYE_EXAMPLES_DIR` to
read another folder (e.g. a mounted volume on a hosted deployment).

## Tidying a text before the analysis

Uploaded files and examples are tidied first (`eagle_eye/prepare.py`), so the analysis reads
one sentence per sentence and nothing but words. The tidied text replaces the description
(the Edit view shows it) and a note says what was done. Text typed or pasted in the Edit view
is left as it is until you press **Tidy text** above the text field; manual changes follow
the text where it is still found.

* **Plain text:** special and invisible characters (non-breaking spaces, soft hyphens, tabs)
  become plain spaces, `•`/`–` bullets become `- `, a short title line gets a blank line below
  it, and lines that only wrap a sentence are joined. A sentence runs on to its next full stop
  (`!`, `?`, `:` and `;` count too), even across lines and even when that full stop belongs
  to an abbreviation: a wrong join does less harm than a cut through the middle of a sentence.
  A blank line, a list item or a Markdown heading always starts a new block.
* **Markdown** (`.md`, or text that looks like Markdown): parsed with markdown-it-py and
  flattened. Emphasis, links, quotes and code markup go, headings and list items keep their own
  lines, table rows become one line each, then the plain-text steps run.

## Correcting the result and exporting

* **Change an element:** click a highlight; the panel above the element pane lets you pick a
  different EAGLE element (searchable; ★ marks suggestions, nearest in the EAGLE hierarchy
  first). *Reset to automatic* undoes it, *Remove highlight* drops a false hit. A highlight
  that stands for several elements (a negated list) asks which one you are changing.
* **Add a highlight:** select some text, then pick a class in the same panel. The
  selection snaps to whole words and replaces any automatic highlights it covers.
* Manual changes show a double underline and a *manual* tag, and survive edits of the text
  as long as their wording is still there.
* **Bar code values:** every class carries a suggested bar code value (the BCV badge; a
  dashed badge means "assumed": no cue in the text). Select a highlight and use *Bar code
  value* to set it yourself.
* **Export ISO LChS XML:** *Export to LCHS* (next to the EAGLE elements heading) downloads the class as ISO 19144-2 LChS XML for the
  FAO LChS tool. The conversion is done by the sibling project `eagle-iso-mapper` (set
  `EAGLE_ISO_MAPPER_DIR` if it is not next to `eagle-eye`): the class is written as a
  one-class EAGLE barcoding matrix, which the mapper converts with its SSSOM crosswalk.
  EAGLE Eye sends every bar coded element; what the XML carries (land cover, land use,
  characteristics) is up to the mapper and its options. The first export after starting the app waits
  for the mapper to finish importing (it is loaded in the background at start).

## How it works

**Step 1, spotting (`eagle_eye/extractor.py`).** Two kinds of evidence are pooled and the
longest, strongest non-overlapping spans win:

1. **Curated rules** (`eagle_eye/lexicon.py`): everyday wording and patterns that EAGLE
   labels do not contain, e.g. *rocky areas*, *no human influence*, negated management
   lists such as *(not drained, irrigated, sown, fertilized)*, percentage ranges, heights.
2. **EAGLE matrix labels** (`data/eagle_vocabulary.json`, 979 elements of matrix v3.2),
   matched on lemmatised tokens, so *shrub clearance* beats *shrub*.

**Step 2, choosing the concrete class (`eagle_eye/resolver.py`).** Each span becomes one
or more EAGLE elements, with a confidence (●●●/●●○/●○○) and the reasons behind it:

* **Definitions.** Every element carries its Eionet definition. The resolver compares the
  span and its sentence with the definitions (TF-IDF), offers elements whose definition
  names the wording (*arable land* → Commercial Crop Production), and lets the
  *Excludes* notes veto an element (reeds are excluded from "Grasses, Sedges, Rushes, Cereals").
* **Whole text.** Thematic domains (AGRI, FRST, ...) and the families of the other
  elements found make some candidates more plausible; the element pane summarises the context.
* **Hierarchy.** Headings cannot describe a land unit, so *mowing* becomes "Mowing Applied,
  Frequency Unspecified"; a more specific child is taken only when the text names what sets
  it apart (*extensive grazing* → "Extensive, Freerange Grazing"). This follows the bar
  coding manual: only explicit wording counts, nothing is inferred.
* **Negation.** *(not drained, irrigated, sown, fertilized)* becomes one excluded element
  per activity (bar code value X in the manual's "Natural Grassland" example), while
  *non-irrigated* becomes the element "No Irrigation".
* **Patterns and parameters** are linked to the land cover they describe (*scattered* →
  Trees); a share applying to trees becomes Crown Cover Density.
* **Quantifiers.** EAGLE has no element for degrees such as *predominantly*, *dominant*,
  *mainly*, *sparse* or *occasional*. They are linked to the land cover they describe and
  shown with the closest elements, flagged as approximations: *predominantly / dominant /
  mainly / majority of* → Percentage Occurrence (a share: give the percentage as a value,
  a majority is usually > 50 %), *sparse / occasional / rare / few* → Scattered Pattern
  ("occurs only sporadically, is not dominating"). *Occasional grazing* stays the management
  element of that name.
* **Longer sentences.** Lines that only wrap a sentence (text from a PDF or a hard-wrapped file)
  do not end it, so "that are not / covered by vegetation or impervious materials" is still
  one exclusion. *Does not exceed 10 %* is a limit, not an exclusion. A sentence that hands a
  case to another class ("... should instead be classified as *herbaceous vegetation*") is set
  aside as a whole, like the guide's generalisation advice. An element that is excluded in a
  sentence and named again in it (without "but" or "however" in between) restates the exclusion
  instead of becoming a second, positive entry. *Construction activities / sites* are Areas
  Under Construction (LUA), not artificial surfaces.

The element pane shows each element's confidence, a "why this element" panel (reasons,
definition, alternatives) and the context. Wording without a matching element (e.g.
*moderate human influence*) stays "type only".

**Step 3, bar code values (`eagle_eye/barcode.py`).** The logic of the wording is read
with the manual's bar code value definitions, per clause. Cues in front of an element apply
to it and what follows; cues after it apply to what came before.

| Value | Meaning | Read from |
| --- | --- | --- |
| X | excluded | *not drained*, *without trees or shrubs* (the whole group), *does not include*, *are excluded* |
| 1 | optional | *frequently / often including*, *e.g.*, *such as*, *also occur*, *is tolerated*, modals (*may*, *can*) |
| 2 | selective mandatory | *A or B*, *either A or B*, also after a modal (*can be non-irrigated or irrigated*) |
| 3 | cumulative mandatory | *A and B*, *A, B and C*; a plainly stated element is taken as defining and marked *assumed* |
| 4 | paired mandatory | *at least two of A, B, C* |
| 5 | exclusive | *only A*, *exclusively A* (one per block) |

For the "Natural Grassland" definition this gives the manual's own bar code: grassland 3,
rocky areas / trees / shrubs / scattered / nature conservation / shrub clearance 1, and
drained / irrigated / fertilized X. Parameter values (*more than 50 %*) are not bar coded.

**Manual and CLCplus practice.** The manual takes an element that the text states plainly,
with no cue, as defining (3, shown as *assumed*), and EAGLE Eye follows it. The CLCplus Core
barcodes of the CLC classes (`../eagle-barcoding-results`) differ for elements the guide names
in its *applicable for* and *includes* lists: 2 was the most common value there (38 % and 31 %
of the cases, against 20 % for 3). That is a tendency by one author, and these barcodes need
not aim at describing the text; so the value is not changed. Each affected class carries a
note (help bubble, "CLCplus practice" column of the details table) with what the CLCplus
barcodes would give. `uv run python scripts/evaluate_library.py --lists` reproduces the
figures, and without `--lists` compares EAGLE Eye with the whole library.

**Value 2 needs a partner.** The manual says selective (either-or) values never stand alone.
If only one element has 2, its reasons say so; the value is kept, since the missing partner is
more likely an element the tool did not find than a wrong value.

**Sections of the CLC illustrated guide (`eagle_eye/sections.py`).** The guide writes every
class in the same structure; its headings change how the wording below them is read:

| Heading | Treatment |
| --- | --- |
| *This class is not applicable for:* / *This class excludes:* | named elements are excluded (X), unless the class names the same element as part of itself elsewhere: then the line only describes an instance of another class, and the wording is shown dotted grey and not counted |
| *Generalisation:* | mapping advice (minimum widths, 25 ha), not class content: shown dotted grey, not counted |
| *Particularities:* / *Particularity of class 321: …* | special cases, read as optional (1); their own sub-headings belong to them |

Other headings (*Clarification*, *applicable for*, *includes*) are class content and read
as usual. Headings need their colon; text without them is read as before. The "Highlight
details" table shows the section of every highlight.

**Wording variants.** Matching ignores case and works on stems (Snowball English, plus
-ise/-ize spellings and compounds such as *grassland* → *grass*), so *Grassland*,
*grasslands* and *fertilised* / *fertilization* are one thing. A wording's confidence rests
on the wording and the text as a whole, not on the sentence it stands in, so every form of
it gets the same class and confidence.

## Classification systems

The page has the description on the left and two tabs on the right: **Mapping** (the EAGLE
elements and the highlight details) and **Matching**, which compares the described class with
the bar coded classes of a classification system. A system is a folder of bar coded class
JSON files in the format of the `eagle-barcoding-results` library (a sibling folder, or the
folder named in `EAGLE_BARCODING_RESULTS_DIR`); CLC is the one that ships with it. Every folder
with readable classes appears as a system.

The divider between the description and the tabs can be dragged to give the description more
room (double-click it to reset); the width is remembered in the browser
(`eagle_eye/frontend/splitter.js`).

The Matching tab ranks the classes of the chosen system by how well the EAGLE elements of the
description fit their bar codes. Each row shows the score, a dumbbell with the two coverages
(blue: how much of the description the class covers; orange: how much of the class the
description covers; hover for the values) and the elements as bubbles: plain ones are in both,
**◆** marks an element only the class has, **▤** one only the description has. Classes that
exclude (value X) an element the description requires are listed under Conflicts.

The code for two more views is kept in `systems_view.py` but not shown yet: pairs of classes of
one system whose bar codes overlap (similarity 1.00 = not told apart by their EAGLE elements,
for CLC for example coniferous and mixed forest), and a crosswalk from each class of one system to
the closest classes of another (needs a second system folder). They are meant to return as a
top-level tab.

The measure (`eagle_eye/matching.py`) is a soft F1 over the elements with a positive bar code
value: a shared element counts fully, a parent, child (0.7 per step) or sibling (0.2) element
in part, an element the other side excludes counts against it. Values 2 and 4 weigh 0.75
and 5 weighs 0.5. The ranking is a decision aid, not a decision: `scripts/evaluate_ranking.py`
checks it against the 44 CLC classes by analysing each description and ranking all classes.
The right class comes first for 48 % of them, among the first three for 68 %, and among the
first five for 75 % (mean reciprocal rank 0.61). The descriptions are what the expert
bar codes were made from, so this is a consistency check, not an independent test, and it
inherits the recall and precision of the text analysis.

## Vocabulary

`data/eagle_vocabulary.json` is generated from the EAGLE Barcoding Template 3.2, the
3.2 change-log workbook (element types, LC/LU relevance) and the Eionet EAGLE vocabulary
(definitions, includes/excludes notes, thematic domains, parameter units):

```bash
uv run --group build python scripts/build_vocabulary.py [BARCODING_DIR] [EIONET_CSV]
```

Without `EIONET_CSV` the vocabulary is downloaded from dd.eionet.europa.eu.

## Layout

```
app.py                  Streamlit page
config/examples/        example descriptions (.txt / .md) for the Example menu
eagle_eye/extractor.py  step 1: matching, overlap resolution, data model
eagle_eye/resolver.py   step 2: concrete class, confidence, reasons
eagle_eye/analysis.py   text in, annotated analysis (element pane entries) out, manual overrides applied
eagle_eye/barcode.py    step 3: bar code values from the logic of the text
eagle_eye/sections.py   CLC guide sections (not applicable for, excludes, generalisation, particularities, lists)
eagle_eye/overrides.py  manual corrections anchored to spans of the text
eagle_eye/nomenclature.py classification systems (folders of bar coded classes)
eagle_eye/matching.py   bar code similarity: ranking, internal and cross-system comparison
eagle_eye/systems_view.py the "Matching" tab of the page
eagle_eye/isoexport.py  ISO 19144-2 LChS XML via the eagle-iso-mapper
eagle_eye/lexicon.py    curated rules
eagle_eye/vocabulary.py EAGLE matrix loader
eagle_eye/frontend/     small component: annotated text + element pane, click handling; splitter.js (draggable divider)
eagle_eye/readers.py    upload readers (txt, md; Word/PDF plug in here)
eagle_eye/examples.py   reads config/examples
```
