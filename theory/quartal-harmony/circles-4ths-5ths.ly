\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Circle of 4ths"
\chordExample
  \chordmode { g1:sus4/d c:sus4/g f:sus4+/c b:sus4.5-/f e:sus4/b a:sus4/e d:sus4/a g:sus4/d }
  { <d' g'~ c''~>1 <f'~ g' c''~> <f'~ b'~ c''> <f' b'~ e''~> <a'~ b' e''~> <a'~ d''~ e''> <a' d''~ g''~> <c'' d'' g''> \bar "|." }
  { d1 g, c f b, e a, d }
\title "Circle of 5ths"
\chordExample
  \chordmode { g1:sus4/d d:sus4/a a:sus4/e e:sus4/b b:sus4.5-/f f:sus4+/c c:sus4/g g:sus4/d }
  { <c'' d''~ g''~>1 <a'~ d''~ g''> <a'~ d'' e''~> <a' b'~ e''~> <f'~ b'~ e''> <f'~ b' c''~> <f' g'~ c''~> <d' g' c''> \bar "|." }
  { d1 a, e b, f c g, d }
