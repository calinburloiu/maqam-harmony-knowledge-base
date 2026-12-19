#!/bin/bash
# The default synthesizer: FluidSynth with the Upright Piano KW SoundFont (CC0), which setup.sh downloads.
#   lilypond/synths/piano.sh IN.mid OUT.wav
# Any program with these two arguments can replace it: see lilypond/README.md. It must follow pitch bends on each
# channel separately (MPE). SOUNDFONT selects another SoundFont.
set -euo pipefail
soundfont="${SOUNDFONT:-${XDG_CACHE_HOME:-$HOME/.cache}/maqam-scores/UprightPianoKW.sf2}"
[ -f "$soundfont" ] || { echo "No SoundFont at $soundfont; run lilypond/setup.sh" >&2; exit 1; }
# FluidSynth keeps channel 10 for drums, which this SoundFont does not have, so its notes would be silent. MPE needs it
# as an ordinary channel, so "select" puts the piano there. The low gain avoids clipping; play.py evens out the level.
fluidsynth -n -i -q -r 44100 -g 0.4 -f <(echo "select 9 1 0 0") -o synth.chorus.active=0 \
  -o synth.reverb.room-size=0.5 -o synth.reverb.level=0.4 -F "$2" "$soundfont" "$1" >&2
