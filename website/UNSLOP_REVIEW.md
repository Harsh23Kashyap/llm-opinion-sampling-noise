# Unslop review

Check list: unslop signs.md by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: qa/screenshots/desktop-home.png and phone-text-250.png after QA run 1, tablet-text-200.png after the last run (3 of 3 allowed).

## Signs found and fixed

- Charts: the distance rulers and the D chart used a stretched SVG (preserveAspectRatio none), so round marks drew as ellipses on wide screens. Marks are now placed by percentage in an unscaled SVG and stay round.
- Charts: model labels were SVG text, which shrank with the chart and read as squeezed at 250% text on a phone (QA run 1). Labels and values are now HTML beside the mark track and stack under 30rem.
- Type: automatic hyphenation split words mid-line in body prose ("vari-ation", "knowl-edge"). Body prose now uses manual hyphenation only.
- Layout: the two half headings overflowed a 390px phone at 250% text because "GlobalOpinionQA" could not break. Break points were added inside the dataset names.
- Layout: the loaded-status line was hidden by clipping and was flagged as squeezed text at 200%; it is now hidden outright once data has loaded.

## Signs checked and absent

- Surfaces and color: one paper surface and one raised step, no gradients, glows or blobs. The accent marks D above the margin and the finding rule only.
- Type: weights 400 and 600, sentence-case labels, tabular figures in the table and chart values, no uppercase tracking.
- Icons: none; no emoji.
- Copy: no greeting, exclamation marks or hype words; every headline figure is a claim from claims.json with its denominator.
- Components: one chart with one highlight color, no pills or badges.
- Motion: one user-started, finite step-through; hidden under reduced motion and paused on a hidden tab.

## Left as is

- The evidence table scrolls sideways inside its labelled region at 200% and 250% text, so the page itself never does.
