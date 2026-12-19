"""From a score, with or without a recording next to it, to the web folder and the video."""

import json
import random
import subprocess

import mido
import numpy as np
import pytest
from scoreplay import LILYPOND_DIR, PlayError, audio, midi, video
from scoreplay.build import Options, build, prepare
from scoreplay.score import read

MUSIC = r"""\score { \new PianoStaff <<
  \new Staff { d''4. csdi''8 bfui'4 a' | bfui'8 csdi'' d''4 d''2 | e''8 d'' csdi'' bfui' csdi''4 d'' | d''8 csdi'' bfui'4 a'2 }
  \new Staff { \clef bass a,1 | d | a, | a, } >> }"""


@pytest.fixture
def source(tmp_path):
    file = tmp_path.resolve() / "hicaz.ly"
    file.write_text(f'\\version "2.26.0"\n\\include "{LILYPOND_DIR}/example.ily"\n{MUSIC}\n')
    return file


def result(source):
    return json.loads((source.parent / "hicaz.play/score.json").read_text())


def perform(source, missing=(), seed=5):
    """A live performance of the score: uneven time, loose hands, one wrong note and no notes for `missing`."""
    rng, notes = random.Random(seed), read(source, "tall", source.parent / "work").notes
    now, last, when = 1.0, 0.0, {}
    for start in sorted({n.start for n in notes}):
        now, last = now + (start - last) * rng.uniform(0.75, 1.3), start
        when[start] = now
    events, truth = [], {}
    for note in notes:
        if note.id in missing:
            continue
        start = truth[note.id] = when[note.start] + rng.uniform(-0.015, 0.015)
        events += [(start, 90, midi.key_of(note)), (start + 0.8 * (note.end - note.start), 0, midi.key_of(note))]
    events += [(when[notes[5].start] + 0.12, 60, 50), (when[notes[5].start] + 0.2, 0, 50)]
    track, tick = mido.MidiTrack(), 0
    for time, velocity, key in sorted(events):
        track.append(mido.Message("note_on", note=key, velocity=velocity, time=round(time * 960) - tick))
        tick = round(time * 960)
    track.append(mido.MetaMessage("end_of_track", time=1500))
    mido.MidiFile(type=0, ticks_per_beat=480, tracks=[track]).save(source.with_suffix(".mid"))
    return truth


def test_score_alone(source):
    assert build(source, out=source.parent).endswith("built")
    data = result(source)
    assert [n["start"] for n in data["notes"]] == sorted(n["start"] for n in data["notes"])
    assert all(n["end"] > n["start"] for n in data["notes"])
    assert build(source, out=source.parent).endswith("up to date")


def test_own_performance_replaces_the_generated_one(source):
    """NAME.mid and NAME.wav next to the score: the MIDI sets the colors, and the audio is the sound."""
    build(source, out=source.parent)
    generated = result(source)
    truth = perform(source, missing={"n7"})
    raw = source.parent / "raw.wav"
    audio.synthesize(audio.synthesizer(), source.with_suffix(".mid"), raw)
    delay = 0.35
    subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-af", f"adelay={delay * 1000:.0f}:all=1",
                    source.with_suffix(".wav")], check=True)
    log = build(source, out=source.parent)
    assert "not played: n7" in log and "not written: key 50" in log
    notes = {n["id"]: n for n in result(source)["notes"]}
    assert notes.keys() == {n["id"] for n in generated["notes"]}
    assert notes["n7"]["end"] is None
    for name, start in truth.items():
        assert notes[name]["start"] == pytest.approx(start + delay, abs=0.02)
    encoded = audio.samples(source.parent / "hicaz.play/audio.m4a")
    assert len(encoded) == pytest.approx(len(audio.samples(source.with_suffix(".wav"))), abs=2100)


def test_midi_alone_is_synthesized(source):
    truth = perform(source)
    build(source, out=source.parent)
    notes = {n["id"]: n for n in result(source)["notes"]}
    assert all(notes[name]["start"] == pytest.approx(start, abs=0.01) for name, start in truth.items())


def test_an_offset_can_be_written_in_the_score(source):
    perform(source)
    audio.synthesize(audio.synthesizer(), source.with_suffix(".mid"), source.with_suffix(".wav"))
    before = prepare(source, Options(), source.parent / "a").spans["n0"][0]
    source.write_text(source.read_text() + "% play-offset: 1.5\n")
    after = prepare(source, Options(), source.parent / "b").spans["n0"][0]
    assert after - before == pytest.approx(1.5, abs=0.02)


def test_a_wrong_midi_file_is_refused(source):
    track = mido.MidiTrack()
    for key in range(30, 60):
        track += [mido.Message("note_on", note=key, velocity=80, time=100), mido.Message("note_off", note=key, time=100)]
    mido.MidiFile(type=0, tracks=[track]).save(source.with_suffix(".mid"))
    with pytest.raises(PlayError, match="does not seem to be a performance of hicaz.ly"):
        build(source, out=source.parent)


def test_colors_in_the_video_change_on_time(source, tmp_path):
    """Finds the first frame after every change, and compares the red in it with the frame before."""
    target = tmp_path / "hicaz.mp4"
    video.export(source, target, Options())
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", target, "-vf", "scale=480:270,format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 270, 480, 3).astype(np.int16)
    red = np.stack([(f[..., 0] - f[..., 1]) > 60 for f in frames])
    changed = np.flatnonzero((red[1:] != red[:-1]).sum(axis=(1, 2)) > 8) + 1
    performance = prepare(source, Options(), tmp_path / "again", "pages")
    wanted = sorted({round(t * video.FPS) for span in performance.spans.values() for t in span})
    assert all(min(abs(changed - frame)) <= 1 for frame in wanted)
    assert all(min(abs(np.array(wanted) - frame)) <= 1 for frame in changed)
