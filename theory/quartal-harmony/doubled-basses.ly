\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Perfect shape: D G C"
\chordExample
  \chordmode { g1:sus4/d g:sus4 c:sus2 }
  { <d' g' c''>1 <d' g' c''> <d' g' c''> \bar "|." }
  { d1 g, c }
\title "Lower fourth augmented: F B E"
\chordExample
  \chordmode { b1:sus4.5-/f b:sus4.5- e:sus2- }
  { <f' b' e''>1 <f' b' e''> <f' b' e''> \bar "|." }
  { f1 b, e }
\title "Upper fourth augmented: F B♭ E"
\chordExample
  \chordmode { bf1:sus4+/f bf:sus4+ e:sus2-.5- }
  { <f' bf' e''>1 <f' bf' e''> <f' bf' e''> \bar "|." }
  { f1 bf, e }
