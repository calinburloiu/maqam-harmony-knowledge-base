# Musical examples

- Write examples in LilyPond and show them as SVG. Keep `NAME.ly` and `NAME.svg` side by side, in a folder named after
  the note they belong to. Render with `lilypond/render.sh [FILE.ly…]`, then look at the result.
- Rendering requires LilyPond, Ekmelily and the Bravura font (SMuFL). Setup: `research/sagittal-72-edo.md`.
- Default to 72-EDO in mixed Sagittal: include `lilypond/example.ily`. Always use it for harmony, because it is accurate.
- Use Turkish or Arabic notation only to illustrate that notation, and only for melodies.
- Examples are for reading, not playing: no `\midi`.
- Before writing LilyPond, read `research/lilypond.md` and the file in `research/` for the notation you use.
