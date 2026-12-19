# Musical examples

- Before you write or change sheet music, read `guides/sheet-music.md` and follow it. It links the guide for each
  notation.
- Write examples in LilyPond and show them as SVG. Keep `NAME.ly` and `NAME.svg` side by side, in a folder named after
  the note they belong to. Render with `lilypond/render.sh [FILE.ly…]`, then look at the result.
- Default to 72-EDO in mixed Sagittal: include `lilypond/example.ily`. Always use it for harmony, because it is accurate.
- Quarter tones always use the down arrow, in notes and chord symbols: `\!/` for flat, `#\!/` for sharp.
- Use Turkish or Arabic notation only to illustrate that notation, and only for melodies.
- No `\midi` in examples. The website plays every score that a note links as `![…](NAME.svg)`, and every
  `lilypond score` code block. A plain `lilypond` block only shows code. See `guides/sheet-music.md`.
- After changing `lilypond/`, `_plugins/` or a score: `lilypond/test.sh` and `bundle exec jekyll build`.
