\version "2.26.0"
\include "../../lilypond/example.ily"

\title "One shape in its three positions"
\score {
  \new Staff { \chordTempo <d' g' c''>1 <g' c'' d''> <c'' d'' g''> \bar "|." }
  \addlyrics \with { \override LyricSpace.minimum-distance = #3 } { "stacked: P4, P4" "1st inv.: P4, M2" "2nd inv.: M2, P4" }
}
\title "Perfect and altered shapes"
\score {
  \new Staff { \chordTempo <d' g' c''>1 <f' b' e''> <f' bf' e''> \bar "|." }
  \addlyrics \with { \override LyricSpace.minimum-distance = #3 } { "perfect: P4, P4" "lower aug.: A4, P4" "upper aug.: P4, A4" }
}
