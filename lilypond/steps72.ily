% Step-counting note names for 72-EDO, drawn in mixed Sagittal by Ekmelily.
%
% Name = letter + (s | f | ss | ff) + (u | d) + (i | ii | iii)
%        sharp/flat part             up/down   number of steps
% One step is 1/12 tone, 16.7 cents. Examples: bdi, bfui, csdi, bfdii.
%
% Needs Ekmelily and the Bravura font; render with render.sh. See research/sagittal-72-edo.md.

ekmFont = "Bravura"
\include "ekmel.ily"

#(set! ekmLanguages (acons 'steps '(0 ()
  (#x0 #f)
  (#x12 ui)     (#x13 di)
  (#x14 uii)    (#x15 dii)
  (#x1A uiii)   (#x1B diii)
  (#x21A sdiii) (#x21B fuiii)
  (#x22 sdii)   (#x23 fuii)
  (#x24 sdi)    (#x25 fui)
  (#x28 s)      (#x29 f)
  (#x2E sui)    (#x2F fdi)
  (#x30 suii)   (#x31 fdii)
  (#x36 suiii)  (#x37 fdiii)
  (#x44 ss)     (#x45 ff)) ekmLanguages))

\language "steps"
\ekmelicStyle msag
