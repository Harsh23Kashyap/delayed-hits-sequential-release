# UI spec: study-035 site

## Audience and job
Readers: Justine Sherry's group and an admissions reader who knows caching but has not read this package. Job in under a minute: see the question, what "Caching with Delayed Hits" showed, what we reproduced and how close it came, and what our sequential-release extension measured. Then pick a fetch latency Z, read its evidence, compare it with another Z and export the pair as a file a bundled checker accepts.

## Direction
- Product: a study sheet for one cache paper and one small extension, read by networking researchers.
- Character: exact, patient, a little mechanical.
- World: logic-analyser timing diagrams and simulator logs. A miss is a signal that goes high for Z timesteps; requests arriving while it is high wait under it.
- Moment: the release trace on the first screen, and the delta chart in the bench. Nothing else carries color.
- Signature: the release trace. One fetch window drawn as a raised signal line, queued delayed hits as ticks under it, released at one edge (batch, the paper's rule) or as a staircase, one per timestep (sequential, ours). The staircase alone is drawn in brass.

## Type pairing
Futura (fallback Avenir Next, Century Gothic, sans-serif) for headings and labels at weight 500; Iowan Old Style (fallback Palatino, Georgia, serif) for running text at 400; SF Mono (fallback Menlo, ui-monospace) with tabular figures for every Z value, delta, interval and count. Sizes: 14, 16, 18, 22, 30 px on a 1rem = 16px base, sentence case throughout.

## Palette with contrast
Neutral ramp tinted slightly warm, like paper under a bench lamp. Accent brass #998b0f marks only the staircase, the chosen Z and the primary button border. Brass used as text uses the darker ink #5f560a. Every pair and its kind is in `palette.json`; the QA runner checks them (`prt contrast`).

- Light: page #f5f4ee, surface #ffffff, text #1c1b16, secondary #45433b, muted #5e5b52, hairline #d6d3c7, brass ink #5f560a.
- Dark: page #14130f, surface #1e1d18, text #eceae1, secondary #c4c1b6, muted #a3a095, hairline #3a3830, brass #cdbb34.

## Spacing
4px grid. Section gap 48, group gap 24, inside a group 8 to 12. Page edge 24 on phone, 32 above 48rem. Sheet padding 20.

## Layout archetype
Timing-diagram sheet. First screen: question, paper result and our finding with its denominator in the left column; the release trace with its control line beside it; one action ("Open the latency bench"). Below: the paper half beside our half under headings that each name their setting (batch release on the first half of the trace; sequential release on the held-out half). Then the latency bench, full width: Z list, evidence sheet, compare picker, export, and the one measured chart. Then closed disclosures: methods and limits, evidence by claim, sources and licenses. One column under 48rem; `.stack-grid` and `.pair-list` from the starter keep 200% and 250% text readable.

## Signature visualisation
Release trace (schematic, no numbers on it): a time axis, a fetch line that rises at the miss and falls Z timesteps later, ticks for requests queued during the fetch. Two lanes under the fall: batch, where every tick drops at the same edge, and sequential, where ticks drop one per step as a brass staircase. The one measured chart is separate: delta (sequential minus batch improvement) with its 95% interval at Z = 5, 20 and 100 on one axis with a 0 line; the chosen Z carries the brass.

## Control states
Buttons and radio rows: rest (hairline border), hover (surface step), focus (3px outline in current text color), pressed (surface step darker), selected (brass left rule and `aria-checked`/`checked`), disabled not used. Export button shows "Saved file" in a status line after download. Every control is at least 44px tall.

## Motion
One user-started playback in the release trace: "Play release" steps through 6 states (miss, three queued requests, fetch completes, batch edge, staircase) at 700 ms each, then stops. Pause and Reset beside it, a text line states playing, paused or done. A hidden tab pauses it. Under reduced motion the Play button is hidden and the final state is drawn. No other animation; hover uses color only.

## Copy tone
Plain, specific, numbers with denominators, limits beside the claim they limit. No exclamation marks, no hype, no trailing periods on labels. The finding is called small, because it is: about one sixteenth of the planned minimum detectable effect.

## References used
1. The paper's own timeline figures of a miss and its delayed hits: informed the release trace, which redraws that idea as a signal line.
2. Logic-analyser timing views (high and low signal lanes on a shared time axis): informed the two release lanes and the mono step labels.
3. Unslop by Damir Sokolovsky, `references/signs.md`: informed the single accent, sentence case, no glows or gradients, one chart with one highlight color.
4. The dataviz skill's rule of one highlighted series on muted marks: informed the delta chart, where only the chosen Z is brass.
