import re
import sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction

import pytest
from scoreplay import LILYPOND_DIR, REPO, Unplayable, score as reading
from scoreplay.score import LEAD_IN, SCORE_GAP, read

CIRCLES = sorted((REPO / "theory/quartal-harmony").glob("circles-*.ly"))
OTHERS = sorted({*REPO.glob("theory/**/*.ly"), *REPO.glob("lilypond/demos/*.ly")} - set(CIRCLES))


def compile(tmp_path, music):
    source = tmp_path / "test-score.ly"
    source.write_text(f'\\version "2.26.0"\n\\include "{LILYPOND_DIR}/example.ily"\n{music}\n')
    return read(source, "tall", tmp_path)


@pytest.mark.parametrize("source", CIRCLES, ids=lambda p: p.stem)
def test_circles(source, tmp_path):
    score = read(source, "tall", tmp_path)
    text = source.read_text()
    chords = re.findall(r"<([a-g][^<>]*)>", text)
    heads = sum(len(chord.split()) for chord in chords)
    ties = sum(chord.count("~") for chord in chords)
    basses = 2 * 8
    assert len(chords) == 2 * 8
    assert len(score.notes) == heads - ties + basses
    tied = [n for n in score.notes if n.length > 1]
    assert sum(n.length - 1 for n in tied) == ties
    assert {n.score for n in score.notes} == {0, 1}
    starts = sorted({n.start for n in score.notes})
    assert starts[1] - starts[0] == pytest.approx(60 / 48), "the tempo of \\chordExample"


@pytest.mark.parametrize("source", CIRCLES + OTHERS, ids=lambda p: p.stem)
def test_both_layouts_agree_and_need_no_music_font(source, tmp_path):
    tall, pages = read(source, "tall", tmp_path), read(source, "pages", tmp_path)
    assert len(tall.svgs) == 1
    assert tall.notes == pages.notes
    for svg in tall.svgs + pages.svgs:
        assert "Bravura" not in svg and "data-onset" not in svg and str(REPO) not in svg
    drawn = set(re.findall(r'data-note="(n\d+)"', tall.svgs[0]))
    assert drawn == {n.id for n in tall.notes}
    assert set(pages.page_of) == drawn


def test_tempo_grace_notes_voices_and_sagittal(tmp_path):
    score = compile(tmp_path, r"""
      \score { \new PianoStaff <<
        \new Staff { \tempo 4=60 << { bdi'4 d''~ d''2 } \\ { g'4 d'' \grace c''8 e'2 } >> \tempo 4=120 r4 bfuii'4 }
        \new Staff { \clef bass c1 r2 } >> }
      \score { \new Staff { c'4 } }""")
    notes = {(n.score, float(n.step72), n.voice): n for n in score.notes}
    at = lambda *key: (notes[key].start - LEAD_IN, notes[key].end - LEAD_IN)
    assert at(0, 65, "1") == pytest.approx((0, 1))
    assert at(0, 84, "1") == pytest.approx((1, 4)), "tied"
    assert at(0, 84, "2") == pytest.approx((1, 2)), "a unison keeps its own length"
    assert at(0, 72, "2") == pytest.approx((1.75, 2)), "the grace note ends on the beat"
    assert at(0, -72, "") == pytest.approx((0, 4))
    assert at(0, 62, "") == pytest.approx((4.5, 5)), "after the tempo change"
    assert at(1, 0, "")[0] == pytest.approx(5 + SCORE_GAP)
    assert notes[0, 65, "1"].length == Fraction(1, 4)


def test_ties_in_chords(tmp_path):
    score = compile(tmp_path, r"\score { \new Staff { <d' g'~ c''~>1 <f'~ g' c''~> <f' b'~ c''> <a' b' e''> } }")
    lengths = {(n.onset, n.step72): n.length for n in score.notes}
    assert lengths == {(0, 12): 1, (0, 42): 2, (0, 72): 3, (1, 30): 2, (2, 66): 2, (3, 54): 1, (3, 96): 1}


def test_tie_across_lines(tmp_path):
    score = compile(tmp_path, r"\score { \new Staff { c'1~ \break c'1 } }")
    assert [n.length for n in score.notes] == [2]
    assert score.svgs[0].count('class="Tie" data-note="n0"') == 2


@pytest.mark.parametrize("guide", sorted(REPO.glob("guides/*.md")), ids=lambda p: p.stem)
def test_examples_in_the_guides_compile(guide, tmp_path):
    blocks = re.findall(r"^```lilypond\n(.*?)^```", guide.read_text(), re.M | re.S)
    examples = [block for block in blocks if "\\version" in block]
    assert examples
    for number, music in enumerate(examples):
        source = tmp_path / f"example-{number}.ly"
        source.write_text(music.replace("../../lilypond", str(LILYPOND_DIR)))
        assert read(source, "tall", tmp_path).notes


@pytest.mark.parametrize("music", [r"\repeat volta 2 { c'4 }", r"\repeat percent 2 { c'1 }", "r1"])
def test_unplayable_scores_are_still_drawn(music, tmp_path):
    with pytest.raises(Unplayable) as problem:
        compile(tmp_path, rf"\score {{ \new Staff {{ {music} }} }}")
    assert "<svg" in problem.value.score.svgs[0]


def test_unfolded_repeats_play(tmp_path):
    assert len(compile(tmp_path, r"\score { \new Staff { \unfoldRepeats { \repeat volta 2 { c'4 d' } } } }").notes) == 4


def test_threads_can_share_the_music_font():
    """Without the lock, nearly every drawing fails when Python switches threads this often."""
    signs, usual = "\ue30b\ue262\ue260\ue30a\ue302\ue303", sys.getswitchinterval()
    right = [reading._outline(sign, 10) for sign in signs]
    sys.setswitchinterval(1e-6)
    try:
        for _ in range(5):
            reading._bravura.cache_clear()
            reading._outline.cache_clear()
            reading._bravura()  # opened, but not read yet
            with ThreadPoolExecutor(len(signs)) as pool:
                assert list(pool.map(lambda sign: reading._outline(sign, 10), signs)) == right
    finally:
        sys.setswitchinterval(usual)
