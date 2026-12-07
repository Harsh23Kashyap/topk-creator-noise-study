# UI spec: Top-K recommendation under Gaussian user noise

## Audience and job

A researcher in algorithmic game theory or recommender systems, and the paper's authors. In under a minute they should learn the question (does the price of anarchy bound depend on Gumbel noise), what the paper proved, what we reproduced, and what changed under Gaussian noise. Then they pick one setting (beta, n, K), see the 10 instances under both noise models against the bound, and export that cell with provenance.

## Type pairing

Seravek for headings and control labels (humanist sans, reads like a printed ranking card). Charter for running text. Menlo for figures, with tabular numbers. All three ship with macOS; fallbacks are system-ui, Georgia and ui-monospace. Weights 400 and 500 only. Sentence case everywhere.

## Palette with contrast

The research object is a ranked list of K slots shown to users, filled by competing creators. The world is a printed results page: cool off-white paper, dark slate ink, one deep teal accent.

- Light: page #f4f6f5, ink #16211f, muted #4a5754, hairline #c9d1ce, accent #19424c (white text on accent for the primary button), Gumbel marks #5d6663, Gaussian marks #19424c, bound line #8a3b12.
- Dark: page #101615, ink #e3e9e7, muted #a6b2af, hairline #33403d, accent #7fb7c4, Gumbel marks #a6b2af, Gaussian marks #7fb7c4, bound line #e39a6b.
- Every pair is declared in palette.json and checked by `prt contrast`.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48. One gap inside groups (8 or 12), a larger one between sections (32 or 48).

## Layout archetype

Slot-rack split. First screen: left column holds the question, the paper's result and our verdict with its denominator; right column holds the application (setting picker and the strip chart). Below: disclosures for the paper, our reproduction, our extension, methods and limits, evidence, sources and licenses. One application view, one measured chart.

## Signature visualisation

A paired seed strip on a ruler that runs from PoA = 1 to the Theorem 1 bound of the selected cell. Two rows, Gumbel (the paper's model, control) above and Gaussian (our extension) below, 10 marks each, one per instance. A vertical line marks the bound. Marks are hollow squares for Gumbel and filled circles for Gaussian, so the two read apart without colour. The chart is a ruler, not a bar chart, because PoA is a ratio with a floor of 1 and a ceiling we care about.

## Control states

Selects for beta, n and K: default, hover (hairline darkens), focus (3px outline in ink), disabled none. Buttons: primary (accent fill, white text) for Export, secondary (hairline border) for Step through instances and Pause. Pressed state darkens the surface one step. Loading: status line with aria-busy. Error: plain sentence plus Retry.

## Motion

One user-started playback: Step through instances moves a highlight across the 10 seeds at 700 ms per step, then stops. Pause stops it. A hidden tab pauses it. Under reduced motion the button is hidden and every instance is shown at once. No animation on load.

## Copy tone

Plain and specific, numbers with denominators, limits next to the claim they limit. Each heading names its setting (noise model, dataset, n). No hype, no exclamation marks.

## References used

1. The paper's own Tables 1 and 3 (arXiv 2302.01971v2): rows of beta, columns of K, PoA values to 2 decimals. Decided the picker axes and the decimal format.
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent used twice per screen, no uppercase labels, hairlines instead of shadows.
3. Printed search results pages: decided the cool paper ground and the slot-rack framing.
4. Tufte-style strip plots of paired samples: decided marks on a common ruler instead of means with error bars.

## Data rule

Static copy uses only numbers in claims.json display_values (structural numbers such as table, theorem and arXiv ids are listed in claims-allow.txt). The application reads per-instance PoA values from data.json, which build/project_data.py projects from the validated results/eval/poa_eval.json after checking its sha256, and build/check_projection.py compares every value back.
