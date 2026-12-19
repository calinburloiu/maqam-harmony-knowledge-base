# Arabic maqam notation in LilyPond

**Finding:** LilyPond supports Arabic notation without an add-on. Its file `hel-arabic.ly` gives the half-flat drawn
as a slashed flat, and key signatures for the common maqamat. Pitches are rounded to quarter tones (24 to the octave),
as in modern Arabic scores. In this repository, use it only to illustrate Arabic notation, and only for melodies: the
default is [72-EDO Sagittal](sagittal-72-edo.md).

Tested with LilyPond 2.26.0. See [LilyPond in general](lilypond.md) for rendering.

## Example

```lilypond source
\version "2.26.0"
\include "hel-arabic.ly"
\language "english"
\score { \new Staff { \key d \bayati d'4 eqf' f' g' a' bf' c'' d'' } }
```

- `hel-arabic.ly` includes `arabic.ly` and adds more maqamat, among them Saba. Include only the first.
- `arabic.ly` switches to Italian note names (do, re, mi). `\language "english"`, after the include, switches to
  letters.

## Note names

With English names:

| Accidental                         | Suffix | Example | Cents |
| ---------------------------------- | ------ | ------- | ----- |
| Half-flat, a flat with a slash     | `qf`   | `eqf`   | −50   |
| Flat                               | `f`    | `bf`    | −100  |
| Half-sharp                         | `qs`   | `fqs`   | +50   |
| Sharp                              | `s`    | `fs`    | +100  |

`hel-arabic.ly` also offers `\language "arabic"`, with `db` for half-flat and `b` for flat: `edb`, `bb`.

## Key signatures

Write `\key`, the tonic, then the maqam's name. The ajnas (singular jins: the small scale units that make up a maqam)
are from Maqam World:

| Maqam  | Key               | Signature                  | Ajnas                                                        |
| ------ | ----------------- | -------------------------- | ------------------------------------------------------------ |
| Rast   | `\key c \rast`    | E and B half-flat          | Rast on 1, then Upper Rast or Nahawand on 5                  |
| Bayati | `\key d \bayati`  | E half-flat, B flat        | Bayati on 1, then Nahawand or Rast on 4                      |
| Hijaz  | `\key d \hijaz`   | E and B flat, F sharp      | Hijaz on 1, then Nahawand or Rast on 4                       |
| Saba   | `\key d \saba`    | E half-flat, B and G flat  | Saba on 1, overlapped by Hijaz on 3, then ‘Ajam or Nikriz on 6 |
| Huzam  | `\key eqf \huzam` | E half-flat, A flat        | Sikah on 1, Hijaz on 3, Rast on 6                            |

- The signature does not change the notes you type: always write `eqf`, even in Rast.
- A signature fits one form of the maqam. Rast with jins Nahawand on 5, common on the way down, needs a written `bf`.
- Huzam stands for the Sikah family here because, according to Maqam World, it is by far that family's most common
  maqam.
- Names follow the file's spelling, which is sometimes French: `nahawande`, `souznak`, `houssaini`. Two names differ by
  one letter: `hijaz` has the 6th degree flat, and `hizaz` has it half-flat.

## The half-flat is not an exact quarter tone

The notation has one half-flat sign, but the pitch differs between maqamat, and players learn it by ear (Abu Shumays
2013; intonation is also the subject of Marcus 1993). So `eqf` names
a note, not an exact pitch.

## The slashed flat means something else in Turkish notation

| Symbol       | In an Arabic score            | In a Turkish score                          |
| ------------ | ----------------------------- | ------------------------------------------- |
| Slashed flat | Half-flat, about 50 cents     | Bakiye flat, about 90 cents                 |

Say which system a score uses, and do not mix the two in one score.

## A second option: Ekmelily

Ekmelily's `ekmel-arabic.ily` draws the dedicated Arabic symbols of the SMuFL standard, with the Bravura font. It was
tested and works, with `\language "arabic"` names, but it looks almost the same and needs the add-on. Use it only if a
score must match other SMuFL software. Setup is in [72-EDO Sagittal](sagittal-72-edo.md#setup).

## Demo

Source: [`lilypond/demos/arabic-melodies.ly`](../lilypond/demos/arabic-melodies.ly). Each maqam has its scale, with the
ajnas marked where they start, and a short melody. The melodies are made up to show the notation; they are not from the
repertoire, and they have not been reviewed by someone who plays this music.

![Scales and short melodies in Rast, Bayati, Hijaz, Saba and Huzam](../lilypond/demos/arabic-melodies.svg)

## Bibliography

Consulted for this file:

- LilyPond 2.26 Notation Reference,
  [Arabic music](https://lilypond.org/doc/v2.26/Documentation/notation/arabic-music). Also read `arabic.ly` and
  `hel-arabic.ly` (by Hassan El Fatihi) themselves.
- [Maqam World](https://www.maqamworld.com/en/maqam.php), by Johnny Farraj. Pages with ajnas and recordings for each
  maqam: [Rast](https://www.maqamworld.com/en/maqam/rast.php),
  [Bayati](https://www.maqamworld.com/en/maqam/bayati.php), [Hijaz](https://www.maqamworld.com/en/maqam/hijaz.php),
  [Saba](https://www.maqamworld.com/en/maqam/saba.php), [Huzam](https://www.maqamworld.com/en/maqam/huzam.php). The
  best starting point.
- SMuFL 1.4, [Arabic accidentals](https://www.w3.org/2021/03/smufl14/tables/arabic-accidentals.html).

Seen only in summary or excerpt:

- Abu Shumays, Sami. 2013. "Maqam Analysis: A Primer." *Music Theory Spectrum* 35(2): 235–255.
  [doi:10.1525/mts.2013.35.2.235](https://doi.org/10.1525/mts.2013.35.2.235).

Further reading, checked to exist but not read for this file:

- Farraj, Johnny and Sami Abu Shumays. 2019. *Inside Arabic Music: Arabic Maqam Performance and Theory in the 20th
  Century*. Oxford University Press. ISBN 9780190658359. Has chapters on notation and on tuning.
- [Maqam Lessons](https://www.maqamlessons.com/), by Sami Abu Shumays.
- Marcus, Scott. 1993. "The Interface between Theory and Practice: Intonation in Arab Music." *Asian Music* 24(2): 39
  ff. [doi:10.2307/834466](https://doi.org/10.2307/834466).
- Marcus, Scott L. 1992. "Modulation in Arab Music: Documenting Oral Concepts, Performance Rules and Strategies."
  *Ethnomusicology* 36(2): 171 ff. [doi:10.2307/851913](https://doi.org/10.2307/851913).
- Marcus, Scott Lloyd. 1989. "Arab Music Theory in the Modern Period." PhD dissertation, University of California, Los
  Angeles. [Library record](https://library.arce.org/portal/Record/12595/Details).
- Touma, Habib Hassan. 1996. *The Music of the Arabs*. Amadeus Press. Recommended by the LilyPond manual.
