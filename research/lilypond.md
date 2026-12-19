# LilyPond for sketching musical examples

**Finding:** LilyPond is a good default for quick musical examples made by scripts or agents. The source is short text
that diffs well, errors come with line numbers, and a cropped image of a short example takes about 0.3 s, so an agent
can render, look at the image and correct itself.

Tested in December 2026 with LilyPond 2.26.0 from Homebrew on macOS. The notation-specific findings have their own
files:

- [Turkish makam](turkish-makam.md)
- [Arabic maqam](arabic-maqam.md)
- [72-EDO in mixed Sagittal](sagittal-72-edo.md)

## Rendering

```
lilypond/render.sh                   # every example
lilypond/render.sh path/to/file.ly   # only these
```

The script writes a cropped SVG next to each source. It needs Ekmelily: see
[72-EDO in mixed Sagittal](sagittal-72-edo.md#setup). What it takes care of:

- **Fonts.** LilyPond's normal SVG only names its fonts, so Sagittal signs break wherever Bravura is not installed,
  GitHub included. The Cairo backend (`-dbackend=cairo --svg`) draws them as shapes, and the SVG needs no fonts.
- **Dark mode.** The SVG is black on a transparent background, so the script adds a white one.
- **Stray files.** LilyPond also writes the full page, so the script renders in a temporary folder.

To look at an SVG as an agent, convert it first: `rsvg-convert file.svg -o file.png`.

`-dcrop` ignores the spacing between systems that is set in `\paper`. Space titles with `\vspace`, as `\title` in
`lilypond/example.ily` does.

A minimal example, for a file in `theory/NOTE/`:

```lilypond source
\version "2.26.0"
\include "../../lilypond/example.ily"
\title "Two chords"
\chordExample
  \chordmode { g1:sus4/d c:sus2 }
  { <d' g' c''>1 <d' g' c''> }
  { d1 c }
```

## Chord symbols

`\chordmode` prints the symbols that [the quartal harmony note](../theory/quartal-harmony.md) uses:

| Symbol      | Source       |
| ----------- | ------------ |
| G sus4 / D  | `g:sus4/d`   |
| F sus♯4 / C | `f:sus4+/c`  |
| B sus4 ♭5   | `b:sus4.5-`  |
| C sus2      | `c:sus2`     |

By default, LilyPond prints "♭5 sus4", "6 add9" and "9 add13". `lilypond/example.ily` overrides these to "sus4 ♭5",
"6/9" and "13", with `chordNameExceptions`. Add new symbols to the list there.

## Playback

The examples have no `\midi` block, because LilyPond's MIDI is a poor fit for microtonal harmony: it bends a whole
channel, so one microtonal note in a chord detunes the rest of its staff. The website plays them in another way: see
[Writing played scores](../lilypond/README.md).

## Traps

- **A file must not share its name with a file that it includes.** A `turkish-makam.ly` that includes
  `"turkish-makam.ly"` includes itself and never finishes.
- **A file must not share its name with one that LilyPond ships**, such as `makam.ly`. LilyPond compiled its own file
  instead, and reported success.
- **Include paths must be absolute when you use `-o`.** LilyPond moves to the output folder first, so `-I lilypond`
  finds nothing. Write `-I "$PWD/lilypond"`.
- **Note names change with the notation.** F♯ is `fs` in English, `fis` in Dutch and `fb` in the Turkish file. Check the
  table in the matching research file.
- **Note names cannot contain digits.** `b1` is a whole note, `b-1` is a B with fingering 1, and `bd1` is an error.

## Alternatives

| Tool         | Good for                                | Why it is not the default                                      |
| ------------ | --------------------------------------- | -------------------------------------------------------------- |
| ABC notation | Quick melodies, rendering in a browser  | Weaker for piano voicings and Turkish accidentals              |
| music21      | Computing and checking chords in Python | An analysis library: it needs another program to draw the score |
| MusicXML     | Moving music into Dorico                | Too long to write by hand                                      |

These were compared from general knowledge and not tested.

[Frescobaldi](https://frescobaldi.org/) is an editor for LilyPond files: `brew install --cask frescobaldi`. (Its wiki
still gives the old `brew cask install` form, which Homebrew has removed.)

## References

- LilyPond 2.26 manuals: [Learning](https://lilypond.org/doc/v2.26/Documentation/learning/index.html),
  [Notation Reference](https://lilypond.org/doc/v2.26/Documentation/notation/index.html),
  [Usage](https://lilypond.org/doc/v2.26/Documentation/usage/index.html).
- LilyPond's own include files, which are the final word on note names and key signatures. With Homebrew they are in
  `/opt/homebrew/Cellar/lilypond/<version>/share/lilypond/<version>/ly/`.
