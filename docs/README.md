# EAGLE Vocabulary Browser

Static site for GitHub Pages: `index.html` plus the tooltip texts in `tips/`.

## Tooltip languages

The texts behind the "?" icons are loaded from one file per language:

| File          | Language        |
|---------------|-----------------|
| `tips/en.js`  | English         |
| `tips/de.js`  | Deutsch         |
| `tips/no.js`  | Norsk (bokmål)  |

Each file is plain JSON wrapped in one call, `EAGLE_TIPS({ … });`. The wrapper lets the page load the file both on GitHub Pages and when `index.html` is opened straight from disk. Each entry looks like this:

```json
"LCC-1": {
  "label": "Abiotic, Non-Vegetated Surfaces and Objects",
  "tip": "Surfaces without plants, either built by people (e.g. roads, buildings) or made of natural materials like rock, sand or soil."
}
```

To change a text, edit only the `"tip"` value and commit. `label` is the official class name and is there for reference only. Keys starting with `_` are notes; `_about.code` must match the file name.

Keep the part inside `EAGLE_TIPS( … );` valid JSON: double quotes, a comma between entries, none after the last one. Pasting just that part into a JSON validator catches mistakes.

If an entry is missing or empty in `de.js` or `no.js`, the English text is shown instead.

### Adding a language

1. Copy `tips/en.js` to e.g. `tips/fr.js`, set `"code": "fr"` in `_about`, and translate the `"tip"` values.
2. In `index.html`, add the language to `LANGS` (search for `const LANGS`) and add a button next to the others (search for `data-lang="no"`).

## Notes

- The tip files work on GitHub Pages and when `index.html` is opened from disk, as long as the `tips` folder sits next to it.
- All tip texts were drafted by AI from the official EAGLE definitions and still need expert review.
