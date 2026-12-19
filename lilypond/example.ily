% Shared header for the musical examples: 72-EDO in mixed Sagittal, with this
% repository's chord symbols. Include it by relative path and render with render.sh.

\include "steps72.ily"

#(set-global-staff-size 18)
\paper {
  tagline = ##f
  indent = 0
  line-width = 190\mm
  ragged-right = ##t
}

% LilyPond would print "♭5 sus4", "6 add9" and "9 add13".
chordExceptions = {
  <c f gf>1-\markup \super "sus4 ♭5"
  <c df gf>1-\markup \super "sus♭2 ♭5"
  <c e g a d'>1-\markup \super "6/9"
  <c ef g a d'>1-\markup { "m" \super "6/9" }
  <c e g bf d' a'>1-\markup \super "13"
}

\layout {
  \context { \Score \omit BarNumber }
  \context { \Staff \omit TimeSignature }
  \context {
    \ChordNames
    chordNameExceptions = #(sequential-music-to-chord-exceptions chordExceptions #t)
  }
}

% Title of one example. Cropped output ignores page spacing, so it brings its own.
title =
#(define-scheme-function (text) (markup?)
  #{ \markup \column { \vspace #0.8 \bold #text \vspace #0.3 } #})

% Chord symbols over a right-hand staff and a bass staff.
chordExample =
#(define-scheme-function (symbols right left) (ly:music? ly:music? ly:music?)
  #{ \score { <<
    \new ChordNames { #symbols }
    \new PianoStaff << \new Staff { #right } \new Staff { \clef bass #left } >>
  >> } #})
