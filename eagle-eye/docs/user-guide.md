# EAGLE Eye User Guide

**EAGLE Eye** is an interactive assistant for EAGLE bar-coding. Paste or upload a land cover / land use class description (such as a CORINE Land Cover definition, national legend, or field guide), and the tool highlights which phrases correspond to **Land Cover Components (LCC)**, **Land Use Attributes (LUA)**, and **Land Characteristics (LCH)**, proposes concrete EAGLE elements and Bar Code Values (BCVs), and lets you review and refine the result.

EAGLE Eye is designed to support—not replace—expert judgment. Following the EAGLE Bar-Coding Manual, it only evaluates what is **explicitly stated** in the text and shows its reasoning for every suggestion so you can verify or override it.

---

## 1. Getting Started: Loading a Class Description

You can bring a class definition into EAGLE Eye in three ways:

* **Load a built-in example:** Use the **Example** dropdown below the text box (for instance, CLC 3.2.1 *Natural grassland*) to explore how the tool works.
* **Paste or type text:** Click the **Edit** tab at the top left of the description box, paste your class definition, and switch back to **Annotated** to see the results.
* **Upload a file:** Drag and drop or browse for a plain text (`.txt`) or Markdown (`.md`) file in the **Upload a text file** area below the description.

![Edit mode showing a pasted class description](images/edit-mode.png)
*Figure 1: Switching to the Edit tab to paste or modify a class description.*

> **Tip for CLC and field guide texts:** Keep section headings intact (such as *This class excludes:*, *Generalisation:*, or *Particularities:*). EAGLE Eye reads these headings to interpret the text beneath them—for example, automatically marking excluded items as `X` and ignoring mapping-advice notes under *Generalisation*. If you copy text directly from a PDF, remove any stray figure captions or page headers so they are not misread as part of the definition.

---

## 2. Reading the Workspace

The workspace is organized into three columns from left to right:

![EAGLE Eye three-column workspace showing the annotated description, compact EAGLE classes pane, and highlight details table](images/workspace-overview.png)
*Figure 2: The three-column workspace with the annotated description (left), EAGLE classes pane (middle), and highlight details table (right).*

1. **Description (Left):** Displays your class text with every recognized term underlined and color-coded by EAGLE matrix block:
   * **Green** — Land Cover Components (`LCC`)
   * **Purple** — Land Use Attributes (`LUA`)
   * **Gold** — Land Characteristics (`LCH`)
2. **EAGLE classes (Middle):** Lists the concrete EAGLE elements found in the text, grouped into collapsible **Land Cover**, **Land Use**, and **Land Characteristics** panels. At the top, a **Context** pill (e.g., *agriculture*) shows the overall thematic domain inferred from the text to help disambiguate terms. Each entry displays the element's label, EAGLE code, hierarchy path, mention count (`×3`), and suggested **BCV badge**.
3. **Highlight details (Right):** Provides a tabular summary of every highlighted phrase in order of appearance, showing the matched text, assigned EAGLE class, BCV, confidence level, block type, and whether it is excluded.

### Navigating Between Text and Classes

The text and the class list are linked:

* **Click any highlight in the text** to automatically highlight and scroll to its corresponding EAGLE element in the middle panel.
* **Click any EAGLE element in the middle panel** to light up all of its mentions in the text.

![Bidirectional highlighting between the annotated text and the EAGLE classes pane](images/bidirectional-selection.png)
*Figure 3: Clicking a highlighted phrase in the text lights up its corresponding EAGLE element in the class pane.*

---

## 3. Understanding Suggestions and Bar Code Values

### Checking *Why* a Class Was Chosen

Click the blue **`?`** icon next to any element in the **EAGLE classes** pane to open its reasoning bubble. For a resolved concrete class, this shows:

* Why the tool matched that specific EAGLE element (e.g., definition similarity or surrounding context)
* Its official Eionet definition
* Alternative candidate elements that were considered

![Reasoning popover for a resolved EAGLE class](images/why-this-class-resolved.png)
*Figure 4: Clicking the `?` icon next to a resolved class displays its Eionet definition, matching rationale, and alternative candidates.*

If a phrase clearly refers to a matrix block (such as *moderate human influence* or *human interference*) but does not map to a single specific EAGLE element, it appears with a **`type only`** badge so you can decide whether to assign a specific class manually.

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

> **What does a dashed `BCV 3` badge mean?**
> When an element is stated plainly without an explicit logical cue (like *and* or *may*), EAGLE Eye defaults to `BCV 3` (defining) and displays the badge with a **dashed border** to flag it as *assumed*. Always give dashed badges a quick check during review.

---

## 4. Reviewing and Correcting the Mapping

Because automated text analysis is only a starting point, EAGLE Eye lets you correct every part of the bar code directly in the interface.

### Changing a Class or Bar Code Value

Click any highlight in the text to open the editing panel above the class pane:

* **Change an assigned class:** Search for the right EAGLE element—suggestions nearest in the EAGLE hierarchy are marked with a **`★`** at the top of the list.
* **Change a Bar Code Value:** Use the **Bar code value** selector to set `X`, `1`, `2`, `3`, `4`, or `5` manually.
* **Remove or revert:** Click **Remove highlight** to dismiss a false hit, or **Reset to automatic** to undo a manual override.

![Editing panel for overriding an EAGLE class and Bar Code Value](images/override-panel.png)
*Figure 6: The override panel showing the searchable EAGLE class dropdown (`★` suggestions), BCV selector, and reset/remove controls.*

### Handling Grouped Highlights

Some phrases represent multiple EAGLE elements at once—for example, a negated list such as *(not drained, irrigated, sown, fertilized)*. When you click a grouped highlight, EAGLE Eye asks which of the individual elements you want to edit.

![Picker for selecting an individual element within a multi-class highlight](images/multi-class-picker.png)
*Figure 7: Selecting which individual EAGLE element to modify inside a multi-class highlight.*

### Adding a Missing Highlight

If the tool missed a relevant term, drag your mouse over any unhighlighted word or phrase in the text, then pick an EAGLE class in the editing panel. Your selection snaps cleanly to whole words and replaces any overlapping automatic highlights.

![Selecting unhighlighted text to add a new EAGLE highlight](images/add-highlight.png)
*Figure 8: Highlighting an unannotated phrase in the text to manually assign an EAGLE class.*

### How Manual Edits Are Tracked

Every manual change is marked with a **double underline** in the text and a **`manual`** tag in the class list. Your corrections are anchored to the wording itself: if you switch to **Edit** mode to fix a typo or tweak another sentence, your manual overrides stay intact as long as their underlying phrase remains in the text.

![Double-underlined manual override in the text and manual tag in the class pane](images/manual-override.png)
*Figure 9: Manual overrides are indicated by a double underline in the description and a `manual` tag in the class pane.*

---

## 5. Exporting Your Result

Once you are satisfied with your EAGLE bar code, click **`↓ Export XML`** above the class pane.

Without needing to know ISO technical details, this button hands your completed EAGLE bar code to a companion converter (`eagle-iso-mapper`) that translates it into an XML file you can import directly into the **FAO Land Characterisation System (LChS)** software.

Because the converter currently carries over **Land Cover Components (LCC)** and a small set of characteristics (irrigation, rice, and hops), the export dialog will clearly list any elements from your analysis (such as Land Use Attributes or other characteristics) that could not be included in the XML file.