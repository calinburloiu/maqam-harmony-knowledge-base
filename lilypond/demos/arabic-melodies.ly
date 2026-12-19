\version "2.26.0"
% Arabic maqamat with LilyPond's own files, no add-on needed.
% The melodies are made up to show the notation; they are not from the repertoire.
\include "hel-arabic.ly"  % includes arabic.ly and adds maqamat such as saba
\language "english"       % arabic.ly selects Italian names; qf = half-flat

#(set-global-staff-size 20)
\paper { tagline = ##f indent = 0 line-width = 190\mm ragged-right = ##t markup-system-spacing.padding = 2 }
\layout { \context { \Score \omit BarNumber } }

scaleStaff = \with { \omit TimeSignature \override TextScript.font-size = -2 \override TextScript.font-shape = #'italic }
gap = \markup \vspace #1

\markup \bold "1. Rast on C"
\score { \new Staff \with \scaleStaff { \cadenzaOn \key c \rast
  c'4^"jins Rast" d' eqf' f' g'^"jins Upper Rast" a' bqf' c'' \bar "|." } }
\score { \new Staff { \key c \rast \time 4/4
  c'4. d'8 eqf'4 d'8 c' | d' eqf' f' eqf' d'4 g' | g'8 a' bqf' a' g'4 f'8 eqf' |
  c''4 bf'8 a' g'2 | a'8 g' f' eqf' f' eqf' d'4 | eqf'8 d' c' d' c'2 \bar "|." } }
\gap
\markup \bold "2. Bayati on D"
\score { \new Staff \with \scaleStaff { \cadenzaOn \key d \bayati
  d'4^"jins Bayati" eqf' f' g'^"jins Nahawand" a' bf' c'' d'' \bar "|." } }
\score { \new Staff { \key d \bayati \time 4/4
  d'4 eqf'8 f' g'2 | f'8 g' a' g' f' eqf' d'4 | g'8 a' bf' a' g'4 a' |
  c''8 bf' a' g' a'4 g' | f'8 g' f' eqf' d' eqf' f'4 | eqf'8 d' c' eqf' d'2 \bar "|." } }
\gap
\markup \bold "3. Hijaz on D"
\score { \new Staff \with \scaleStaff { \cadenzaOn \key d \hijaz
  d'4^"jins Hijaz" ef' fs' g'^"jins Nahawand" a' bf' c'' d'' \bar "|." } }
\score { \new Staff { \key d \hijaz \time 4/4
  g'4. fs'8 ef'4 d' | ef'8 fs' g' a' g'2 | a'8 bf' c'' bf' a'4 g' |
  d''8 c'' bf' a' bf' a' g'4 | a'8 g' fs' ef' fs'4 g' | fs'8 ef' d' ef' d'2 \bar "|." } }
\gap
\markup \bold "4. Saba on D"
\score { \new Staff \with \scaleStaff { \cadenzaOn \key d \saba
  d'4^"jins Saba" eqf' f'^"jins Hijaz" gf' a' bf'^"jins ‘Ajam" c'' d'' \bar "|." } }
\score { \new Staff { \key d \saba \time 4/4
  d'8 eqf' f' eqf' f'2 | gf'8 f' eqf' f' eqf'4 d' | f'8 gf' a' gf' f'2 |
  bf'8 a' gf' f' gf' f' eqf'4 | c''8 bf' a' gf' a' gf' f'4 | gf'8 f' eqf' d' eqf'4 d'8 c' | d'1 \bar "|." } }
\gap
\markup \bold "5. Huzam on E half-flat"
\score { \new Staff \with \scaleStaff { \cadenzaOn \key eqf \huzam
  eqf'4^"jins Sikah" f' g'^"jins Hijaz" af' b' c''^"jins Rast" d'' eqf'' \bar "|." } }
\score { \new Staff { \key eqf \huzam \time 4/4
  eqf'4 f'8 g' g'2 | af'8 g' f' g' f'4 eqf' | g'8 af' b' c'' b'4 af'8 g' |
  c''8 b' af' g' af'4 g' | f'8 g' af' g' f' eqf' d'4 | f'8 eqf' d' f' eqf'2 \bar "|." } }
