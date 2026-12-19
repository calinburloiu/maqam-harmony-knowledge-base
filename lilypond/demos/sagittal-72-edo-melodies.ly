\version "2.26.0"
% 72-EDO in mixed Sagittal, with the step-counting names of steps72.ily.
% The melodies are made up to show the notation; they are not from the repertoire.
\include "../steps72.ily"

#(set-global-staff-size 20)
\paper { tagline = ##f indent = 0 line-width = 190\mm ragged-right = ##t markup-system-spacing.padding = 2 }
\layout { \context { \Score \omit BarNumber } }
gap = \markup \vspace #1

\markup \bold "1. Step names, up and down from G (1 step = 1/12 tone = 16.7 cents)"
\score { \new Staff \with { \omit TimeSignature } { \accidentalStyle forget \cadenzaOn
  g'4 gui' guii' guiii' gsdii' gsdi' gs' \bar "||" g' gdi' gdii' gdiii' gfuii' gfui' gf' \bar "|." }
  \addlyrics { g gui guii guiii gsdii gsdi gs g gdi gdii gdiii gfuii gfui gf } }
\gap
\markup \bold "2. Harmonics 4:5:6:7:9:11 on C"
\score { \new Staff { \time 6/4 c'4 edi' g' bfdii' d'' fsdiii'' | <c' edi' g' bfdii' d'' fsdiii''>1. \bar "|." }
  \addlyrics { "4" "5" "6" "7" "9" "11" } }
\gap
\markup \bold "3. Quartal shapes on each degree of C Rast, with E and B a koma flat"
\score { \new PianoStaff <<
  \new Staff { \accidentalStyle forget \set Score.tempoWholesPerMinute = #48
    <d' g' c''>1 <edi' a' d''> <f' bdi' edi''> <g' c'' f''> <a' d'' g''> <bdi' edi'' a''> <c'' f'' bdi''> \bar "|." }
  \new Staff { \clef bass \accidentalStyle forget d1 edi f g, a, bdi, c \bar "|." } >> }
\gap
\markup \bold "4. Rast on G"
\score { \new Staff { \time 4/4
  g'4. a'8 bdi'4 a'8 g' | a' bdi' c''4 d''2 | e''8 fsdi'' g'' fsdi'' e''4 d'' | c''8 bdi' a' bdi' g'2 \bar "|." } }
\gap
\markup \bold "5. Hicaz on A"
\score { \new Staff { \time 4/4
  d''4. csdi''8 bfui'4 a' | bfui'8 csdi'' d''4 d''2 | e''8 d'' csdi'' bfui' csdi''4 d'' | d''8 csdi'' bfui'4 a'2 \bar "|." } }
\gap
\markup \bold "6. Uşşak on A: B as written (1 step down), then 2, 3 and 4 steps down"
\score { \new Staff { \time 4/4 a'4 bdi' c'' d'' | c'' bdii' a'2 | a'4 bdiii' c'' d'' | c'' bfuii' a'2 \bar "|." } }
