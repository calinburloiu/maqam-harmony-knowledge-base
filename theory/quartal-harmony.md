# Quartal harmony

Quartal harmony builds chords from fourths instead of thirds. This note covers three-note quartal shapes in close
position, how the bass note under a shape turns it into one of several standard chords, and how the shapes behave
inside a major key.

Conventions:

- Notes use scientific pitch notation: C4 is middle C (MIDI 60).
- Chords use standard jazz chord symbols. Quartal chords get no new symbol: each sonority, a shape over a bass, is
  written with the standard symbol of the chord it forms, so anyone who reads chord symbols can read it.
- Examples are in mixed Sagittal notation for 72-EDO. A note without an arrow is an ordinary piano note. This
  note describes harmony as played on the piano, so only the last example in section 6 has arrows.

## 1. The three-note quartal shape

A **quartal shape** is three notes stacked in fourths, in close position: D4 G4 C5. Its lowest note in this position
is the **shape root**, so D4 G4 C5 is the *D quartal shape*.

The shape can be played in this position or in one of its two inversions, which look like a sus4 and a sus2 chord:

| Position         | D shape    | Steps between adjacent notes | Looks like         |
| ---------------- | ---------- | ---------------------------- | ------------------ |
| Stacked fourths  | D4 G4 C5   | P4, P4                       | (a quartal stack)  |
| First inversion  | G4 C5 D5   | P4, M2                       | a sus4 (G sus4)    |
| Second inversion | C5 D5 G5   | M2, P4                       | a sus2 (C sus2)    |

### Perfect and altered shapes

The two fourths need not both be perfect. Either one may be augmented:

| Shape                     | Lower fourth | Upper fourth | Example  | Span |
| ------------------------- | ------------ | ------------ | -------- | ---- |
| Perfect                   | P4           | P4           | D G C    | m7   |
| Lower fourth augmented    | A4           | P4           | F B E    | M7   |
| Upper fourth augmented    | P4           | A4           | F B♭ E   | M7   |

Two augmented fourths, such as F B E♯, span an augmented 7th, which sounds as an octave: the top note doubles the
bottom one, so it is not a three-note shape. A diminished fourth sounds as a major third, which makes the stack
tertian. Neither belongs here.

![The D shape in its three positions, then a perfect shape and the two altered shapes](quartal-harmony/shapes.svg)

## 2. A shape over a bass makes a chord

One shape gives different chords over different bass notes. Some examples with a bass that is **not** one of the
shape's notes:

| Shape               | Bass | Chord                    | The shape's notes over the bass       |
| ------------------- | ---- | ------------------------ | ------------------------------------- |
| D G C (perfect)     | B♭   | B♭6/9                    | D M3, G M6, C M9 (no 5th)             |
| D G C (perfect)     | A    | Am11 (Am7 with an 11th)  | C m3, G m7, D P11 (no 5th, no 9th)    |
| E♭ A D (lower A4)   | C    | Cm6/9                    | E♭ m3, A M6, D M9 (no 5th)            |
| E♭ A D (lower A4)   | F    | F13                      | A M3, E♭ m7, D M13 (no 5th, no 9th)   |

![B♭6/9, Am11, Cm6/9 and F13, each a quartal shape over a bass](quartal-harmony/other-basses.svg)

Over F, E♭ A D gives the 3rd, 7th and 13th: the core of a dominant 13th chord, F13, which may leave out the 5th and the
9th.

These basses are not practised yet. The rest of this note keeps to basses that double a shape note.

## 3. The bass doubles a shape note

With the bass on one of the shape's own notes, a shape gives three chord types, one for each note:

| Bass on the shape's…     | Chord type    | Formula from the bass | D G C gives |
| ------------------------ | ------------- | --------------------- | ----------- |
| lowest note (shape root) | quartal chord | P1 P4 m7              | G sus4 / D  |
| middle note              | sus4 chord    | P1 P4 P5              | G sus4      |
| top note                 | sus2 chord    | P1 M2 P5              | C sus2      |

The **quartal chord** itself, P1 P4 m7, has no standard symbol. It is written as the sus4 chord on the shape's middle
note, over its 5th: the D quartal chord, D G C over D, is **G sus4 / D**. (C sus2 / D names the same notes. These notes
use the sus4 spelling.)

So all three are one sus4 chord over different notes of its own: G sus4 (G C D) over its root is G sus4, over its 5th
is the D quartal chord, and over its 4th is C sus2, since C sus2 = G sus4 / C.

### Altered shapes

An altered shape gives altered versions of the same three chord types:

| Shape                      | Bass on the lowest note: quartal chord | Bass on the middle note: sus4 type | Bass on the top note: sus2 type |
| -------------------------- | -------------------------------------- | ---------------------------------- | ------------------------------- |
| Perfect: D G C             | G sus4 / D (P1 P4 m7)                  | G sus4 (P1 P4 P5)                  | C sus2 (P1 M2 P5)               |
| Lower fourth aug.: F B E   | B sus4 ♭5 / F (P1 A4 M7)               | B sus4 ♭5 (P1 P4 d5)               | E sus♭2 (P1 m2 P5)              |
| Upper fourth aug.: F B♭ E  | B♭ sus♯4 / F (P1 P4 M7)                | B♭ sus♯4 (P1 A4 P5)                | E sus♭2 ♭5 (P1 m2 d5)           |

![The perfect shape and the two altered shapes, each over its lowest, middle and top note](quartal-harmony/doubled-basses.svg)

## 4. Quartal shapes in a major key

Stack two of the key's fourths on each degree of a major scale. The scale has one tritone, between degrees 4 and 7 (F
and B in C major), so:

- five shapes are perfect,
- the shape on degree 1 has its upper fourth augmented: C F B,
- the shape on degree 4 has its lower fourth augmented: F B E.

The three chord types on each degree of C major, with the degree as the bass:

| Bass  | Quartal chord           | sus4 chord              | sus2 chord                 |
| ----- | ----------------------- | ----------------------- | -------------------------- |
| C (1) | F sus♯4 / C (C F B)     | C sus4 (C F G)          | C sus2 (C D G)             |
| D (2) | G sus4 / D (D G C)      | D sus4 (D G A)          | D sus2 (D E A)             |
| E (3) | A sus4 / E (E A D)      | E sus4 (E A B)          | E sus♭2 (E F B)            |
| F (4) | B sus4 ♭5 / F (F B E)   | F sus♯4 (F B C)         | F sus2 (F G C)             |
| G (5) | C sus4 / G (G C F)      | G sus4 (G C D)          | G sus2 (G A D)             |
| A (6) | D sus4 / A (A D G)      | A sus4 (A D E)          | A sus2 (A B E)             |
| B (7) | E sus4 / B (B E A)      | B sus4 ♭5 (B E F)       | B sus♭2 ♭5 (B C F)         |

![The quartal, sus4 and sus2 chords on each degree of C major](quartal-harmony/major-key.svg)

On one bass the three chord types use three different shapes: the quartal chord on a degree uses the shape on that
degree, the sus4 chord the shape on its 5th, and the sus2 chord the shape on its 2nd. Each altered shape therefore
shows up once in each column.

## 5. Moving between shapes: diatonic circles

A **circle of an interval** moves the bass up by that interval within the key, seven times, back to where it started:
in C major the circle of thirds is C E G B D F A C. Up a 5th, 6th or 7th is down a 4th, 3rd or 2nd, so the six
circles form three pairs that go in opposite directions.

Each chord type steps through the key's seven shapes, starting at a different one, so the voice leading depends on
the circle and not on the chord type. Number the degrees 0–6: the shape on degree x holds x, x+3 and x+6 (mod 7), and
the shape on x+k shares with it as many notes as {0, 3, 6} and {k, k+3, k+6} share. Between consecutive shapes, with
each voice moving to the nearest note of the next shape in close position:

| Circle (bass up a…) | Shared notes | Nearest motion                                                                     |
| ------------------- | ------------ | ---------------------------------------------------------------------------------- |
| 2nd                 | 1            | keep the shared note and move the other two down a 3rd, or move all three up by step |
| 3rd                 | 0            | every voice moves by step: one up, two down                                        |
| 4th                 | 2            | one voice moves up a 3rd                                                           |
| 5th                 | 2            | one voice moves down a 3rd                                                         |
| 6th                 | 0            | every voice moves by step: two up, one down                                        |
| 7th                 | 1            | keep the shared note and move the other two up a 3rd, or move all three down by step |

In circles of 2nds and 7ths, the two choices move the voices about as far, and mixing them keeps the hand in one
register. In circles of 4ths and 5ths, the hand drifts up or down, respectively.

The six circles with quartal chords in C major, starting and ending on the D quartal chord. The circles of 2nds and
7ths mix the two choices and end in the register where they began.

![Circles of 2nds and 7ths](quartal-harmony/circles-2nds-7ths.svg)

![Circles of 3rds and 6ths](quartal-harmony/circles-3rds-6ths.svg)

![Circles of 4ths and 5ths](quartal-harmony/circles-4ths-5ths.svg)

This mirrors triads. Triads, stacked in thirds, share two notes in circles of 3rds and 6ths. Quartal shapes, stacked in
fourths, share two notes in circles of 4ths and 5ths.

## 6. Practice

The Flavia Piano PoC chapter `quartal-harmony` drills sections 3 to 5. It has each perfect chord type (quartal chord,
sus4, sus2) on all 17 key spellings, shuffled, and the six circles of each type, to practise harmonies for Ottoman
makam music. The circles go through B♭, F, C, G and D Rast in turn, where C Rast puts Rast's first degree on C.

Each circle has two sections, one for each of two makam scales as played on the piano. Both scales are a major key's
notes: the first keeps Rast's notes, the second flats Rast's 7th degree. In C Rast:

| Chord type        | Sections            | First note           | Scales in C Rast                        |
| ----------------- | ------------------- | -------------------- | --------------------------------------- |
| quartal and sus4  | Hüseyni, Uşşak      | Rast's 2nd degree: D | D E F G A B C and D E F G A B♭ C        |
| sus2              | Rast, Acemli Rast   | Rast's 1st degree: C | C D E F G A B and C D E F G A B♭ C      |

The flat 7th moves the two altered shapes of section 4: with B♭, C F B♭ is perfect, F B♭ E has its upper fourth
augmented and B♭ E A its lower one. So Uşşak's quartal chords over F, B♭ and C are B♭ sus♯4 / F, E sus4 ♭5 / B♭ and
F sus4 / C, its sus4 chords on E, F and B♭ are E sus4 ♭5, F sus4 and B♭ sus♯4, and Acemli Rast's sus2 chords on E, A
and B♭ are E sus♭2 ♭5, A sus♭2 and B♭ sus2.

In both makams, E is lower than on the piano. It is usually [written one step
down](../guides/turkish-makam.md#key-signatures), and players of Uşşak [take it lower
still](../guides/turkish-makam.md#written-pitch-and-played-pitch). One step would make E–A 517 cents, a wolf interval:
close to a perfect fourth, but out of tune. So the example below writes and plays E a quarter tone down, `E\!/`. That
changes the three shapes with E, and one chord on each shape in both rows:

| Shape       | Its fourths, in cents | Uşşak's quartal chord     | Acemli Rast's sus2 chord |
| ----------- | --------------------- | ------------------------- | ------------------------ |
| `E\!/` A D  | 550, 500              | `A sus4 \!/5 / E\!/`      | `D sus\!/2`              |
| F B♭ `E\!/` | 500, 550              | `B♭ sus#\!/4 / F`         | `E\!/ sus\!/2 \!/5`      |
| B♭ `E\!/` A | 550, 550              | `E\!/ sus#\!/4 \!/5 / B♭` | `A sus♭2 \!/5`           |

Every fourth with E is now 550 cents, halfway between a perfect and an augmented one.

![Uşşak's quartal chords and Acemli Rast's sus2 chords with E a quarter tone down, in C Rast, in scale order](quartal-harmony/flat-seventh.svg)

Each section plays the seven chords, then the first one again.
