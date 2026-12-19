\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Quartal chords"
\chordExample
  \chordmode { f1:sus4+/c g:sus4/d a:sus4/e b:sus4.5-/f c:sus4/g d:sus4/a e:sus4/b }
  { <c' f' b'>1 <d' g' c''> <e' a' d''> <f' b' e''> <g' c'' f''> <a' d'' g''> <b' e'' a''> \bar "|." }
  { c1 d e f g a b }
\title "sus4 chords"
\chordExample
  \chordmode { c1:sus4 d:sus4 e:sus4 f:sus4+ g:sus4 a:sus4 b:sus4.5- }
  { <c' f' g'>1 <d' g' a'> <e' a' b'> <f' b' c''> <g' c'' d''> <a' d'' e''> <b' e'' f''> \bar "|." }
  { c1 d e f g a b }
\title "sus2 chords"
\chordExample
  \chordmode { c1:sus2 d:sus2 e:sus2- f:sus2 g:sus2 a:sus2 b:sus2-.5- }
  { <c' d' g'>1 <d' e' a'> <e' f' b'> <f' g' c''> <g' a' d''> <a' b' e''> <b' c'' f''> \bar "|." }
  { c1 d e f g a b }
