\version "2.26.0"
\include "../../lilypond/example.ily"

\title "Quartal chords on Uşşak's notes"
\chordExample
  \retune e ediii \chordmode { g1:sus4/d a:sus4/e bf:sus4+/f c:sus4/g d:sus4/a e:sus4.5-/bf f:sus4/c g:sus4/d }
  { <d' g' c''>1 <ediii' a' d''> <ediii' f' bf'> <f' g' c''> <g' a' d''> <ediii' a' bf'> <f' bf' c''> <d' g' c''> \bar "|." }
  { d1 ediii f g a bf c' d' }
\title "sus2 chords on Acemli Rast's notes"
\chordExample
  \retune e ediii \chordmode { c1:sus2 d:sus2 e:sus2-.5- f:sus2 g:sus2 a:sus2- bf:sus2 c:sus2 }
  { <c' d' g'>1 <d' ediii' a'> <ediii' f' bf'> <f' g' c''> <g' a' d''> <a' bf' ediii''> <bf' c'' f''> <c'' d'' g''> \bar "|." }
  { c1 d ediii f g a bf c' }
