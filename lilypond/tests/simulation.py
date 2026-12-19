"""Random pieces and imperfect performances of them, to test matching without a recording."""

import math
import random
from dataclasses import dataclass
from fractions import Fraction

from scoreplay.midi import Played
from scoreplay.score import Note

WHOLE = 2.5  # seconds


@dataclass
class Performance:
    notes: list[Note]
    played: list[Played]
    truth: dict[int, set[str]]  # id() of a played note -> IDs of the notes it plays; empty for a wrong or extra one


def piece(rng: random.Random, size: int = 600) -> list[Note]:
    """Two staves with chords, microtones, repeated notes and notes shared by two voices."""
    notes, onset = [], Fraction(0)
    scale = [0, 12, rng.choice([22, 23, 24]), 30, 42, 54, rng.choice([64, 65, 66])]
    melody, beat = 7, 0
    while len(notes) < size:
        length = Fraction(1, rng.choice([4, 4, 8, 8, 8, 16]))
        if rng.random() > 0.15:
            melody = min(16, max(0, melody + rng.choice([-2, -1, -1, 0, 1, 1, 2, 3, -3])))
        tones = {melody} | ({melody - 2} if rng.random() < 0.2 else set()) | ({melody - 4} if rng.random() < 0.2 else set())
        for tone in tones:
            notes.append(Note(0, "right", "a", onset, Fraction(0), length, Fraction(scale[tone % 7] + 72 * (tone // 7))))
        if rng.random() < 0.03:
            top = notes[-1]
            notes.append(Note(0, "right", "b", onset, Fraction(0), length, top.step72))
        if onset >= beat:
            root = rng.randrange(7)
            for tone in {root, root + 3, root + 6} if rng.random() < 0.5 else {root}:
                step = Fraction(scale[tone % 7] + 72 * (tone // 7) - 144)
                notes.append(Note(0, "left", "", onset, Fraction(0), Fraction(1, 2), step))
            beat += Fraction(1, 2)
        onset += length
    notes.sort(key=lambda n: (n.when, n.staff, n.voice, n.step72))
    for number, note in enumerate(notes):
        note.id = f"n{number}"
        note.start = float(note.onset) * WHOLE
        note.end = float(note.onset + note.length) * WHOLE
    return notes


def perform(rng: random.Random, notes: list[Note], errors: float = 0.02, neighbor: float = 0.0) -> Performance:
    """Plays with drifting tempo, loose hands, rolled chords and grace notes. `errors` is the share of notes that are
    missed, and of wrong and of extra ones. `neighbor` is the share of microtones played on the key next to them."""
    place, now, tempo, last = {}, 0.5, 1.0, Fraction(0)
    for onset in sorted({n.onset for n in notes}):
        tempo = min(1.4, max(0.7, tempo * math.exp(rng.gauss(0, 0.03))))
        now += float(onset - last) * WHOLE * tempo
        last = onset
        place[onset] = now
    played, truth = [], {}

    def play(start, length, key, ids):
        note = Played(max(0.0, start), max(0.0, start) + length, key)
        played.append(note)
        truth[id(note)] = ids

    chords = {}
    for note in notes:
        key = math.floor(note.pitch + 0.5)
        chords.setdefault((note.onset, note.staff), {}).setdefault((key, note.step72), []).append(note)
    for (onset, staff), chord in chords.items():
        hand = rng.gauss(0, 0.012)
        roll = 0.03 if len(chord) > 1 and rng.random() < 0.1 else 0.0
        for position, ((key, step72), same) in enumerate(sorted(chord.items())):
            start = place[onset] + hand + rng.gauss(0, 0.008) + position * roll
            length = float(same[0].length) * WHOLE * 0.9
            chance = rng.random()
            if chance < errors:
                continue
            if chance < 2 * errors:
                play(start, length, key + rng.choice([-2, -1, 1, 2]), set())
                continue
            if step72 % 6 and rng.random() < neighbor:
                key += 1 if 60 + step72 / 6 > key else -1
            play(start, length, key, {n.id for n in same})
            if rng.random() < errors:
                play(start + rng.uniform(0.05, 0.3), 0.1, key + rng.choice([-5, -3, 3, 4, 7]), set())
            if rng.random() < 0.01:
                play(start - 0.07, 0.06, key + rng.choice([1, 2]), set())
    played.sort(key=lambda p: (p.start, p.key))
    return Performance(notes, played, truth)


def score(result, performance: Performance) -> tuple[float, float, float]:
    """Shares of: played notes judged correctly, written notes unmatched, and pairs that are wrong."""
    used = {}
    for name, note in result.played.items():
        used.setdefault(id(note), set()).add(name)
    right = sum(bool(ids & used.get(p, set())) if ids else p not in used for p, ids in performance.truth.items())
    wrong = sum(name not in performance.truth[id(note)] for name, note in result.played.items())
    return (
        right / len(performance.played),
        len(result.missed) / len(performance.notes),
        wrong / max(1, len(result.played)),
    )
