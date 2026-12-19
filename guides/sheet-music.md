# Writing sheet music

Read this before you write or change sheet music in this repository. It has what most examples need, with microtones
and chord symbols. For more, see:

| Topic                                            | Guide                                          |
| ------------------------------------------------ | ---------------------------------------------- |
| Every 72-EDO note name and its symbol            | [72-EDO in mixed Sagittal](sagittal-72-edo.md) |
| Turkish notation, and how players differ from it | [Turkish makam](turkish-makam.md)              |
| Arabic notation                                  | [Arabic maqam](arabic-maqam.md)                |
| Tempo, your own recordings, video, the website   | [Playing scores](../lilypond/README.md)        |

## Which notation

- **72-EDO in mixed Sagittal** is the default, and the only one for harmony, because it writes exact pitches.
- **Turkish or Arabic notation** only illustrates that notation itself, and only with melodies.

## Steps

1. Once per computer, do the [setup](#setup).
2. Write the score [in its own file or in the text](#in-a-note), starting from an [example](#examples).
3. Render a file with `lilypond/render.sh FILE.ly`. It writes `FILE.svg`. Read its warnings.
4. Look at the result. An agent converts it first, to a folder outside the repository:
   `rsvg-convert FILE.svg -o /tmp/FILE.png`.
5. Run `lilypond/test.sh` and `bundle exec jekyll build`. The build also makes the sound, and it is the only check of a
   score in the text.
6. Commit the `.ly` and the `.svg` together.

## In a note

**A score in its own file.** Write `NAME.ly` in a folder named after the note, render it, and link the SVG as an image.
GitHub shows the image. The website shows a player, because `NAME.ly` is next to it:

```markdown
![The D shape in its three positions](quartal-harmony/shapes.svg)
```

**A short score in the text.** The website turns a `lilypond score` block into a player. GitHub shows the code, because
it cannot draw the notes. `example.ily` is included for you, unless the block has its own `\version`:

````markdown
```lilypond score
\score { \new Staff { a'4 bfui' csdi'' d'' } }
```
````

A plain `lilypond` block shows code on both.

## Examples

Chords, in `theory/NOTE/NAME.ly`. `\chordExample` takes the chord symbols, the right hand and the bass:

```lilypond
\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Two quartal chords of Uşşak"
\chordExample
  \retune e ediii \chordmode { g1:sus4/d a:sus4/e }
  { <d' g' c''>1 <ediii' a' d''> \bar "|." }
  { d1 ediii }
```

A melody:

```lilypond
\version "2.26.0"
\include "../../lilypond/example.ily"

\score { \new Staff { a'4 bdi' c'' d'' | c'' bfuii' a'2 \bar "|." } }
```

- Write octaves in full: `c'` is middle C, and `c''` is the one above.
- A file can hold several examples, each with its own `\title`.
- `example.ily` hides time signatures and bar numbers.
- Melodies play at 96 quarter notes a minute, and `\chordExample` at 48 whole notes. See [Tempo](../lilypond/README.md#tempo).
- Write no `\midi`. Every score already plays on the website, [unless it has repeat signs](../lilypond/README.md#tempo).

## Microtones

A note name is a letter, then `s` or `f` for a sharp or flat, then `u` or `d` with a Roman numeral for the steps up or
down. A step is 1/72 of an octave, 16.7 cents. The most common ones:

| Example  | Symbol  | Cents from the letter | Use                     |
| -------- | ------- | --------------------- | ----------------------- |
| `edi`    | `\!`    | −17                   | koma flat               |
| `ediii`  | `\!/`   | −50                   | quarter tone flat       |
| `bfui`   | `b/\|`  | −83                   | bakiye flat             |
| `bf`     | `b`     | −100                  | flat                    |
| `fsdiii` | `#\!/`  | +50                   | quarter tone sharp      |
| `csdi`   | `#\!`   | +83                   | bakiye sharp            |
| `cs`     | `#`     | +100                  | sharp                   |

Conventions:

- **Quarter tones point down**, in notes and in chord symbols. A flat one is `\!/`, not `b/|\`. A sharp one is `#\!/`,
  not `/|\`.
- **In quartal harmony, lower a note by a quarter tone, not by one step.** One step makes a wolf interval: with E one
  step down, E–A is 517 cents, close to a perfect fourth but out of tune.
- **Lower the note everywhere in the example**: in the right hand, the bass and the chord symbols.
- **Do not invent an intonation.** Makams differ, and players [do not always play what is
  written](turkish-makam.md#written-pitch-and-played-pitch). If no source or note here gives the pitch, ask the author.
- **In text, write Sagittal in ASCII, as code**: `E\!/`.

## Chord symbols

`\chordmode` prints the symbols that [the quartal harmony note](../theory/quartal-harmony.md) uses:

| Symbol      | Source       |
| ----------- | ------------ |
| G sus4 / D  | `g:sus4/d`   |
| F sus♯4 / C | `f:sus4+/c`  |
| B sus4 ♭5   | `b:sus4.5-`  |
| C sus2      | `c:sus2`     |

**With arrows.** `\chordmode` cannot write an arrow inside a chord. Write the plain chords, then change the note with
`\retune`, and the symbols follow:

```lilypond
\retune e ediii \chordmode { a1:sus4/e bf:sus4+/f e:sus4.5-/bf }
```

This works for all sus2 and sus4 chords.

**Do not use chords with a quarter tone third**, such as C `E\!/` G: they are dissonant. LilyPond would also print that
one as a plain C.

When `render.sh` warns of a "wrong chord symbol", and the chord is one you want, add its symbol to `chordExceptions` in
`lilypond/example.ily`, spelled from C. `\chordAccidental #'diii` draws an arrow there.

## Setup

```
brew install lilypond ffmpeg fluid-synth librsvg uv
lilypond/setup.sh
```

`setup.sh` downloads Ekmelily, which draws the Sagittal symbols, and the piano SoundFont. Then it lists what is still
missing, such as the [Bravura](https://github.com/steinbergmedia/bravura) font, which you install yourself. The tests
also need Chrome, and the website [needs Ruby](../lilypond/README.md#website).

## Rendering

`lilypond/render.sh` without a file renders every example. What it takes care of:

- **Fonts.** LilyPond's normal SVG only names its fonts, so Sagittal signs break wherever Bravura is not installed,
  GitHub included. The Cairo backend (`-dbackend=cairo --svg`) draws them as shapes, and the SVG needs no fonts.
- **Dark mode.** The SVG is black on a transparent background, so the script adds a white one.
- **Stray files.** LilyPond also writes the full page, so the script renders in a temporary folder.

`-dcrop` ignores the spacing between systems that is set in `\paper`. Space titles with `\vspace`, as `\title` in
`lilypond/example.ily` does.

The warning `no glyph name for alteration -1/12` is harmless: the symbol is drawn correctly.

## Traps

- **A file must not share its name with a file that it includes.** A `turkish-makam.ly` that includes
  `"turkish-makam.ly"` includes itself and never finishes.
- **A file must not share its name with one that LilyPond ships**, such as `makam.ly`. LilyPond compiled its own file
  instead, and reported success.
- **Include paths must be absolute when you use `-o`.** LilyPond moves to the output folder first, so `-I lilypond`
  finds nothing. Write `-I "$PWD/lilypond"`.
- **Note names change with the notation.** F♯ is `fs` in English, `fis` in Dutch and `fb` in the Turkish file. Check the
  table in the matching guide.
- **Note names cannot contain digits.** `b1` is a whole note, `b-1` is a B with fingering 1, and `bd1` is an error.

## Why LilyPond

The source is short text that diffs well, errors come with line numbers, and a cropped image of a short example takes
about 0.3 s, so an agent can render, look at the image and correct itself. Tested in December 2026 with LilyPond 2.26.0
from Homebrew on macOS. The alternatives were compared from general knowledge and not tested:

| Tool         | Good for                                | Why it is not the default                                      |
| ------------ | --------------------------------------- | -------------------------------------------------------------- |
| ABC notation | Quick melodies, rendering in a browser  | Weaker for piano voicings and Turkish accidentals              |
| music21      | Computing and checking chords in Python | An analysis library: it needs another program to draw the score |
| MusicXML     | Moving music into Dorico                | Too long to write by hand                                      |

[Frescobaldi](https://frescobaldi.org/) is an editor for LilyPond files: `brew install --cask frescobaldi`. (Its wiki
still gives the old `brew cask install` form, which Homebrew has removed.)

## References

- LilyPond 2.26 manuals: [Learning](https://lilypond.org/doc/v2.26/Documentation/learning/index.html),
  [Notation Reference](https://lilypond.org/doc/v2.26/Documentation/notation/index.html),
  [Usage](https://lilypond.org/doc/v2.26/Documentation/usage/index.html).
- LilyPond's own include files, which are the final word on note names and key signatures. With Homebrew they are in
  `/opt/homebrew/Cellar/lilypond/<version>/share/lilypond/<version>/ly/`.
