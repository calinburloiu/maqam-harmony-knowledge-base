"""Renders a score with LilyPond and reads from its tags which shape is which note."""

import os
import re
import shutil
import subprocess
import threading
from dataclasses import dataclass, field
from fractions import Fraction
from functools import cache
from pathlib import Path
from xml.sax.saxutils import unescape

from . import LILYPOND_DIR, PlayError, Unplayable

LEAD_IN = 0.25  # seconds before the first note
SCORE_GAP = 1.0  # seconds between the scores of one file
GRACE_FACTOR = Fraction(1, 2)  # grace notes sound at half their written length, before the beat

LAYOUTS = {
    # One page as tall as the music, with the line width of example.ily.
    "tall": r"""
      page-breaking = #ly:one-page-breaking
      paper-width = 196\mm  line-width = 190\mm  left-margin = 3\mm  right-margin = 3\mm
      top-margin = 1\mm  bottom-margin = 2\mm
      top-system-spacing = #'((basic-distance . 4) (minimum-distance . 0) (padding . 1))
      top-markup-spacing = #'((basic-distance . 0) (minimum-distance . 0) (padding . 0))
      markup-system-spacing = #'((basic-distance . 3) (minimum-distance . 0) (padding . 1.5))
      score-markup-spacing = #'((basic-distance . 8) (minimum-distance . 0) (padding . 2))
      score-system-spacing = #'((basic-distance . 10) (minimum-distance . 0) (padding . 3))
      system-system-spacing = #'((basic-distance . 10) (minimum-distance . 0) (padding . 3))""",
    # 16:9 pages for video. Smaller paper makes larger notes.
    "pages": r"""
      paper-width = 240\mm  paper-height = 135\mm  line-width = 216\mm  left-margin = 12\mm  right-margin = 12\mm
      top-margin = 8\mm  bottom-margin = 8\mm  ragged-bottom = ##t  ragged-last-bottom = ##t""",
}

# LilyPond writes "serif" and "sans", and "sans" means nothing to a browser.
FONTS = {
    "serif": "C059, 'Century Schoolbook', 'Times New Roman', Times, serif",
    "sans": "'Nimbus Sans', Helvetica, Arial, sans-serif",
    "typewriter": "'Nimbus Mono PS', 'Courier New', monospace",
}

TAG = re.compile(r'<g class="(NoteHead|Tie|Accidental)"((?: data-[a-z0-9]+="[^"]*")+)>')
MUSIC_TEXT = re.compile(
    r'<text font-family="Bravura" font-size="([\d.]+)" text-anchor="start" fill="currentColor">\s*'
    r"<tspan>([^<]*)</tspan>\s*</text>"
)


ITEM = re.compile(
    r'<g transform="translate\(([-\d.]+), ([-\d.]+)\)">\s*<(\w+)([^>]*)>(?:\s*<tspan>([^<]*)</tspan>)?'
)
SIZE = re.compile(r'width="([\d.]+)mm" height="([\d.]+)mm" viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"')


@dataclass
class Note:
    """A written note: one sound, with several heads if it is tied."""

    score: int
    staff: str
    voice: str
    onset: Fraction  # in whole notes from the start of its score
    grace: Fraction  # negative for a grace note
    length: Fraction  # ties included
    step72: Fraction  # 1/12 tones from middle C
    id: str = ""
    start: float = 0.0  # seconds, at the score's own tempo
    end: float = 0.0

    @property
    def when(self):
        return self.score, self.onset, self.grace

    @property
    def pitch(self) -> float:
        """As a MIDI note number with a fraction."""
        return 60 + float(self.step72) / 6


@dataclass
class Score:
    notes: list[Note]
    svgs: list[str]  # cleaned: every head, tie and accidental has data-note
    page_of: dict[str, int] = field(default_factory=dict)  # note ID -> page of its first head


def ekmelily() -> Path:
    folder = Path(os.environ.get("EKMELILY", Path.home() / "ekmelily")) / "ly"
    if not (folder / "ekmel.ily").exists():
        raise PlayError(f"Ekmelily not found in {folder.parent}; run lilypond/setup.sh")
    return folder


def render(source: Path, layout: str, work: Path) -> tuple[list[str], list[list[str]]]:
    """Returns the raw SVG pages, and the tempo and repeat events."""
    out = work / layout
    out.mkdir(parents=True, exist_ok=True)
    wrapper, events = out / "scoreplay-wrapper.ly", out / "events"
    quoted = [str(p).replace("\\", "/").replace('"', '\\"') for p in (LILYPOND_DIR / "tags.ily", source.resolve())]
    wrapper.write_text(
        '\\version "2.26.0"\n' + "".join(f'\\include "{p}"\n' for p in quoted) + f"\\paper {{ {LAYOUTS[layout]} }}\n"
    )
    command = ["lilypond", "-I", ekmelily(), "-I", LILYPOND_DIR, "--loglevel=WARN", "--svg", "-o", out / "page", wrapper]
    result = subprocess.run(command, env={**os.environ, "PLAY_EVENTS": str(events)}, capture_output=True, text=True)
    if result.returncode:
        raise PlayError(f"LilyPond failed on {source}:\n{result.stderr.strip()}")
    pages = sorted(out.glob("page*.svg"), key=lambda p: int((re.findall(r"-(\d+)$", p.stem) or [0])[0]))
    return [p.read_text() for p in pages], [line.split() for line in events.read_text().splitlines()]


def read(source: Path, layout: str, work: Path) -> Score:
    """Renders the score and returns its notes, timed at the score's own tempo, with the cleaned SVGs."""
    raw, events = render(source, layout, work)
    notes, note_of = _join_ties(raw)
    ids = {}
    for number, note in enumerate(notes):
        note.id = f"n{number}"
    for head, note in note_of.items():
        ids[head] = note.id
    _time(notes, events)
    score = Score(notes, [_clean(svg, ids) for svg in raw])
    for number, svg in enumerate(raw):
        for tag in TAG.finditer(svg):
            if tag[1] == "NoteHead":
                score.page_of.setdefault(ids[_head(_attributes(tag[2]))], number)
    if not notes:
        raise _unplayable("it has no notes", score)
    if any(event[0] == "repeat" for event in events):
        raise _unplayable("repeat signs are not supported yet, so write the repeat out", score)
    return score


def _unplayable(reason: str, score: Score) -> Unplayable:
    error = Unplayable(reason)
    error.score = score
    return error


def _attributes(text: str) -> dict[str, str]:
    return {k: unescape(v, {"&quot;": '"'}) for k, v in re.findall(r'data-([a-z0-9]+)="([^"]*)"', text)}


def _head(a: dict[str, str]):
    """What identifies a note head in every layout: never its place on the page."""
    return int(a["score"]), Fraction(a["onset"]), Fraction(a["grace"]), a["staff"], a["voice"], Fraction(a["step72"])


def _join_ties(svgs: list[str]) -> tuple[list[Note], dict[tuple, Note]]:
    lengths, ties = {}, {}
    for svg in svgs:
        for kind, text in TAG.findall(svg):
            a = _attributes(text)
            if kind == "NoteHead":
                lengths[_head(a)] = Fraction(a["length"])
            elif kind == "Tie":
                ties[_head(a)] = Fraction(a["to"])
    note_of, notes = {}, []
    for head in sorted(lengths):
        if head not in note_of:
            score, onset, grace, staff, voice, step72 = head
            note_of[head] = Note(score, staff, voice, onset, grace, lengths[head], step72)
            notes.append(note_of[head])
        if head in ties:
            score, _, _, staff, voice, step72 = head
            # A tie can lead into another voice of the same staff, so the same voice is only preferred.
            after = [h for h in lengths if (h[0], h[1], h[3], h[5]) == (score, ties[head], staff, step72) and h[2] == 0]
            if after:
                tied = min(after, key=lambda h: h[4] != voice)
                note_of[tied] = note_of[head]
                note_of[head].length = tied[1] + lengths[tied] - note_of[head].onset
    return notes, note_of


def _time(notes: list[Note], events: list[list[str]]):
    """Sets start and end in seconds. The scores of a file follow one another with a short gap."""
    tempos, ends = {}, {}
    for kind, score, onset, *rest in events:
        if kind == "tempo":
            tempos.setdefault(int(score), []).append((Fraction(onset), Fraction(rest[0]) / 60))  # wholes a second
        elif kind == "end":
            ends[int(score)] = Fraction(onset)

    def seconds(score: int, moment: Fraction) -> float:
        total, changes = Fraction(0), tempos[score]
        for (begin, speed), (until, _) in zip(changes, changes[1:] + [(None, None)]):
            stop = moment if until is None else min(until, moment)
            if stop > begin:
                total += (stop - begin) / speed
        return float(total)

    def whole(score: int, moment: Fraction) -> Fraction:
        return 1 / [speed for begin, speed in tempos[score] if begin <= moment][-1]

    base, bases = 0.0, {}
    for score in sorted(ends):
        bases[score] = base
        base += seconds(score, ends[score]) + SCORE_GAP
    for note in notes:
        beat = bases[note.score] + seconds(note.score, note.onset)
        if note.grace:
            factor = whole(note.score, note.onset) * GRACE_FACTOR
            note.start = beat + float(note.grace * factor)
            note.end = note.start + float(note.length * factor)
        else:
            note.start, note.end = beat, bases[note.score] + seconds(note.score, note.onset + note.length)
    if notes:
        shift = LEAD_IN - min(note.start for note in notes)
        for note in notes:
            note.start, note.end = round(note.start + shift, 4), round(note.end + shift, 4)


def _clean(svg: str, ids: dict[tuple, str]) -> str:
    svg = TAG.sub(lambda t: f'<g class="{t[1]}" data-note="{ids[_head(_attributes(t[2]))]}">', svg)
    svg = MUSIC_TEXT.sub(lambda t: _outline(unescape(t[2]), float(t[1])), svg)
    if "Bravura" in svg:
        raise PlayError("a Bravura text in the SVG was not recognized; check MUSIC_TEXT against LilyPond's output")
    return re.sub(r'font-family="(serif|sans|typewriter)"', lambda t: f'font-family="{FONTS[t[1]]}"', svg)


def extent(svg: str) -> tuple[float, float, float, float]:
    """Roughly where the music is on the page: left, top, right, bottom, in units of the viewBox (staff spaces)."""
    left, top, right, bottom = [], [], [], []
    for x, y, kind, attributes, text in ITEM.findall(svg):
        x, y = float(x), float(y)
        number = lambda name: float((re.findall(rf'\b{name}="([-\d.]+)"', attributes) or [0])[0])
        width = {"line": max(number("x1"), number("x2")), "rect": number("x") + number("width"),
                 "text": 0.58 * number("font-size") * len(unescape(text))}.get(kind, 1.4)
        left.append(x), right.append(x + width), top.append(y - 3), bottom.append(y + 3)
    return min(left, default=0), min(top, default=0), max(right, default=1), max(bottom, default=1)


def crop_width(svg: str) -> str:
    """Cuts off the empty part to the right of the music."""
    size = SIZE.search(svg)
    width_mm, height_mm, width, height = map(float, size.groups())
    new = min(width, extent(svg)[2] + 2)
    return SIZE.sub(f'width="{width_mm * new / width:.2f}mm" height="{height_mm}mm" viewBox="0 0 {new:.4f} {height}"',
                    svg, count=1)


def zoom(svgs: list[str], limit: float = 1.5) -> list[str]:
    """Centers the pages of a video and enlarges short scores, all pages alike."""
    boxes = [extent(svg) for svg in svgs]
    left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
    right, bottom = max(b[2] for b in boxes), max(b[3] for b in boxes)
    width, height = map(float, SIZE.search(svgs[0]).groups()[2:])
    scale = min(limit, max(1.0, min(0.92 * width / (right - left), 0.92 * height / (bottom - top))))
    w, h = width / scale, height / scale
    x, y = (left + right - w) / 2, (top + bottom - h) / 2
    return [re.sub(r'viewBox="[^"]*"', f'viewBox="{x:.4f} {y:.4f} {w:.4f} {h:.4f}"', svg, count=1) for svg in svgs]


@cache
def _bravura():
    from fontTools.ttLib import TTFont

    home = Path.home()
    places = [home / "Library/Fonts", Path("/Library/Fonts"), home / ".local/share/fonts", home / ".fonts",
              Path("/usr/local/share/fonts"), Path("/usr/share/fonts")]
    files = [Path(os.environ["BRAVURA"])] if "BRAVURA" in os.environ else [
        f for place in places if place.is_dir() for f in sorted(place.rglob("Bravura.otf"))
    ]
    if not files:
        raise PlayError("the Bravura font was not found; run lilypond/setup.sh, or set BRAVURA to Bravura.otf")
    return TTFont(files[0])


# Scores are built in threads, and fontTools loads a font bit by bit while it is used.
_FONT_IN_USE = threading.Lock()


@cache
def _outline(text: str, size: float) -> str:
    """A text in Bravura as a shape, so that a reader needs no music font."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    with _FONT_IN_USE:
        font = _bravura()
        glyphs, names, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
        pen, x = SVGPathPen(glyphs, ntos=lambda n: f"{n:.4f}".rstrip("0").rstrip(".")), 0.0
        for character in text:
            glyph = glyphs[names[ord(character)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, 0)))
            x += glyph.width * scale
        return f'<path d="{pen.getCommands()}" fill="currentColor"/>'


def require(*programs: str):
    for program in programs:
        if not shutil.which(program):
            raise PlayError(f"{program} not found; see the setup in guides/sheet-music.md")
