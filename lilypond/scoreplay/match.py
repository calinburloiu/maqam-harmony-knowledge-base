"""Matches a live performance to the written notes, by piano key alone. See design/score-core.md#matching."""

import math
from dataclasses import dataclass
from statistics import median

import numpy as np

from .midi import Played
from .score import Note

WRONG_KEY = 1.0  # a played note that is not written at this place
SKIP = 0.7  # a written note that is passed over
AGAIN = 0.8  # the same key twice in one chord
TOGETHER, APART = 0.04, 0.15  # seconds: closer than this is one chord, further is probably not
NUDGE = 0.45  # how strongly the two limits above count
REACH = 0.4  # seconds between a note and the time found for its chord
NEIGHBOR = 0.15  # the key next to it counts as this many seconds further away
GIVE_UP = 0.3  # more unmatched notes than this mean a wrong file


@dataclass
class Match:
    played: dict[str, Played]  # note ID -> played note
    times: dict[str, float]  # note ID -> when its chord sounds, also if the note was not played
    missed: list[Note]
    extra: list[Played]

    @property
    def wrong_file(self) -> bool:
        return len(self.missed) > GIVE_UP * (len(self.played) + len(self.missed))


def keys_of(note: Note) -> set[int]:
    """The piano key nearest to a note. A quarter tone lies between two, and either can be tuned to it."""
    return {math.floor(note.pitch + 0.5), math.ceil(note.pitch - 0.5)}


def match(notes: list[Note], played: list[Played]) -> Match:
    chords = {}
    for note in notes:
        chords.setdefault(note.when, []).append(note)
    chords = [chords[when] for when in sorted(chords)]
    if not played:
        return Match({}, {n.id: n.start for n in notes}, list(notes), [])
    times = _find_places(chords, played)
    return _pair(chords, times, played)


def _find_places(chords: list[list[Note]], played: list[Played]) -> np.ndarray:
    """Decides which chord each played note belongs to, and returns a time for every chord."""
    count = len(chords)
    allowed = np.zeros((128, count), bool)
    for j, chord in enumerate(chords):
        for note in chord:
            allowed[list(keys_of(note)), j] = True
    sizes = np.array([len({frozenset(keys_of(n)) for n in chord}) for chord in chords], float)
    passed = np.concatenate([[0], np.cumsum(sizes)]) * SKIP  # cost of skipping all chords before j

    index = np.arange(count)
    cost = passed[:-1] + np.where(allowed[played[0].key], 0, WRONG_KEY)
    since = np.zeros(count, int)  # the first played note of the chord, on the best path to it
    came_from = [index]
    last_on = {played[0].key: 0}
    for i in range(1, len(played)):
        gap, key = played[i].start - played[i - 1].start, played[i].key
        stay = cost + (NUDGE if gap > APART else 0) + np.where(since <= last_on.get(key, -1), AGAIN, 0)
        # The best chord to come from is the cheapest one so far, after paying for the chords in between.
        ahead = cost - passed[1:]
        best = np.minimum.accumulate(ahead)
        source = np.maximum.accumulate(np.where(ahead <= best, index, 0))
        move = np.full(count, np.inf)
        move[1:] = best[:-1] + passed[1:-1] + (NUDGE if gap < TOGETHER else 0)
        moved = move < stay
        previous = np.where(moved, np.concatenate([[0], source[:-1]]), index)
        came_from.append(previous)
        cost = np.where(moved, move, stay) + np.where(allowed[key], 0, WRONG_KEY)
        since = np.where(moved, i, since)
        last_on[key] = i

    j = int(np.argmin(cost + passed[-1] - passed[1:]))
    starts = {}
    for i in range(len(played) - 1, -1, -1):
        if allowed[played[i].key, j]:
            starts.setdefault(j, []).append(played[i].start)
        j = int(came_from[i][j])

    written = np.array([min(n.start for n in chord) for chord in chords])
    if not starts:
        return written - written[0] + played[0].start
    found = sorted(starts)
    known, heard = written[found], np.array([median(starts[j]) for j in found])
    times = np.interp(written, known, heard)
    speed = (heard[-1] - heard[0]) / (known[-1] - known[0]) if len(found) > 1 else 1.0
    before, after = written < known[0], written > known[-1]
    times[before] = heard[0] - (known[0] - written[before]) * speed
    times[after] = heard[-1] + (written[after] - known[-1]) * speed
    return times


def _pair(chords: list[list[Note]], times: np.ndarray, played: list[Played]) -> Match:
    starts = np.array([p.start for p in played])
    candidates = []
    for j, chord in enumerate(chords):
        first, last = np.searchsorted(starts, [times[j] - REACH, times[j] + REACH])
        for note in chord:
            keys = keys_of(note)
            for i in range(first, last):
                away = min(abs(played[i].key - key) for key in keys)
                if away <= 1:
                    candidates.append((abs(starts[i] - times[j]) + away * NEIGHBOR, j, note.id, i))
    pairs, taken, used_by = {}, set(), {}
    note_keys = {n.id: keys_of(n) for chord in chords for n in chord}
    for _, j, name, i in sorted(candidates):
        if name in pairs:
            continue
        # Two voices on one note are one key, so they share the played note.
        if i not in taken or any(c == j and note_keys[o] == note_keys[name] for c, o in used_by[i]):
            pairs[name] = played[i]
            taken.add(i)
            used_by.setdefault(i, []).append((j, name))
    return Match(
        pairs,
        {n.id: float(times[j]) for j, chord in enumerate(chords) for n in chord},
        [n for chord in chords for n in chord if n.id not in pairs],
        [p for i, p in enumerate(played) if i not in taken],
    )
