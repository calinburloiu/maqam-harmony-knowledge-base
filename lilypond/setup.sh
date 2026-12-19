#!/bin/bash
# Gets what the scores need and no package manager has: Ekmelily and the piano SoundFont. Safe to run again.
# Then lists what is still missing.
set -euo pipefail

ekmelily="${EKMELILY:-$HOME/ekmelily}"
if [ ! -f "$ekmelily/ly/ekmel.ily" ]; then
  git clone -q https://github.com/tr-igem/ekmelily "$ekmelily"
  git -C "$ekmelily" checkout -q 75382327ea5211e5370a0b1ca5fc21dbdde81e0f
fi

cache="${XDG_CACHE_HOME:-$HOME/.cache}/maqam-scores"
if [ ! -f "$cache/UprightPianoKW.sf2" ]; then
  work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
  curl -fsSL --retry 3 -o "$work/piano.7z" \
    https://freepats.zenvoid.org/Piano/UprightPianoKW/UprightPianoKW-SF2-20220221.7z
  echo "17c084c6e4205233dc49b34e4bc44a9b2d7c7a2c02b04729ecda77079b07c826  $work/piano.7z" | shasum -a 256 -c - >/dev/null
  mkdir "$work/piano"
  # macOS's tar reads 7z; on Linux it takes 7z or bsdtar.
  if command -v 7z >/dev/null; then 7z x -y -o"$work/piano" "$work/piano.7z" >/dev/null
  elif command -v bsdtar >/dev/null; then bsdtar -xf "$work/piano.7z" -C "$work/piano"
  else tar -xf "$work/piano.7z" -C "$work/piano"; fi
  mkdir -p "$cache"
  mv "$(find "$work/piano" -name '*.sf2' | head -1)" "$cache/UprightPianoKW.sf2"
fi

missing=0
for program in lilypond ffmpeg fluidsynth rsvg-convert uv; do
  command -v "$program" >/dev/null || { echo "Missing: $program"; missing=1; }
done
found=0
for folder in ~/Library/Fonts /Library/Fonts ~/.local/share/fonts ~/.fonts /usr/share/fonts /usr/local/share/fonts; do
  [ -d "$folder" ] && [ -n "$(find "$folder" -name Bravura.otf)" ] && found=1
done
if [ "$found" = 0 ]; then
  echo "Missing: the Bravura font, https://github.com/steinbergmedia/bravura"; missing=1
fi
[ "$missing" = 0 ] || exit 1
echo "Everything is installed."
