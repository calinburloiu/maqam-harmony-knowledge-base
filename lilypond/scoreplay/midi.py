"""Reads performances, and writes scores as microtonal MIDI."""

import math
from dataclasses import dataclass
from pathlib import Path

import mido

from .score import Note

TAIL = 2.0  # seconds after the last note, for its reverb
REPEAT_GAP = 0.04  # seconds between two notes on one key
MEMBERS = range(1, 16)  # channels 2 to 16: the members of MPE's lower zone
BEND_RANGE = 2  # semitones; much finer than MPE's default of 48


@dataclass
class Played:
    start: float
    end: float
    key: int


def read(path: Path) -> list[Played]:
    """The notes of a performance. Bends, tuning messages and the pedal do not matter here."""
    notes, sounding, now = [], {}, 0.0
    for message in mido.MidiFile(path):
        now += message.time
        if message.type not in ("note_on", "note_off"):
            continue
        place = message.channel, message.note
        if place in sounding:
            sounding.pop(place).end = now
        if message.type == "note_on" and message.velocity:
            sounding[place] = Played(now, now, message.note)
            notes.append(sounding[place])
    for note in sounding.values():
        note.end = now
    return sorted(notes, key=lambda n: (n.start, n.key))


def key_of(note: Note) -> int:
    return math.floor(note.pitch + 0.5)


def write(notes: list[Note], path: Path):
    """Writes the score as MPE: notes that sound together with different bends get channels of their own."""
    sounds = {}  # voices that share a note are one key
    for note in notes:
        place = note.start, key_of(note), note.pitch
        sounds[place] = max(sounds.get(place, 0), note.end)
    sounds = sorted((start, end, key, pitch) for (start, key, pitch), end in sounds.items())

    bends, free_at, last_on, events = {}, {c: -1.0 for c in MEMBERS}, {}, []
    for start, end, key, pitch in sounds:
        bend = round((pitch - key) / BEND_RANGE * 8192)
        # A channel can be shared by notes with the same bend, unless they are on the same key. Otherwise, take the
        # channel that has been silent longest, so that a new bend does not touch a note that still rings.
        shared = [c for c in MEMBERS if bends.get(c) == bend and last_on.get((c, key), (-1, -1))[1] <= start]
        channel = shared[0] if shared else min(MEMBERS, key=lambda c: free_at[c])
        if bends.get(channel) != bend:
            bends[channel] = bend
            events.append((start, 1, mido.Message("pitchwheel", channel=channel, pitch=bend)))
        free_at[channel] = max(free_at[channel], end)
        last_on[channel, key] = (start, end)
        follows = [s for s, _, k, _ in sounds if k == key and start < s <= end + REPEAT_GAP]
        if follows:
            end = max(start + 0.02, min(end, min(follows) - REPEAT_GAP))
        events.append((start, 2, mido.Message("note_on", channel=channel, note=key, velocity=80)))
        events.append((end, 0, mido.Message("note_off", channel=channel, note=key)))

    track = mido.MidiTrack()
    track.append(mido.MetaMessage("set_tempo", tempo=500_000))
    track += _rpn(0, 6, len(MEMBERS))  # MPE: the lower zone, with all member channels
    for channel in MEMBERS:
        track += _rpn(channel, 0, BEND_RANGE)
    file = mido.MidiFile(type=0, ticks_per_beat=960, tracks=[track])
    tick, last = lambda seconds: round(seconds * 1920), 0
    for time, _, message in sorted(events, key=lambda e: e[:2]):
        track.append(message.copy(time=tick(time) - last))
        last = tick(time)
    track.append(mido.MetaMessage("end_of_track", time=round(TAIL * 1920)))
    file.save(path)


def _rpn(channel: int, parameter: int, value: int) -> list[mido.Message]:
    pairs = [(101, 0), (100, parameter), (6, value), (38, 0), (101, 127), (100, 127)]
    return [mido.Message("control_change", channel=channel, control=c, value=v) for c, v in pairs]
