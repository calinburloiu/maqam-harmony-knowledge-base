"""Synthesizes MIDI, converts audio, and finds how much later the audio starts than its MIDI."""

import os
import subprocess
from pathlib import Path

import numpy as np

from . import LILYPOND_DIR, PlayError

RATE = 22050
HOP = 110  # 5 ms
PEAK = -2.0  # dB, the loudest point of synthesized audio


def run(command: list, what: str, **options) -> subprocess.CompletedProcess:
    result = subprocess.run([str(c) for c in command], capture_output=True, **options)
    if result.returncode:
        raise PlayError(f"{what} failed:\n{result.stderr.decode(errors='replace').strip()[-2000:]}")
    return result


def synthesizer(path: str | None = None) -> Path:
    """Any program that is called as `SYNTH IN.mid OUT.wav`."""
    synth = Path(path or os.environ.get("SCORE_SYNTH") or LILYPOND_DIR / "synths/piano.sh").expanduser().resolve()
    if not os.access(synth, os.X_OK):
        raise PlayError(f"the synthesizer {synth} is not a program")
    return synth


def synthesize(synth: Path, midi: Path, wav: Path):
    """Renders the MIDI and evens out the level, so that all examples sound equally loud."""
    raw = wav.with_suffix(".raw.wav")
    run([synth, midi, raw], f"the synthesizer {synth.name}")
    peak = float(np.abs(samples(raw)).max(initial=0))
    if peak < 1e-4:
        raise PlayError(f"the synthesizer {synth.name} made no sound from {midi.name}")
    gain = PEAK - 20 * np.log10(peak)
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"volume={gain:.2f}dB", wav], "ffmpeg")
    raw.unlink()


def encode(audio: Path, m4a: Path):
    """AAC for browsers, with the index first so that it plays while loading."""
    run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-vn", "-map_metadata", "-1", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", m4a], "ffmpeg")


def samples(audio: Path) -> np.ndarray:
    out = run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", RATE, "-f", "f32le", "-"], "ffmpeg").stdout
    return np.frombuffer(out, np.float32)


def find_offset(audio: Path, starts: list[float]) -> float:
    """How many seconds later the audio is than the MIDI whose notes start at `starts`.

    The first sound gives a rough answer. Comparing all note starts of the first minute near it makes it exact."""
    sound = samples(audio)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(sound, (512, 512)), 1024)[::HOP]
    spectrum = np.log1p(100 * np.abs(np.fft.rfft(frames[: 80 * RATE // HOP] * np.hanning(1024))))
    attack = np.maximum(0, np.diff(spectrum, axis=0, prepend=spectrum[:1])).sum(axis=1)
    level = np.sqrt((frames[: len(attack)] ** 2).mean(axis=1))
    loud = np.flatnonzero(level > 0.05 * level.max())
    if not len(loud) or not starts:
        raise PlayError(f"{audio.name} is silent")
    rough = loud[0] * HOP / RATE - starts[0]
    early = np.array([s for s in starts if s <= starts[0] + 60])

    def agreement(offset: float) -> float:
        at = np.round((early + offset) * RATE / HOP).astype(int)
        at = at[(at >= 1) & (at < len(attack) - 1)]
        return float(attack[at].sum() + 0.5 * (attack[at - 1].sum() + attack[at + 1].sum()))

    return round(float(max(np.arange(rough - 0.12, rough + 0.12, 0.005), key=agreement)), 3)
