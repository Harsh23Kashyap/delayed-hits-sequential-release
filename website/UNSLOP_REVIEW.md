# Unslop review: study-035 site

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `references/signs.md`, checked against 3 screenshots from `qa/screenshots/`: desktop-home, phone-text-250 and tablet-text-200.

## Audit by group
- Surfaces and color: no gradients, glows, blobs or glass. One warm-tinted neutral ramp, one accent (brass #998b0f, ink #5f560a for text). Brass appears on the staircase, the chosen Z row, the chosen chart row, the key figure and two button borders.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, one mono with tabular figures for every number.
- Icons: none used, so none to fix.
- Spacing: 4px steps; sheets share one padding (20, 16 under 40rem).
- Copy: no exclamation marks, no hype words, labels and buttons without trailing periods. Every change names its reference (batch against sequential release, same slice, same Z).
- Components: one measured chart with one highlighted series; no badges or pills.
- Motion: one user-started, finite playback; opacity only; hidden under reduced motion.

## Signs found and fixed
1. Desktop: the label "one per timestep" ran off the right edge of the release trace. Moved under the staircase; "fetch completes" and "delayed hits queue" moved so no labels overlap.
2. Desktop: the delta chart scaled its mono labels to about twice body size on a wide screen, so the chart shouted over the evidence. Capped the chart at 720px.
3. Desktop: automatic hyphenation split words like "pa-per" in short paragraphs. Set hyphens to manual for paragraphs, list items and values.

## Checked and left as is
- Phone at 250% text: the release trace scrolls inside a named region instead of shrinking its labels; text columns read cleanly.
- Tablet at 200% text: evidence values stack under their labels and read cleanly.

QA after these fixes: `qa/qa-report.json`, 40 passed, 0 failed. Earlier failing reports stay in `qa/history/`.
