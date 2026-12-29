# Design: [one sentence that paints a picture]

[Two sentences. What place or object does this look like, and what is the one colour or shape that stands out? What is the only rich colour on screen?]

Every colour, font and size is defined once, in [path to your token file]. Never write one anywhere else.

## Colour
- `--ground`, `--panel`, `--raised`: the greys. They show depth. Shadows are only for things that float.
- `--ink`, `--muted`: text. Nothing else is text.
- `--accent`: fills one thing, the main button.
- [Any colour with a fixed meaning, and what it means]

## Type
- [Font] for text, 400. Headings 500.
- [Mono font] for time, money and code only.
- Body is [size]. Sentence case everywhere.

## Space and shape
- [4] px grid. Rows are [32] px.
- Corners: [6] controls, [12] cards, [16] dialogs.
- The page must work at [360], [768] and [1440] px.

## Signature
[One detail people will remember. Say where it is used, then: use it nowhere else.]

## How things behave
- One main button per screen.
- Every action can be undone. Say how.
- Empty, loading, error and done each have words of their own.
- Colour is never the only sign of a state.
- Motion says that something changed. It stops with reduced motion.

## Words
- Say what happens. No exclamation marks.
- One name for one thing. The names are: [list them]

## Never
[Gradients, glows, glass, emoji as icons, cards inside cards, invented numbers, decorative animation.]
