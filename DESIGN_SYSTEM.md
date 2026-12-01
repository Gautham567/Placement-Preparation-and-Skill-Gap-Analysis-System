# Design system

Layout follows the app-shell pattern used by products such as Linear, Notion and Coursera: a fixed left sidebar, a page header, then content in panels and tables. On screens under 900px the sidebar becomes a drawer opened from a top bar.

The one expressive element is the skill radar chart. Everything else stays quiet.

## Tokens (`static/css/style.css`, `@layer tokens`)

| Group | Token | Value | Use |
|-------|-------|-------|-----|
| Colour | `--color-bg` | #f2f4f1 | page background |
| | `--color-surface` | #ffffff | panels, inputs |
| | `--color-text` / `--color-muted` | #1f2a27 / #52625c | body / secondary text (muted is 5.7:1 on the page background) |
| | `--color-brand` / `-strong` / `-tint` | #0e6b5c / #0a5448 / #e3f1ed | actions, selected state |
| | `--color-nav` | #0b3a33 | sidebar |
| | `--color-ok` / `warn` / `danger` (+ `-tint`) | green / amber / red | status; always paired with text and an icon |
| | `--cat-aptitude` `coding` `technical` `hr` | #2f5fa8 #0e6b5c #b7791f #8a4a7b | one colour per area, used for swatches and plan bar |
| Type | `--font-sans` | Public Sans, system fallbacks | everything |
| | `--text-xs` to `--text-2xl` | .8125rem to fluid 2.15rem | scale |
| Space | `--space-1` to `--space-9` | .25rem to 4rem | spacing |
| Radius | `--radius-sm` / `md` / `pill` | 4px / 8px / 999px | controls / panels / chips |
| Motion | `--dur-fast` / `--dur` | 120ms / 220ms | hover and open/close only |

Specificity is controlled with `@layer reset, tokens, base, layout, components, pages, utilities`.

## Components

### Button (`.btn`)
| Variant | Use when |
|---------|----------|
| `.btn--primary` | the main action on a screen (one per view) |
| `.btn--secondary` | supporting actions and table row actions |
| `.btn--sm` | inside tables |

States: default, hover (darker fill), active (1px press), keyboard focus (3px blue ring), disabled (50% opacity, not clickable). Minimum height 44px (36px for `--sm`).
Accessibility: use `<a>` for navigation and `<button>` for actions. Visible label always says what happens ("Build my plan", "Submit answers").

### Rating slider (`.range` with `<output>`)
Native `<input type="range">` styled for WebKit and Firefox. Value text sits next to the label ("3 of 5, Comfortable"), so the value never depends on the thumb position. Arrow keys change the value by 1. Updates the live radar chart.

### Status chip (`.chip--ok | warn | danger | neutral`)
Colour, icon and text together. Priorities map: On track = ok, Medium = warn, High = danger. Trends map: Improving = ok, Declining = danger, anything else = neutral.

### Panel (`.panel`, `.panel--flush`)
Bordered white surface with 8px radius and no shadow. `--flush` removes padding for tables, which get their own header row (`.panel-head`).

### Quiz option (`.option`)
A label wrapping a native radio, with a key hint (1 to 4). Selected state uses `:has(input:checked)`. With JavaScript the quiz shows one question at a time. Without it, every question shows and the form still submits.
Keyboard: 1 to 4 choose, Enter moves on, Tab and arrow keys work as for any radio group.

### Data table (`.table`)
Real `<table>` with `<th scope>`. Wrapped in `.table-wrap` (scrolls sideways on small screens, focusable, labelled region).

### Radar chart (`window.PPRadar.render`)
SVG with rings 1 to 5, a dashed target polygon at 4 and the student's polygon. Draws in once on page load (700ms) and is static when reduced motion is requested. Has `role="img"` plus a text list of gaps beside it.

## Accessibility checklist
- Skip link, landmarks (`aside`, `nav`, `main`), `aria-current="page"` on the active link
- Visible focus on every control; menu drawer closes with Escape and returns focus
- Colour is never the only signal; text contrast meets WCAG AA
- `prefers-reduced-motion` disables animation and transitions
- Works without JavaScript; the stored skill ratings use `localStorage` on the student's own device only

## Audit of the previous interface

| Area | Before | Now |
|------|--------|-----|
| Colour | 8 hard-coded hex values, no tokens | tokens only, status colours defined once |
| Type | Arial, three ad-hoc sizes | one family, 7-step scale |
| Layout | single column, top bar | app shell, responsive grid, drawer on mobile |
| Components | links styled as cards | button, chip, panel, table, slider, quiz option |
| States | hover only | hover, active, focus, disabled, empty, error |
| Accessibility | no skip link, no focus styles | see checklist |
