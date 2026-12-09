# EAGLE Eye User Guide

**EAGLE Eye** is an interactive assistant for EAGLE bar-coding. Paste or upload a land cover / land use class description (such as a CORINE Land Cover definition, national legend, or field guide), and the tool highlights which phrases correspond to **Land Cover Components (LCC)**, **Land Use Attributes (LUA)**, and **Land Characteristics (LCH)**, proposes concrete EAGLE elements and Bar Code Values (BCVs), and lets you review and refine the result.

EAGLE Eye is designed to support—not replace—expert judgment. Following the EAGLE Bar-Coding Manual, it only evaluates what is **explicitly stated** in the text and shows its reasoning for every suggestion so you can verify or override it.

---

## 1. Getting Started: Loading a Class Description

You can bring a class definition into EAGLE Eye in three ways:

* **Load a built-in example:** Use the **Example** dropdown above the text box (for instance, CLC 3.2.1 *Natural grassland*) to explore how the tool works.
* **Paste or type text:** Click **Edit** above the description box, paste your class definition, and switch back to **Annotated** (or press **Ctrl+Enter**) to see the results.
* **Upload a file:** Click **Upload** above the description box, or drag and drop a plain text (`.txt`) or Markdown (`.md`) file onto it.

If the analysis looks stale or the page seems stuck, **↻ Re-run** restarts the analysis from scratch. Your text and manual changes are kept.

### Tidying the Text

Text copied from PDFs, Word or the web often carries quirks that would be misread as structure: lines broken in the middle of a sentence, `•` bullets, non-breaking spaces or Markdown markup. EAGLE Eye therefore **tidies uploaded files and examples automatically** and shows a note such as *Tidied the text: joined wrapped lines (8)* above the text box. The tidied text replaces the description, so what you see is exactly what is analysed. Specifically it:

* joins lines that only wrap a sentence (a sentence runs on to its next full stop, even across line breaks),
* replaces special spaces, invisible characters and `•` bullets with plain ones,
* sets short title lines apart from the paragraph below, and
* removes Markdown markup (emphasis, links, quotes), keeping headings and list items on their own lines.

Text you type or paste in **Edit** mode is left as it is until you press **Tidy text** above the text field. Your manual changes follow the text, as long as the phrase they refer to is still there.

![Edit mode showing a pasted class description](images/edit-mode.png)
*Figure 1: Edit mode, with the Tidy text button above the text field.*

> **Tip for CLC and field guide texts:** Keep section headings intact (such as *This class excludes:*, *Generalisation:*, or *Particularities:*). EAGLE Eye reads these headings to interpret the text beneath them—for example, automatically marking excluded items as `X` and ignoring mapping-advice notes under *Generalisation*. If you copy text directly from a PDF, remove any stray figure captions or page headers so they are not misread as part of the definition.
>
> Longer sentences are read as a whole: an exclusion carries over a wrapped line (*areas that are not / covered by vegetation*), a limit such as *does not exceed 10 %* is not an exclusion, and a sentence that hands a case to another class (*… should instead be classified as “herbaceous vegetation”*) is set aside as not part of this class.

---

## 2. Reading the Workspace

The workspace has the **description** on the left and two tabs on the right: **Mapping** and **Matching**. The description always stays in view, so you can read the text while you work on either tab.

![EAGLE Eye workspace showing the annotated description on the left and the Mapping tab with the EAGLE elements pane and highlight details table on the right](images/workspace-overview.png)
*Figure 2: The workspace: annotated description (left) and the Mapping tab with the EAGLE elements pane and the highlight details table (right).*

1. **Description (left):** Displays your class text with every recognized term underlined and color-coded by EAGLE matrix block:
   * **Green** — Land Cover Components (`LCC`)
   * **Purple** — Land Use Attributes (`LUA`)
   * **Gold** — Land Characteristics (`LCH`)

   Above the text are the **Upload** and **Example** controls, the **Annotated / Edit** switch and **↻ Re-run**.
2. **Mapping tab → EAGLE elements:** Lists the concrete EAGLE elements found in the text, grouped into collapsible **Land Cover**, **Land Use**, and **Land Characteristics** panels. Below the heading, a **Context** pill (e.g., *agriculture*) shows the overall thematic domain inferred from the text to help disambiguate terms. Each entry displays the element's label, EAGLE code, hierarchy path, mention count (`×3`), and suggested **BCV badge**. The **⬇ Export to LCHS** button sits next to the heading (see section 6).
3. **Mapping tab → Highlight details:** Provides a tabular summary of every highlighted phrase in order of appearance, showing the matched text, assigned EAGLE element, BCV, confidence level, block type, and whether it is excluded.
4. **Matching tab:** Compares the description with the classes of a classification system (see section 5).

### Giving the Description More Room

Drag the thin **divider** between the description and the tabs to the right to make the description wider, or to the left to give the tabs more room. Double-click the divider to restore the default widths. The width is remembered in your browser.

### Navigating Between Text and Elements

The text and the element list are linked:

* **Click any highlight in the text** to automatically highlight and scroll to its corresponding EAGLE element in the EAGLE elements pane.
* **Click any EAGLE element in the pane** to light up all of its mentions in the text.

![Bidirectional highlighting between the annotated text and the EAGLE elements pane](images/bidirectional-selection.png)
*Figure 3: Clicking a highlighted phrase in the text lights up its corresponding EAGLE element in the EAGLE elements pane.*

---

## 3. Understanding Suggestions and Bar Code Values

### Checking *Why* a Class Was Chosen

Click the blue **`?`** icon next to any element in the **EAGLE elements** pane to open its reasoning bubble. For a resolved concrete class, this shows:

* Why the tool matched that specific EAGLE element (e.g., definition similarity or surrounding context)
* Its official Eionet definition
* Alternative candidate elements that were considered

![Reasoning popover for a resolved EAGLE element](images/why-this-class-resolved.png)
*Figure 4: Clicking the `?` icon next to a resolved element displays its Eionet definition, matching rationale, and alternative candidates.*

If a phrase clearly refers to a matrix block (such as *moderate human influence* or *human interference*) but does not map to a single specific EAGLE element, it appears with a **`type only`** badge so you can decide whether to assign a specific element manually.

![Reasoning popover for a type-only match](images/why-this-class-popover.png)
*Figure 5: A `type only` reasoning bubble explaining why a general phrase was not mapped to a single concrete element.*

### How Bar Code Values (BCVs) Are Suggested

EAGLE Eye reads the wording around each element—sentence by sentence and clause by clause—to propose a Bar Code Value following the EAGLE Bar-Coding Manual:

| BCV | Meaning | Example wording cues read by EAGLE Eye |
| --- | --- | --- |
| **X** | Excluded | *not drained*, *without trees or shrubs*, *does not include*, *are excluded*, or items under an *Excludes* heading |
| **1** | Optional | *frequently / often including*, *e.g.*, *such as*, *also occur*, *is tolerated*, *may*, *can*, or items under *Particularities* |
| **2** | Selective mandatory | *A or B*, *either A or B*, *can be non-irrigated or irrigated* |
| **3** | Cumulative mandatory | *A and B*, *A, B and C* — or plainly stated defining elements |
| **4** | Paired mandatory | *at least two of A, B, C* |
| **5** | Exclusive | *only A*, *exclusively A* (at most one per block) |

> **Degrees such as *dominant*, *predominantly* or *sparse*:** EAGLE has no element for these words. EAGLE Eye links them to the closest elements and flags them as approximations: *dominant / predominantly / mainly* → **Percentage Occurrence** (give the share as a value), *sparse / occasional / rare / few* → **Scattered Pattern**.

> **What does a dashed `BCV 3` badge mean?**
> When an element is stated plainly without an explicit logical cue (like *and* or *may*), EAGLE Eye defaults to `BCV 3` (defining) and displays the badge with a **dashed border** to flag it as *assumed*. Always give dashed badges a quick check during review.

---

## 4. Reviewing and Correcting the Mapping

Because automated text analysis is only a starting point, EAGLE Eye lets you correct every part of the bar code directly in the interface.

### Changing a Class or Bar Code Value

Click any highlight in the text to open the editing panel above the EAGLE elements pane:

* **Change an assigned element:** Search for the right EAGLE element—suggestions nearest in the EAGLE hierarchy are marked with a **`★`** at the top of the list.
* **Change a Bar Code Value:** Use the **Bar code value** selector to set `X`, `1`, `2`, `3`, `4`, or `5` manually.
* **Remove or revert:** Click **Remove highlight** to dismiss a false hit, or **Reset to automatic** to undo a manual override.

![Editing panel for overriding an EAGLE element and Bar Code Value](images/override-panel.png)
*Figure 6: The override panel showing the searchable EAGLE element dropdown (`★` suggestions), BCV selector, and reset/remove controls.*

### Handling Grouped Highlights

Some phrases represent multiple EAGLE elements at once—for example, a negated list such as *(not drained, irrigated, sown, fertilized)*. When you click a grouped highlight, EAGLE Eye asks which of the individual elements you want to edit.

![Picker for selecting an individual element within a multi-element highlight](images/multi-class-picker.png)
*Figure 7: Selecting which individual EAGLE element to modify inside a multi-element highlight.*

### Adding a Missing Highlight

If the tool missed a relevant term, drag your mouse over any unhighlighted word or phrase in the text, then pick an EAGLE element in the editing panel. Your selection snaps cleanly to whole words and replaces any overlapping automatic highlights.

![Selecting unhighlighted text to add a new EAGLE highlight](images/add-highlight.png)
*Figure 8: Highlighting an unannotated phrase in the text to manually assign an EAGLE element.*

### How Manual Edits Are Tracked

Every manual change is marked with a **double underline** in the text and a **`manual`** tag in the element list. Your corrections are anchored to the wording itself: if you switch to **Edit** mode to fix a typo or tweak another sentence, your manual overrides stay intact as long as their underlying phrase remains in the text.

![Double-underlined manual override in the text and manual tag in the EAGLE elements pane](images/manual-override.png)
*Figure 9: Manual overrides are indicated by a double underline in the description and a `manual` tag in the EAGLE elements pane.*

---

## 5. Matching the Description to a Classification System

The **Matching** tab asks: *which class of an existing classification system does this description correspond to?* Choose the system next to **Classification system:** (for example **CLC**, the CORINE Land Cover classes bar-coded in the `eagle-barcoding-results` library). EAGLE Eye compares the bar-coded EAGLE elements of your description with the bar code of every class and ranks the classes by fit. The best match is named above the table. If the second class is close, it is named too.

![The Matching tab with the ranked classes, the statistics dumbbell and the Class vs. Description element bubbles](images/matching-tab.png)
*Figure 10: The Matching tab: classes ranked by how well they fit the description.*

Use **Classes shown:** to set how many classes the table lists. Each row shows:

* **Score:** the fit between the description and the class (1.00 = the same bar code).
* **Statistics:** a dumbbell on a 0–1 line with two dots. The **blue** dot is how much of the *description* the class covers; the **orange** dot is how much of the *class* the description covers. Hover over the dots to see the values. Dots close together near the right mean a good fit in both directions.
* **Class vs. Description:** every element as a bubble. A plain bubble is in both. **◆** marks an element that only the *class* has, **▤** one that only the *description* has. Hover over a bubble to see the element's code and what the class has instead.
* **Conflicts:** elements that the class excludes (`X`) but your description requires.

A shared element counts fully; a parent, child or sibling element counts in part; an element the class excludes counts against it. The ranking is a decision aid, not a decision: it is only as good as the bar code of the description (see section 4 for correcting it).

---

## 6. Exporting Your Result

Once you are satisfied with your EAGLE bar code, click **`⬇ Export to LCHS`** next to the **EAGLE elements** heading on the **Mapping** tab.

Without needing to know ISO technical details, this button hands your completed EAGLE bar code to a companion converter (`eagle-iso-mapper`) that translates it into an XML file you can import directly into the **FAO Land Characterisation System (LChS)** software.

Because the converter currently carries over **Land Cover Components (LCC)** and a small set of characteristics (irrigation, rice, and hops), the export dialog will clearly list any elements from your analysis (such as Land Use Attributes or other characteristics) that could not be included in the XML file.
