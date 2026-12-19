\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Circle of 3rds"
\chordExample
  \chordmode { g1:sus4/d b:sus4.5-/f d:sus4/a f:sus4+/c a:sus4/e c:sus4/g e:sus4/b g:sus4/d }
  { <d' g' c''>1 <e' f' b'> <d' g' a'> <c' f' b'> <d' e' a'> <c' f' g'> <b e' a'> <c' d' g'> \bar "|." }
  { d1 f a, c e g, b, d }
\title "Circle of 6ths"
\chordExample
  \chordmode { g1:sus4/d e:sus4/b c:sus4/g a:sus4/e f:sus4+/c d:sus4/a b:sus4.5-/f g:sus4/d }
  { <c' d' g'>1 <b e' a'> <c' f' g'> <d' e' a'> <c' f' b'> <d' g' a'> <e' f' b'> <d' g' c''> \bar "|." }
  { d1 b, g, e c a, f d }
