# 72-EDO in mixed Sagittal with LilyPond

The default notation of this repository, and the only one for harmony. Start with [Writing sheet
music](sheet-music.md), which has the setup and the conventions; this guide has every note name.

LilyPond has no Sagittal notation of its own, but the free add-on Ekmelily draws 72-EDO in mixed Sagittal with the
Bravura font. Its note names are awkward, so this repository has its own, which count steps with Roman numerals: `bdi`
is "B down i". They are defined in [`lilypond/steps72.ily`](../lilypond/steps72.ily).

72-EDO divides the octave into 72 equal steps. One step is 1/12 tone, 16.7 cents, and six steps are a semitone. *Mixed*
Sagittal (also called Evo) keeps the ordinary ♯ and ♭ and adds small arrows to them.

Tested with LilyPond 2.26.0, Ekmelily at commit `7538232` (13 December 2026) and Bravura 1.450.

## What it needs

The [setup](sheet-music.md#setup) covers both:

- [Ekmelily](https://github.com/tr-igem/ekmelily), in `~/ekmelily` or the folder in `EKMELILY`. It is licensed under the
  GPL, and is not copied into this repository.
- The [Bravura](https://github.com/steinbergmedia/bravura) font, the reference font of the SMuFL standard. `steps72.ily`
  selects it in place of Ekmelily's default, Ekmelos. Only rendering needs it, not viewing the SVGs.

`lilypond/example.ily` adds this repository's layout and chord symbols to `steps72.ily`. For example, the Hicaz
tetrachord, in a file in `theory/NOTE/`:

```lilypond
\version "2.26.0"
\include "../../lilypond/example.ily"
\score { \new Staff { a'4 bfui' csdi'' d'' } }
```

## Note names

**Letter, then sharp or flat, then up or down, then the number of steps.** The name spells what the staff shows:

| Part           | Values                       |
| -------------- | ---------------------------- |
| Letter         | `c d e f g a b`              |
| Sharp or flat  | `s`, `f`, or nothing         |
| Up or down     | `u`, `d`                     |
| Steps          | `i`, `ii`, `iii`             |

| Steps from the letter | Up              | Symbol     | Down            | Symbol     |
| --------------------- | --------------- | ---------- | --------------- | ---------- |
| 1                     | `ui`            | `/\|`      | `di`            | `\!`       |
| 2                     | `uii`           | `\|)`      | `dii`           | `!)`       |
| 3                     | `uiii`, `sdiii` | `/\|\`     | `diii`, `fuiii` | `\!/`      |
| 4                     | `sdii`          | `#!)`      | `fuii`          | `b\|)`     |
| 5                     | `sdi`           | `#\!`      | `fui`           | `b/\|`     |
| 6                     | `s`             | `#`        | `f`             | `b`        |
| 7                     | `sui`           | `#/\|`     | `fdi`           | `b\!`      |
| 8                     | `suii`          | `#\|)`     | `fdii`          | `b!)`      |
| 9                     | `suiii`         | `#/\|\`    | `fdiii`         | `b\!/`     |

- The symbols are in the usual ASCII shorthand. `sdiii` and `fuiii` are the same pitches as `uiii` and `diii`, written
  from the sharp or flat: `#\!/` and `b/|\`.
- Quarter tones are always written with the arrow down here: `diii` and `sdiii`, not `fuiii` and `uiii`.
- ASCII puts the sharp or flat first. On the staff it comes last, next to the note head.
- `ss` and `ff` are the plain double sharp and double flat. Nothing beyond 9 steps has a name except those two.

### Why Roman numerals

LilyPond does not allow digits in note names, and Roman numerals are letters. Ekmelily's English names count from the
natural letter, which is easy to get wrong: B♭ lowered by 2 steps is 8 steps below B, so `btrf`. Here it is `bfdii`.
21 notes written in both systems gave identical pitches.

| Note                     | Steps names | Ekmelily's English names |
| ------------------------ | ----------- | ------------------------ |
| B koma flat              | `bdi`       | `btf`                    |
| B bakiye flat            | `bfui`      | `bftf`                   |
| C bakiye sharp           | `csdi`      | `cfts`                   |
| 7th harmonic on C        | `bfdii`     | `btrf`                   |

The names are private to this repository: anyone else needs `steps72.ily` to compile the scores.

## What it is good for

- **Turkish pitches in performance.** The koma flat and bakiye signs map to `di`, `fui` and `sdi`, with the same
  rounding as LilyPond's Turkish file. The lower B of Uşşak, 3 commas flat in two measured taksims (see [Turkish
  makam](turkish-makam.md#written-pitch-and-played-pitch)), is about 4 steps down: `bfuii`.
- **Pure harmonics.** On C, the harmonics 4:5:6:7:9:11 are `c edi g bfdii d fsdiii`, each within 4 cents of pure.
- **Quartal shapes in true Rast.** With E and B a koma flat, the fourth E–A becomes one step wider than perfect, and B–E
  stays perfect because both notes move together. The wide one is a wolf interval, so [harmony uses a quarter
  tone](sheet-music.md#microtones) instead.
- **Arabic half-flats** are exactly 3 steps: `ediii`.

## Known problem

The chord `<c'' f'' bdi''>` makes LilyPond warn `no glyph name for alteration -1/12`. The symbol is still drawn
correctly.

## Demo

Source: [`lilypond/demos/sagittal-72-edo-melodies.ly`](../lilypond/demos/sagittal-72-edo-melodies.ly). The melodies are
made up to show the notation; they are not from the repertoire.

![Step names, harmonics, quartal shapes, and melodies in Rast, Hicaz and Uşşak](../lilypond/demos/sagittal-72-edo-melodies.svg)

## Bibliography

Consulted for this file:

- Secor, George D. and David C. Keenan. *Sagittal: A Microtonal Notation System*. Updated version of an article written
  for *Xenharmonikôn*. [sagittal.org/sagittal.pdf](https://sagittal.org/sagittal.pdf). The main reference; its Figure 3
  has the 72-EDO symbols in ASCII.
- [Ekmelily](https://github.com/tr-igem/ekmelily), by Thomas Richter. The 72-EDO names and symbols are in
  `ly/ekmel.ily`, under the style `msag`, and the manual is `docs/ekmelily.pdf`.
- SMuFL 1.4, [Spartan Sagittal single-shaft
  accidentals](https://www.w3.org/2021/03/smufl14/tables/spartan-sagittal-single-shaft-accidentals.html). Code points
  of the symbols, with the size of some in 72-EDO.

Further reading, not read for this file:

- [sagittal.org](https://www.sagittal.org/), the home of the system, with fonts and lists of tunings.
- [Sagittal forum](https://forum.sagittal.org/), for questions to the authors.
- Xenharmonic Wiki, [Sagittal notation](https://en.xen.wiki/w/Sagittal_notation) and
  [72edo](https://en.xen.wiki/w/72edo). The site blocks automated requests, so an agent may not be able to open it.
