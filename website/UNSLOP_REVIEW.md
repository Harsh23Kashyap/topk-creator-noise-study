# Unslop review

Checklist: the signs list in Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots opened: 3 (desktop home, tablet at 200% text, phone at 250% text), from QA run 2.

## Direction

- Product: a reproduction page for one game theory paper, plus a tool to compare two noise models in one setting.
- Character: exact, quiet, printed.
- World: a printed ranking card. Cool off-white paper, slate ink, one deep teal accent.
- Bright element: the seed strip on the PoA ruler, with the bound as the only warm line.

## Signs checked

| Group | Found | Fix |
|---|---|---|
| Surfaces and color | none: one neutral page, one raised panel with a hairline, no gradient, glow or blob | kept |
| Type | none: weights 400 and 500, sentence case, tabular figures in the table and result line | kept |
| Icons | none used | kept |
| Spacing | none: 4px steps throughout | kept |
| Copy | none: no greeting, no exclamation, labels without trailing periods, numbers with denominators | kept |
| Components | chart tick labels used 2 decimals (1.77) while the bound label used 3 (1.765), one number in two formats | ticks now use 3 decimals |
| Components | chart labels were fixed pixel sizes inside the SVG, so they did not grow with enlarged text and read small at 200% | tick and row labels now sized in rem, row labels moved above their rows so they do not collide with the marks |
| Landing and hero | none: one asymmetric split, one text link as the action, no badge | kept |
| Visuals | one visual, the measured chart | kept |
| Motion | none on load; one user-started, finite step-through, hidden under reduced motion | kept |
| Template look | not the default grey and Inter: tinted paper ramp, Seravek, Charter and Menlo | kept |

## Enlarged text

- Tablet at 200%: one column, every heading and paragraph reads; the table fits; the export button stays visible.
- Phone at 250%: one column, no sideways scroll (QA check). The long heading word hyphenates instead of overflowing, which was the QA run 1 failure. The seed table scrolls inside its own labelled region.

## After the fixes

QA run 3 passed 39 of 39 checks, including no overflow and no squeezed text at 200% and 250%. The screenshot budget (3) was spent on run 2, so the moved chart labels were checked by QA only, not looked at again as images.
