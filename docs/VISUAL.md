# TerraLacuna · Field atlas 01

Approved direction for isolated prototype. This extends [DESIGN §§2–3](DESIGN.md). All screens inherit the rules below. [CSS tokens](../apps/web/shell/tokens.css) are the machine source. Preserve the locked subtitle and rectangle caveat. A broken survey grid frames the wordmark. Lead with the scientific question, then the comparison and a numbered specimen. Use open space and a shared baseline instead of enclosing every datum.

## Materials and primitives

Use paper behind the workspace, opaque panel behind evidence, unchanged cartographic fills in both modes. Follow system mode initially and offer an override. Set ink on paper, muted for supplementary text only. Body, meta, heading and title tokens define the type ramp. Tabular numbers for fractions and indices. Scale with browser zoom. Spacing follows u, small, gap, pad, large and wide. Border 1 px rule for separators, ink for boundaries. Controls 8 px radius, raised nav 16 px, maps square. Icons use 20 px viewBox, 1.75 px round lines and visible names or accessible labels. Never borrow Apple assets.

Stack base map 0, overlay 1, selection 2, floating tools 3, modal 4. Only tools use glass with top highlight, shadow and blur from tokens. One layer maximum. Against variable content enforce a solid backing if contrast fails. Opaque on user request, print, unsupported blur, slow device, increased contrast or reduced transparency. Drop blur first on missed frames. Keep every value and legend visible. Aim 4.5:1 text and 3:1 boundaries. Test with forced colours and actual backgrounds.

Button min 44×44, visible verb, native disabled with adjacent reason, hover tint only for fine pointers, press .97 scale in 100 ms, 3 px focus ring with 3 px offset. Switch supplies checked state and text. Tabs retain selection using arrows and Home/End or native radios. Label range inputs with current units. Sheets anchor to trigger, enter from 6 px in 180 ms, exit in 130 ms with token ease. Retarget transitions from current position. Use immediate toggles for frequent steps. Tooltips appear after 450 ms or immediately on focus, skip delay for neighbours within 300 ms, dismiss with Escape. No exclusive information. Native modal names its heading, traps focus and restores trigger. Drag captures pointer, cancels on Escape, includes arrows and reset. No inert action icons.

Skip to comparison. Order navigation → tools → map → evidence → records. Announce committed changes politely. Hide purely visual duplicates. Preserve selection on resize. Loading shows text and reserved geometry. On failure retain unaffected evidence and offer retry. Never show stale downloads. Show explicit unavailable, withheld, empty or incompatible reason. Reduced motion skips transitions and autoplay. Playback is opt-in, discrete, two seconds per pass, pauses on blur, manual change or missing pass. Never interpolate measurements.

## Cartography

Apply DESIGN §3 codes with 1 px strokes at 6 px pitch. F blue with white line, W blue with double line, reference hollow dashed navy with vintage, 0 sand with tick, X ochre diagonal, outside white dotted circle, unresolved ? with reason, contradiction double red cross. Survey green open squares show effort only. Trade plum dashed line with nodes shows geometry only. Bracket uncertain dates. Selected cell has white halo and black square, linked across views. Annotations use numbered leaders tied to the four written epistemic labels. Keep annotations distinct from quality. North up and label local or projected units. Scale bar represents five native cells at base zoom. Derive length on zoom. Below 4 screen px per cell use precomputed modal blocks with shares and native drill-down. Never smooth categorical edges.

## Responsive layout

At 1440 and 1280 use 24 px margins, 200 px tools, equal paired maps, 296 px inspector and 12 px gutters. At 768–1199 use a horizontal tool strip and dock evidence below. At 320–767 use 12 px margins, native A/B selector, one map, expandable tools and inline evidence. Preserve scroll and cell. Exhibition doubles labels and uses one inquiry at a time. Offline bundle uses relative paths, system fonts and no external basemap. Print removes overlays and controls, restores both maps on A4 landscape, 10 pt minimum, greyscale patterns, source, denominator, scale, date, limits and revision plus HTML and CSV equivalents.

## Screen contracts

Each row specifies entry hierarchy, primary action, alternate or failure path and a release check. Apply the common keyboard, feedback and width rules above on every screen.

| Screen and goal | Default layout and behaviour | Alternate, access and acceptance | Inputs |
|---|---|---|---|
| Atlas · choose a case | Title, status filter, chronological list of named extents. Open reviewed revision | Empty filter offers clear. Stack rows on phone. Keyboard opens correct revision or flags missing | Case, Source |
| Observatory · investigate zero | Case, date, raw F and state maps, inspector. Start on excluded zero. Pan and zoom together | Mobile switch retains cell. Arrow selection and row lookup agree. Failed map retains table | Case, Layer, Observation, Coverage |
| Layer manager · inspect support | Group by opportunity, phenomenon and context. Masks on. Toggle, reorder and adjust opacity | Phone sheet, move buttons. Warn on hidden mask. Changing order preserves counts | Layer, Source |
| Temporal explorer · compare opportunity | Selected UTC pass, coverage strip, previous and next. Lock location | List on phone. Missing pass halts play. Latest request wins and date announced | Case, Coverage, Run |
| Connections · test a relation | Source roles, eligibility, units, interval, run, matched and unmatched lists | Stack roles. Incompatible pair explains remedy. Table retains all anchors | Rule, Edge, Run |
| Gap explorer · ask what is missing | All facets, scope denominator, AND/OR filter, ranked anchors, next question | Human review separate. Empty scope shows unavailable. Selecting result focuses same cell | Gap, Edge, Coverage |
| Evidence · inspect support | Raw tuple, reason, relation, uncertainty, next question, source. Expand lineage | Inline on phone. Withheld values remain withheld. Export matches selected ID | Observation, Source, Gap |
| Methods · reproduce | Revision, algorithm, source credits, limitations, checksum and setup disclosure | Native details stack. Missing provenance blocks publication. Offline text readable | Run, Rule, Source |
| Exhibition · guided viewing | Fullscreen linked pair, large captions, next and pause, no personal data | Single view at narrow widths. Escape exits. No input resets after 90 s with warning and cancel | Case, Layer, Gap |
| Export · retain evidence | Preview scope, labelled JSON and CSV, paired print with attribution | Stack actions. Block restricted data. Verify printed patterns and keyboard download | Run, Source, Observation, Edge |

## Implementation review

Grok should extend primitives before adding screen-local variants. Capture 1440×900, 1280×800, 1024×768 and 390×844 in light, dark, reduced and opaque states. Check 320 px, 400% reflow, keyboard, screen reader and print separately. A design requirement is not a passed test.

Applied [Emil Kowalski’s design engineering skill](https://github.com/emilkowalski/skills/blob/main/skills/emil-design-eng/SKILL.md) blob 72bc823051dfdb7905adfa94a257c23bd21bdd95 for press feedback, interruptibility and popover behaviour. [Apple HIG](https://developer.apple.com/design/human-interface-guidelines/) and [Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/) inform control separation.
