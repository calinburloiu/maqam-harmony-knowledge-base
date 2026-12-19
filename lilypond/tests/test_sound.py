import subprocess
from fractions import Fraction

import mido
import numpy as np
import pytest
from scoreplay import LILYPOND_DIR, audio, midi
from scoreplay.score import Note

PIANO = LILYPOND_DIR / "synths/piano.sh"


def note(name, start, end, step72):
    return Note(0, "", "", Fraction(0), Fraction(0), Fraction(1), Fraction(step72), name, start, end)


def cents_off(sound, start, pitch):
    """How far the strongest partial near a pitch is from it, over 0.7 seconds."""
    part = sound[int((start + 0.15) * audio.RATE) : int((start + 0.85) * audio.RATE)]
    spectrum = np.abs(np.fft.rfft(part * np.hanning(len(part)), 1 << 20))
    hertz = np.fft.rfftfreq(1 << 20, 1 / audio.RATE)
    wanted = 440 * 2 ** ((pitch - 69) / 12)
    near = (hertz > wanted * 2 ** (-60 / 1200)) & (hertz < wanted * 2 ** (60 / 1200))
    return 1200 * np.log2(hertz[near][spectrum[near].argmax()] / wanted)


def test_microtones_sound_at_their_pitch(tmp_path):
    """Each chord needs a different bend for every note, and together they use all channels, 10 included."""
    steps = [0, 23, 45, 62]  # far from each other's harmonics, which would be measured instead
    notes = [note(f"n{i}{s}", 0.25 + i, 1.2 + i, s + i) for i in range(6) for s in steps]
    midi.write(notes, tmp_path / "a.mid")
    audio.synthesize(PIANO, tmp_path / "a.mid", tmp_path / "a.wav")
    sound = audio.samples(tmp_path / "a.wav")
    off = [cents_off(sound, n.start, n.pitch) for n in notes]
    # The piano itself is not perfectly tuned, so compare with how far off it is without bends.
    midi.write([note(f"p{i}", 0.25 + i, 1.2 + i, 6 * midi.key_of(n) - 360) for i, n in enumerate(notes)], tmp_path / "b.mid")
    audio.synthesize(PIANO, tmp_path / "b.mid", tmp_path / "b.wav")
    plain = audio.samples(tmp_path / "b.wav")
    own = [cents_off(plain, 0.25 + i, midi.key_of(n)) for i, n in enumerate(notes)]
    assert np.abs(np.array(off) - own).max() < 5


def test_the_default_synthesizer_follows_mts(tmp_path):
    """A performance can be tuned with MTS: octave tuning, 1 byte, non-real-time. Here every E is 50 cents low."""
    tuning = [64] * 4 + [14] + [64] * 7
    track = mido.MidiTrack([
        mido.Message("sysex", data=[0x7E, 0x7F, 0x08, 0x08, 0x03, 0x7F, 0x7F, *tuning]),
        mido.Message("note_on", note=64, velocity=80, time=480),
        mido.Message("note_off", note=64, time=1920),
        mido.MetaMessage("end_of_track", time=960),
    ])
    mido.MidiFile(type=0, ticks_per_beat=960, tracks=[track]).save(tmp_path / "a.mid")
    audio.synthesize(PIANO, tmp_path / "a.mid", tmp_path / "a.wav")
    assert cents_off(audio.samples(tmp_path / "a.wav"), 0.25, 63.5) == pytest.approx(0, abs=8)


def test_written_midi_reads_back(tmp_path):
    notes = [note("n0", 0.25, 1, 0), note("n1", 1, 2, 0), note("n2", 0.25, 2, 41), note("n3", 0.25, 1, 0)]
    midi.write(notes, tmp_path / "a.mid")
    played = midi.read(tmp_path / "a.mid")
    assert [(p.key, round(p.start, 2)) for p in played] == [(60, 0.25), (67, 0.25), (60, 1)], "a unison is one key"
    assert played[0].end == pytest.approx(1 - midi.REPEAT_GAP, abs=0.002)


@pytest.mark.parametrize("delay", [0.0, 0.137, 2.5])
def test_offset(delay, tmp_path):
    rng = np.random.default_rng(3)
    starts = 0.4 + np.cumsum(rng.uniform(0.15, 0.7, 40))
    notes = [note(f"n{i}", s, s + 0.4, 6 * int(rng.integers(0, 14))) for i, s in enumerate(starts)]
    midi.write(notes, tmp_path / "a.mid")
    audio.synthesize(PIANO, tmp_path / "a.mid", tmp_path / "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-i", tmp_path / "a.wav", "-af", f"adelay={delay * 1000:.0f}:all=1",
                    tmp_path / "late.flac"], check=True)
    assert audio.find_offset(tmp_path / "late.flac", list(starts)) == pytest.approx(delay, abs=0.02)
