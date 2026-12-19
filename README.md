# Maqam harmony

Notes on harmony for Ottoman, Turkish and Arabic modal music, with examples in sheet music.

On [the website](https://calinburloiu.github.io/maqam-harmony-knowledge-base/) the scores play: press the button, or
click a note to move to it. For example, a made-up phrase in Hicaz on A:

```lilypond score
\score { \new Staff {
  d''4. csdi''8 bfui'4 a' | bfui'8 csdi'' d''4 d''2 | e''8 d'' csdi'' bfui' csdi''4 d'' | d''8 csdi'' bfui'4 a'2 \bar "|."
} }
```

## Contents

- **Theory:** [Quartal harmony](theory/quartal-harmony.md).
- **Research:** notation with LilyPond, for [Turkish makam](research/turkish-makam.md),
  [Arabic maqam](research/arabic-maqam.md) and [72-EDO in mixed Sagittal](research/sagittal-72-edo.md).
- **Scores that play:** [how to write them](lilypond/README.md), and [their design](design/score-core.md).

To build the website, see [Website](lilypond/README.md#website).
