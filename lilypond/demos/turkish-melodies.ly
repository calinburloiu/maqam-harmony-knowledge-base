\version "2.26.0"
% Turkish makam notation with LilyPond's own file, no add-on needed.
% The melodies are made up to show the notation; they are not from the repertoire.
\include "turkish-makam.ly"

#(set-global-staff-size 20)
\paper { tagline = ##f indent = 0 line-width = 190\mm ragged-right = ##t markup-system-spacing.padding = 2 }
\layout { \context { \Score \omit BarNumber } }
gap = \markup \vspace #1

\markup \bold "1. The accidentals on B, flats then sharps"
\score { \new Staff \with { \omit TimeSignature } { \accidentalStyle forget \cadenzaOn
  b'4 bfc' bfu' bfb' bfk' bfbm' \bar "||" b' bc' beb' bb' bk' bbm' \bar "|." }
  \addlyrics { b bfc bfu bfb bfk bfbm b bc beb bb bk bbm } }
\gap
\markup \bold "2. Rast on G"
\score { \new Staff { \key g \rast \time 4/4
  g'4. a'8 bfc'4 a'8 g' | a' bfc' c''4 d''2 | e''8 d'' c'' bfc' c'' d'' e''4 |
  fb''8 g'' fb'' e'' d''2 | e''8 d'' c'' bfc' a'4 bfc'8 a' | g'1 \bar "|." } }
\gap
\markup \bold "3. Uşşak on A"
\score { \new Staff { \key a \ussak \time 4/4
  a'4 g'8 a' bfc'4 a' | bfc'8 c'' d''4 d''2 | e''8 d'' c'' bfc' c''4 d'' |
  f''8 e'' d'' c'' d''2 | d''8 c'' bfc' a' g' a' bfc' c'' | bfc' a' g'4 a'2 \bar "|." } }
\gap
\markup \bold "4. Hicaz on A"
\score { \new Staff { \key a \hicaz \time 4/4
  d''4. cb''8 bfb'4 a' | bfb'8 cb'' d''4 d''2 | e''8 fb'' g'' fb'' e''4 d'' |
  e''8 d'' cb'' bfb' cb''4 d'' | d''8 cb'' bfb' cb'' bfb'4 a'8 g' | a'1 \bar "|." } }
