import random
from statistics import mean

import pytest
from scoreplay.match import match
from simulation import perform, piece, score

PIECES = 15


def run(errors, neighbor=0.0):
    results = []
    for seed in range(PIECES):
        rng = random.Random(seed)
        performance = perform(rng, piece(rng), errors, neighbor)
        results.append(score(match(performance.notes, performance.played), performance))
    return [mean(column) for column in zip(*results)]


@pytest.mark.parametrize(
    "errors, neighbor, right, unmatched",
    [
        pytest.param(0.0, 0.0, 0.99, 0.01, id="clean"),
        pytest.param(0.02, 0.0, 0.97, 0.05, id="normal"),
        pytest.param(0.02, 0.3, 0.95, 0.06, id="normal, microtones on the next key"),
        pytest.param(0.06, 0.0, 0.93, 0.12, id="sloppy"),
    ],
)
def test_live_playing(errors, neighbor, right, unmatched):
    got_right, got_unmatched, wrong = run(errors, neighbor)
    print(f"\n{got_right:.1%} judged correctly, {got_unmatched:.1%} unmatched, {wrong:.1%} of pairs wrong")
    assert got_right >= right
    assert got_unmatched <= unmatched


def test_a_different_piece_is_rejected():
    for seed in range(PIECES):
        rng = random.Random(seed)
        performance = perform(rng, piece(rng))
        assert match(piece(random.Random(1000 + seed)), performance.played).wrong_file


def test_a_missed_note_gets_the_time_of_its_chord():
    rng = random.Random(1)
    performance = perform(rng, piece(rng, 60), errors=0)
    gone = performance.played[20]
    performance.played.remove(gone)
    result = match(performance.notes, performance.played)
    (name,) = performance.truth[id(gone)]
    assert [n.id for n in result.missed] == [name]
    assert result.times[name] == pytest.approx(gone.start, abs=0.15)
