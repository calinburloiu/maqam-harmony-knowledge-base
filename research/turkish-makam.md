# Turkish makam notation in LilyPond

**Finding:** LilyPond supports Turkish makam notation without an add-on. Its file `turkish-makam.ly` has the
Arel-Ezgi-Uzdilek (AEU) accidentals and about 200 predefined makam key signatures. In this repository, use it only to
illustrate Turkish notation, and only for melodies: the default is [72-EDO Sagittal](sagittal-72-edo.md).

Tested with LilyPond 2.26.0. See [LilyPond in general](lilypond.md) for rendering.

## Example

```lilypond source
\version "2.26.0"
\include "turkish-makam.ly"
\score { \new Staff { \key g \rast g'4 a' bfc' c'' d'' e'' fb'' g'' } }
```

Do not name your own file `turkish-makam.ly` or `makam.ly`: see the traps in [LilyPond in general](lilypond.md#traps).

## Note names

A name is a letter, then a suffix. Flats start with `f`; sharps have no marker. LilyPond rounds the sizes to 72 equal
steps to the octave, which is a little off from the 53-comma theory:

| Accidental      | Sharp | Flat   | Commas | Cents in theory | Cents in LilyPond |
| --------------- | ----- | ------ | ------ | --------------- | ----------------- |
| Koma            | `c`   | `fc`   | 1      | 23              | 17                |
| Eksik bakiye    | `eb`  | `fu`   | 3      | 68              | 67                |
| Bakiye          | `b`   | `fb`   | 4      | 91              | 83                |
| Küçük mücenneb  | `k`   | `fk`   | 5      | 113             | 100               |
| Büyük mücenneb  | `bm`  | `fbm`  | 8      | 181             | 167               |

So `bfc` is B koma flat and `cb` is C bakiye sharp. Two names to watch:

- `fb` is **F bakiye sharp**, not F flat.
- `bb` is **B bakiye sharp**, not B flat. The ordinary-looking flat is `bfk`.

## Key signatures

Write `\key`, the tonic, then the makam's name in plain letters:

| Makam   | Key            | Signature                               |
| ------- | -------------- | --------------------------------------- |
| Rast    | `\key g \rast`  | B koma flat, F bakiye sharp            |
| Uşşak   | `\key a \ussak` | B koma flat                            |
| Hicaz   | `\key a \hicaz` | B bakiye flat, F and C bakiye sharp    |

The signature does not change the notes you type. In Rast, a plain `b` is still B natural, so always write `bfc`.

To list every makam, search `turkish-makam.ly` for lines of the form `name =`. The comment at the end of a line gives
the usual tonic.

## Written pitch and played pitch

The signature shows Uşşak's B one koma flat, but players take it lower. Pınarbaşı (2023) measured three Uşşak taksims by
the ney player Niyazi Sayın, as commas above the tonic A:

| Source             | B (segâh)      | Flat of B natural |
| ------------------ | -------------- | ----------------- |
| AEU theory         | 8 commas       | 1 comma           |
| Taksim 1, taksim 2 | 6 commas       | 3 commas          |
| Taksim 3           | 4 commas       | 5 commas          |

The study notes that the pitch was played with a glissando, and this is one player, so take it as a direction and not
a fixed value. To write the lower pitch itself, use [72-EDO Sagittal](sagittal-72-edo.md).

## Demo

Source: [`lilypond/demos/turkish-melodies.ly`](../lilypond/demos/turkish-melodies.ly). The melodies are made up to show
the notation; they are not from the repertoire.

![Turkish accidentals, then short melodies in Rast, Uşşak and Hicaz](../lilypond/demos/turkish-melodies.svg)

## Bibliography

Consulted for this file:

- LilyPond 2.26 Notation Reference,
  [Turkish classical music](https://lilypond.org/doc/v2.26/Documentation/notation/turkish-classical-music). Also read
  `turkish-makam.ly` itself, by Adam Good.
- Pınarbaşı, Emre. 2023. "Niyazi Sayın'ın Uşşak Makamındaki Taksimleri Ekseninde Segâh Perdesi ve Uşşak Makamı Seyir
  Anlayışı." *Yegah Müzikoloji Dergisi* 6(3): 467–480. [doi:10.51576/ymd.1392887](https://doi.org/10.51576/ymd.1392887).
  In Turkish, open access. Source of the Uşşak measurements.
- SMuFL 1.4, [Arel-Ezgi-Uzdilek (AEU)
  accidentals](https://www.w3.org/2021/03/smufl14/tables/arel-ezgi-uzdilek-aeu-accidentals.html). Standard names and
  code points of the symbols.

Further reading, checked to exist but not read for this file:

- Signell, Karl L. 1977. *Makam: Modal Practice in Turkish Art Music*. Asian Music Publications. Later reprinted by Da
  Capo Press and Usul Editions.
- Aydemir, Murat. 2010. *Turkish Music Makam Guide*. Pan. In English, with two CDs. Recommended by the LilyPond manual.
- Özkan, İsmail Hakkı. *Türk Mûsıkîsi Nazariyatı ve Usûlleri: Kudüm Velveleleri*. In Turkish. Theory of makam and usul.
  Recommended by the LilyPond manual, which cites a 1986 edition.
- Ederer, Eric B. 2011. "The Theory and Praxis of Makam in Classical Turkish Music 1910–2010." PhD dissertation,
  University of California, Santa Barbara.
- Bozkurt, Barış, Ozan Yarman, M. Kemal Karaosmanoğlu and Can Akkoç. 2009. "Weighing Diverse Theoretical Models on
  Turkish Maqam Music Against Pitch Measurements." *Journal of New Music Research* 38(1): 45–70.
  [doi:10.1080/09298210903147673](https://doi.org/10.1080/09298210903147673). Compares AEU and other theories with
  recordings.
- Gedik, Ali C. and Barış Bozkurt. 2009. "Evaluation of the Makam Scale Theory of Arel for Music Information Retrieval
  on Traditional Turkish Art Music." *Journal of New Music Research* 38(2): 103–116.
  [doi:10.1080/09298210903171152](https://doi.org/10.1080/09298210903171152).
- Feldman, Walter. 1996. *Music of the Ottoman Court*. VWB. History. Recommended by the LilyPond manual.
- [SymbTr](https://github.com/MTG/SymbTr), a collection of machine-readable Turkish makam scores.
