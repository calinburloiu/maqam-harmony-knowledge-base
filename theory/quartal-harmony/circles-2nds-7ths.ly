\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Circle of 2nds"
\chordExample
  \chordmode { g1:sus4/d a:sus4/e b:sus4.5-/f c:sus4/g d:sus4/a e:sus4/b f:sus4+/c g:sus4/d }
  { <d' g' c''>1 <e'~ a' d''> <e' f' b'> <f' g' c''> <g' a'~ d''> <e' a' b'> <f' b' c''~> <d' g' c''> \bar "|." }
  { d1 e f g a b c' d' }
\title "Circle of 7ths"
\chordExample
  \chordmode { g1:sus4/d f:sus4+/c e:sus4/b d:sus4/a c:sus4/g b:sus4.5-/f a:sus4/e g:sus4/d }
  { <d' g' c''~>1 <f' b' c''> <e' a' b'> <d' g'~ a'> <f' g' c''> <e' f' b'> <d'~ e' a'> <d' g' c''> \bar "|." }
  { d'1 c' b a g f e d }
