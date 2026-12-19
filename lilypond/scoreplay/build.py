"""Puts score, timing and sound together, and writes the folder that the widget reads."""

import hashlib
import json
import os
import re
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from . import LILYPOND_DIR, REPO, PlayError, Unplayable, audio, midi
from . import match as matching
from .score import Score, crop_width, read

OUT = REPO / "_scores"
AUDIO_TYPES = (".wav", ".flac", ".m4a", ".mp3", ".ogg")
OFFSET = re.compile(r"^%\s*play-offset:\s*(-?[\d.]+)\s*$", re.M)


@dataclass
class Options:
    midi: Path | None = None
    audio: Path | None = None
    offset: float | None = None
    synth: str | None = None


@dataclass
class Performance:
    score: Score
    midi: Path
    audio: Path
    spans: dict[str, tuple[float, float | None]]  # note ID -> start and end in the audio; no end if not played
    report: str


def companions(source: Path, options: Options) -> Options:
    """A recording next to the score, with its name: NAME.mid and NAME.wav (or another audio type)."""
    found = [source.with_suffix(s) for s in AUDIO_TYPES if source.with_suffix(s).exists()]
    if len(found) > 1 and not options.audio:
        raise PlayError(f"{source.name} has more than one audio file: {', '.join(f.name for f in found)}")
    own_midi = source.with_suffix(".mid")
    offset = OFFSET.search(source.read_text())
    return Options(
        options.midi or (own_midi if own_midi.exists() else None),
        options.audio or (found[0] if found else None),
        options.offset if options.offset is not None else float(offset[1]) if offset else None,
        options.synth,
    )


def prepare(source: Path, options: Options, work: Path, layout: str = "tall") -> Performance:
    """Works out when each note sounds in the audio, making the MIDI and the audio if there are none."""
    score, given = read(source, layout, work), companions(source, options)
    midi_file, spans, lines = given.midi, {}, []
    if midi_file:
        played = midi.read(midi_file)
        result = matching.match(score.notes, played)
        lines.append(f"{len(result.played)} of {len(score.notes)} written notes matched to {midi_file.name}")
        if result.missed:
            lines.append("not played: " + ", ".join(describe(n, result.times[n.id]) for n in result.missed))
        if result.extra:
            lines.append("not written: " + ", ".join(f"key {p.key} at {p.start:.2f} s" for p in result.extra))
        if result.wrong_file:
            raise PlayError(f"{midi_file.name} does not seem to be a performance of {source.name}:\n" + lines[0])
        for note in score.notes:
            hit = result.played.get(note.id)
            spans[note.id] = (hit.start, hit.end) if hit else (result.times[note.id], None)
        starts = [p.start for p in played]
    else:
        midi_file = work / "score.mid"
        midi.write(score.notes, midi_file)
        spans = {n.id: (n.start, n.end) for n in score.notes}
        starts = sorted(n.start for n in score.notes)

    sound, offset = given.audio, 0.0
    if sound:
        offset = given.offset if given.offset is not None else audio.find_offset(sound, starts)
        lines.append(f"{sound.name} starts {offset:+.3f} s from its MIDI")
    else:
        sound = work / "score.wav"
        audio.synthesize(audio.synthesizer(given.synth), midi_file, sound)
    return Performance(score, midi_file, sound, _tidy(score, spans, offset), "\n".join(lines))


def describe(note, time: float) -> str:
    return f"{note.id} (score {note.score + 1}, whole note {note.onset}, pitch {note.pitch:.2f}) at {time:.2f} s"


def _tidy(score: Score, spans: dict, offset: float) -> dict[str, tuple[float, float | None]]:
    """Applies the offset, and leaves a visible gap between two notes at the same pitch."""
    by_pitch, tidy = {}, {}
    for note in score.notes:
        by_pitch.setdefault(note.step72, []).append(note.id)
    for names in by_pitch.values():
        begins = sorted({spans[n][0] for n in names if spans[n][1] is not None})
        for name in names:
            start, end = spans[name]
            if end is not None:
                following = next((b for b in begins if b > start), None)
                if following is not None:
                    end = min(end, following - midi.REPEAT_GAP)
                end = round(max(end, start + 0.02) + offset, 3)
            tidy[name] = max(0.0, round(start + offset, 3)), end
    return tidy


def folder_of(source: Path, out: Path = OUT) -> Path:
    """_scores/theory/NOTE/NAME.play for theory/NOTE/NAME.ly. Scores made inside _scores stay where they are."""
    source, out = source.resolve(), out.resolve()
    for base in (out, REPO):
        if source.is_relative_to(base):
            return out / source.relative_to(base).with_suffix(".play")
    raise PlayError(f"{source} is outside the repository")


def build(source: Path, options: Options = Options(), out: Path = OUT, force: bool = False) -> str:
    """Writes the folder for one score, unless it is up to date. Returns a line for the log."""
    folder, key = folder_of(source, out), _key(source, options)
    stamp = folder / ".key"
    name = os.path.relpath(source, REPO)
    if not force and stamp.exists() and stamp.read_text() == key:
        return f"{name}: up to date"
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent, prefix=".work-") as temporary:
        work = Path(temporary)
        new = work / "new"
        new.mkdir()
        data = {"version": 1, "title": source.stem, "svg": "score.svg", "audio": "audio.m4a", "midi": "score.mid"}
        try:
            performance = prepare(source, options, work)
        except Unplayable as problem:
            score, log = problem.score, f"{name}: shown without a player, because {problem}"
            data |= {"audio": None, "midi": None, "notes": []}
        else:
            score, log = performance.score, "\n  ".join(filter(None, [f"{name}: built", performance.report]))
            staves = {n.id: n.staff for n in score.notes}
            data["notes"] = [
                {"id": i, "start": start, "end": end, "staff": staves[i]}
                for i, (start, end) in sorted(performance.spans.items(), key=lambda item: (item[1][0], item[0]))
            ]
            audio.encode(performance.audio, new / "audio.m4a")
            shutil.copyfile(performance.midi, new / "score.mid")
        (new / "score.svg").write_text(crop_width(score.svgs[0]))
        (new / "score.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        (new / ".key").write_text(key)
        shutil.rmtree(folder, ignore_errors=True)
        new.rename(folder)
    return log


def build_all(sources: list[Path], options: Options = Options(), out: Path = OUT, force=False, log=print) -> bool:
    """Builds scores in parallel and reports every failure. Returns whether all went well."""

    def one(source: Path):
        try:
            return True, build(source, options, out, force)
        except PlayError as error:
            return False, f"{os.path.relpath(source, REPO)}: FAILED\n{error}"

    with ThreadPoolExecutor(min(8, os.cpu_count() or 2)) as pool:
        results = list(pool.map(one, sources))
    for _, line in results:
        log(line)
    return all(ok for ok, _ in results)


def _key(source: Path, options: Options) -> str:
    """Changes whenever anything that the folder is made from changes."""
    given = companions(source, options)
    files = [*_with_includes(source), LILYPOND_DIR / "tags.ily", *sorted(Path(__file__).parent.glob("*.py"))]
    files += [f for f in (given.midi, given.audio) if f]
    if not given.audio:
        files.append(audio.synthesizer(given.synth))
    digest = hashlib.sha256(str(given.offset).encode())
    for file in files:
        digest.update(file.name.encode() + b"\0" + hashlib.sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def _with_includes(source: Path, seen: dict | None = None) -> list[Path]:
    """The score and the files of this repository that it includes."""
    seen = {} if seen is None else seen
    if source.resolve() not in seen:
        seen[source.resolve()] = None
        for name in re.findall(r'\\include\s+"([^"]+)"', source.read_text()):
            for file in (source.parent / name, LILYPOND_DIR / name):
                if file.exists():
                    _with_includes(file, seen)
                    break
    return list(seen)
