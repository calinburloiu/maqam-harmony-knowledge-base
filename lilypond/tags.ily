% Tags for played scores: marks every note head, tie and accidental in the SVG with the note it belongs to, and lists
% tempos and repeats. Included only by play.py, before the score. See design/score-core.md.
%
% Only LilyPond's plain SVG backend writes the tags; the Cairo backend of render.sh ignores them.

#(ly:set-option 'point-and-click #f)

% Tempos and repeats are not objects on the page, so they go to a file: "tempo SCORE ONSET WHOLES-PER-MINUTE".
#(define play-events
  (let ((file (getenv "PLAY_EVENTS"))) (if file (open-output-file file) (current-error-port))))
#(define (play-event . words)
  (format play-events "~{~a~^ ~}\n" words)
  (force-output play-events))

% A file can hold several scores, and each starts again at moment 0, so they are numbered.
#(define play-score -1)

#(define (Play_score_engraver context)
  (let ((tempo #f) (score #f))
   (define (onset) (ly:moment-main (ly:context-current-moment context)))
   (make-engraver
    ((initialize engraver)
     (set! play-score (1+ play-score))
     (set! score play-score))
    (listeners
     ((volta-repeat-start-event engraver event) (play-event "repeat" score (onset)))
     ((volta-repeat-end-event engraver event) (play-event "repeat" score (onset)))
     ((dal-segno-event engraver event) (play-event "repeat" score (onset)))
     ((percent-event engraver event) (play-event "repeat" score (onset))))
    ((process-music engraver)
     (let ((now (ly:context-property context 'tempoWholesPerMinute)))
      (if (not (equal? now tempo))
       (begin
        (set! tempo now)
        (play-event "tempo" score (onset) (if (ly:moment? now) (ly:moment-main now) now))))))
    ((finalize engraver)
     (play-event "end" score (onset))))))

% Staves without a name are numbered in the order in which they first sound.
#(define play-staves '())
#(define (play-staff context)
  (let* ((staff (ly:context-find context 'Staff)) (known (assq staff play-staves)))
   (if known (cdr known)
    (let* ((id (ly:context-id staff))
           (same (filter (lambda (s) (eqv? (cadr s) play-score)) play-staves))
           (name (if (or (string-null? id) (string-prefix? "\\" id) (string-prefix? "uniqueContext" id)) (number->string (length same)) id)))
     (set! play-staves (acons staff (cons play-score name) play-staves))
     (cons play-score name)))))

#(define (play-note-tags note)
  (let ((event (event-cause note)) (when (grob::when note)))
   `((data-onset . ,(format #f "~a" (ly:moment-main when)))
     (data-grace . ,(format #f "~a" (ly:moment-grace when)))
     (data-length . ,(format #f "~a" (ly:moment-main (ly:event-property event 'length))))
     (data-step72 . ,(format #f "~a" (* 12 (ly:pitch-tones (ly:event-property event 'pitch))))))))

#(define (Play_note_engraver context)
  (define (where)
   (let ((staff (play-staff context)))
    `((data-score . ,(number->string (car staff)))
      (data-staff . ,(cdr staff))
      (data-voice . ,(ly:context-id context)))))
  (make-engraver
   (acknowledgers
    ((note-head-interface engraver grob source)
     (let ((w (where)))
      ; a procedure, because the onset is not known yet
      (ly:grob-set-property! grob 'output-attributes
       (lambda (g) `((class . "NoteHead") ,@w ,@(play-note-tags g))))))
    ((tie-interface engraver grob source)
     (let ((w (where)))
      (ly:grob-set-property! grob 'output-attributes
       (lambda (g)
        ; the pieces of a tie broken across lines end at the line; only the original knows both notes
        (let ((tie (or (ly:grob-original g) g)))
         `((class . "Tie") ,@w ,@(play-note-tags (ly:spanner-bound tie LEFT))
           (data-to . ,(format #f "~a" (ly:moment-main (grob::when (ly:spanner-bound tie RIGHT))))))))))))))

\layout {
  \context { \Voice \consists #Play_note_engraver }
  \context {
    \Score
    \consists #Play_score_engraver
    % Without a \tempo: 96 quarter notes a minute.
    tempoWholesPerMinute = #24
    \override Accidental.output-attributes =
      #(lambda (g)
        `((class . "Accidental")
          ,@(filter (lambda (a) (not (eq? (car a) 'class)))
             (ly:grob-property (ly:grob-parent g Y) 'output-attributes))))
  }
}
