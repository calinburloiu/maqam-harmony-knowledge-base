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

% An accidental inside a chord symbol: a name of steps72.ily without its letter, such as #'diii, or a size in whole
% tones. Quarter tones always point down here, so one up is a sharp with an arrow down.
chordAccidental =
#(define-scheme-function (accidental) (scheme?)
  (make-smaller-markup (make-override-markup '(style . super)
    (make-ekmelic-char-text-markup (if (eqv? accidental 1/4) 'sdiii accidental)))))

% Every sus2 and sus4 chord, with or without arrows, in the order "sus4 ♭5". LilyPond would print "♭5 sus4".
#(define sus-symbols
  (let ((sizes (iota 19 -3/4 1/12))
        (degree (lambda (size number)
          (append (if (zero? size) '() (list (chordAccidental size))) (list (number->string number))))))
   (append-map (lambda (number)
    (append-map (lambda (sus)
     (map (lambda (fifth)
       (cons (list (ly:make-pitch 0 (1- number) sus) (ly:make-pitch 0 4 fifth))
        (make-super-markup (make-concat-markup
         (append '("sus") (degree sus number) (if (zero? fifth) '() (cons " " (degree fifth 5))))))))
      sizes))
     sizes))
    '(2 4))))

% Other chords whose symbol LilyPond gets wrong. It would print "6 add9" and "9 add13".
chordExceptions = {
  <c e g a d'>1-\markup \super "6/9"
  <c ef g a d'>1-\markup { "m" \super "6/9" }
  <c e g bf d' a'>1-\markup \super "13"
}

% LilyPond leaves an arrow on the third out of the symbol, so C ediii G would be a plain "C". It writes an arrow on the
% seventh as if from the minor one, and quarter tones up with an arrow up.
#(define (checked-chord-names pitches bass inversion context)
  (let ((intervals (map (lambda (p) (ly:pitch-diff p (car pitches))) (cdr pitches))))
   (if (and (any (lambda (i) (or (= 1/4 (ly:pitch-alteration i))
                                 (and (memv (ly:pitch-steps i) '(2 6)) (not (integer? (* 2 (ly:pitch-alteration i)))))))
                 intervals)
            (not (assoc intervals (ly:context-property context 'chordNameExceptions))))
    (ly:warning "wrong chord symbol for ~a: add it to chordExceptions in example.ily"
      (map (lambda (p) (ekm:pitch-name p "" 'all 0)) pitches)))
   (ignatzek-chord-names pitches bass inversion context)))

\layout {
  \context { \Score \omit BarNumber }
  \context { \Staff \omit TimeSignature }
  \context {
    \ChordNames
    chordNameFunction = #checked-chord-names
    chordNameExceptions = #(append sus-symbols (sequential-music-to-chord-exceptions chordExceptions #t))
  }
}

% Title of one example. Cropped output ignores page spacing, so it brings its own.
title =
#(define-scheme-function (text) (markup?)
  #{ \markup \column { \vspace #0.8 \bold #text \vspace #0.3 } #})

% Replaces one note by another in every octave. \chordmode has no arrows in its chords, so add them afterwards:
% \retune e ediii \chordmode { a1:sus4/e }
retune =
#(define-music-function (from to music) (ly:pitch? ly:pitch? ly:music?)
  (define (same? get pitch) (= (get pitch) (get from)))
  (music-map
    (lambda (m)
      (let ((pitch (ly:music-property m 'pitch)))
        (if (and (ly:pitch? pitch) (same? ly:pitch-notename pitch) (same? ly:pitch-alteration pitch))
            (set! (ly:music-property m 'pitch)
                  (ly:make-pitch (ly:pitch-octave pitch) (ly:pitch-notename to) (ly:pitch-alteration to))))
        m))
    music))

% The tempo of examples with one chord a bar, in whole notes a minute: 1.25 seconds a chord. It is not printed.
chordTempo = \set Score.tempoWholesPerMinute = #48

% Chord symbols over a right-hand staff and a bass staff.
chordExample =
#(define-scheme-function (symbols right left) (ly:music? ly:music? ly:music?)
  #{ \score { <<
    \new ChordNames { \chordTempo #symbols }
    \new PianoStaff << \new Staff { #right } \new Staff { \clef bass #left } >>
  >> } #})
