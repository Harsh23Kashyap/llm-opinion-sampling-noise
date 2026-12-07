# UI spec: sampled answers against a 30-draw sample

## Audience and job

A reader who knows language models but not this paper: a professor, a student or a reviewer. They should leave knowing what the paper measured, which part of its sampled-versus-verbalized gap we traced to drawing only 30 answers, and how to check one question cluster themselves. The working job: pick a question cluster, read the three distances for each model, compare two models and export the reading with its provenance.

## Visual direction from the research object

The object is a survey tabulation: a group's answer shares on one multiple-choice question, and a model's guess at those shares, scored by total variation (TV), a distance from 0 to 1. Survey bureaus print these as crosstab sheets: ruled rows, a stub column of labels, right-aligned figures, a thin rule under each block. The page is set as one such sheet. The signature visualisation is a distance ruler per model: one horizontal TV scale with three marks on it, the verbalized distribution (V), the expected distance of a 30-draw sample from V, and the sampled sequences (Seq). The stretch from the 30-draw mark to the Seq mark is D, the gap left after sampling noise; it is the only element drawn in the accent.

## Type pairing

- Georgia for headings and text (system serif, tabular old-style figures off).
- Avenir Next, falling back to Helvetica Neue and system sans, for stub labels, controls and chart labels.
- SF Mono, falling back to Menlo and ui-monospace, for figures, cluster ids and hashes, with tabular numerals.
- Sizes: 1rem body, 0.875rem labels, 1.25rem section heads, 1.75rem title; weights 400 and 600 only.

## Palette with contrast

Light: paper #f7f6f2, ink #1d1d1b, muted ink #55534d, rule #8a867b, accent #0070d8. Dark: paper #15171a, ink #e9e7e1, muted #a8a59d, rule #4a4c50, accent #6cb2f2. Every text and line pair is declared in palette.json and checked by `prt contrast` (text at least 4.5:1, rules and marks at least 3:1).

## Spacing

4px base. Rows 8px apart inside a block, 24px between blocks, 48px between sections. Content column at most 72rem; prose at most 40rem.

## Layout archetype

Crosstab sheet split. First screen: the question, the paper's finding and our finding with its denominator and control on the left; one saved cluster's distance rulers on the right with a single action to open it in the bench. Below: the paper half beside our half, each under a heading that names its setting. Then the cluster bench (cluster list, model compare picker, evidence table, export), then one measured chart of per-model D against the 0.015 margin, then closed disclosures for methods, limits, evidence, sources and licenses.

## Control states

Buttons and selects: 44px minimum, 1px rule border, ink text; hover darkens the surface one step; focus is a 3px outline in ink; pressed state uses `aria-pressed`. Disabled export is never shown; export always works once data has loaded.

## Motion

One user-started, finite step-through in the bench that walks the five models of the chosen cluster, one per 900 ms, and stops at the last. It pauses on a hidden tab. Under reduced motion the Play control is hidden and all five rows show at once. No other animation.

## Copy tone

Plain statements with denominators. Every headline figure is printed from claims.json; per-cluster figures come from results/run-1/pairs.jsonl through build/project_data.py, which asserts the validation passed and the input hashes match, and build/check_projection.py recomputes them. GlobalOpinionQA questions are shown by number, not text; NYT clusters by book title.

## References used

1. Pew Research Center topline and crosstab PDFs: ruled stub-and-figure layout, right-aligned shares; decided the sheet archetype.
2. Edward Tufte, range-frame and dot-dash plots: a ruler with marks and no box; decided the distance ruler.
3. Table 1 of the paper itself (arXiv 2411.05403v1): rows per model, columns per expression method; decided the model order and the V and Seq naming.
4. Unslop signs (Damir Sokolovsky, CC BY 4.0, commit 620163e): one accent used for one meaning, sentence-case labels, one chart with muted grid; decided where the accent is allowed.
