#!/bin/bash
# Renders LilyPond examples to self-contained SVGs next to their sources.
#   lilypond/render.sh            every example in the repository
#   lilypond/render.sh FILE.ly…   only these
# Requires:
#   - Ekmelily: git clone https://github.com/tr-igem/ekmelily ~/ekmelily
#     (or set EKMELILY to its folder)
#   - the Bravura font (SMuFL): https://github.com/steinbergmedia/bravura
set -euo pipefail
cd "$(dirname "$0")/.."
export EKMELILY="${EKMELILY:-$HOME/ekmelily}"
[ -f "$EKMELILY/ly/ekmel.ily" ] || { echo "Ekmelily not found in $EKMELILY; see the top of this script" >&2; exit 1; }

render() {
  local src="$1" tmp name
  tmp="$(mktemp -d)"; name="$(basename "$src" .ly)"
  # The Cairo backend draws glyphs as shapes, so the SVG needs no fonts.
  if ! lilypond -I "$EKMELILY/ly" --loglevel=WARN -dbackend=cairo --svg -dcrop -o "$tmp/$name" "$src" >&2; then
    rm -rf "$tmp"; echo "FAILED $src" >&2; return 1
  fi
  # Enlarge, and add a margin and a white background so it reads in dark mode.
  perl -0pe 's{width="([\d.]+)" height="([\d.]+)" viewBox="0 0 [\d.]+ [\d.]+">}{
    my ($w, $h) = ($1 + 16, $2 + 16);
    sprintf(q(width="%d" height="%d" viewBox="-8 -8 %s %s"><rect x="-8" y="-8" width="%s" height="%s" fill="white"/>),
      $w * 1.8, $h * 1.8, $w, $h, $w, $h)}e or die "unexpected SVG header\n"' \
    "$tmp/$name.cropped.svg" > "${src%.ly}.svg" || { rm -rf "$tmp"; return 1; }
  rm -rf "$tmp"; echo "${src%.ly}.svg"
}
export -f render

if [ $# -eq 0 ]; then set -- $(find theory lilypond/demos -name '*.ly' | sort); fi
printf '%s\0' "$@" | xargs -0 -n 1 -P 4 bash -c 'render "$1"' _
