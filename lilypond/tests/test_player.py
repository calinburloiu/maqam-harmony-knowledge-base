"""The web player in a real browser. Needs Google Chrome."""

import json
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest
from scoreplay import LILYPOND_DIR
from scoreplay.build import build

playwright = pytest.importorskip("playwright.sync_api")

MUSIC = {
    "one": r"""\score { \new PianoStaff <<
        \new Staff { \tempo 4=120 << { bdi'4 d''~ d''2 } \\ { g'4 d'' \grace c''8 e'2 } >> r4 bfuii'4 bfuii' bfuii' }
        \new Staff { \clef bass c1 d1 } >> }""",
    "two": r"\score { \new Staff { \tempo 4=240 c'4 edi' g' bfdii' | c''1 } }",
    "repeat": r"\score { \new Staff { \repeat volta 2 { c'4 d' } } }",
}


class Handler(SimpleHTTPRequestHandler):
    """Python's server ignores range requests, and without them a browser cannot seek."""

    def do_GET(self):
        path, wanted = self.translate_path(self.path), re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if not wanted:
            return super().do_GET()
        with open(path, "rb") as file:
            data = file.read()
        first, last = int(wanted[1]), min(int(wanted[2] or len(data) - 1), len(data) - 1)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {first}-{last}/{len(data)}")
        self.send_header("Content-Length", str(last - first + 1))
        self.end_headers()
        self.wfile.write(data[first : last + 1])

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    root = tmp_path_factory.mktemp("site").resolve()
    for name, music in MUSIC.items():
        source = root / f"{name}.ly"
        source.write_text(f'\\version "2.26.0"\n\\include "{LILYPOND_DIR}/example.ily"\n{music}\n')
        build(source, out=root)
    (root / "player.js").write_text((LILYPOND_DIR / "score-player.js").read_text())
    players = "".join(
        f'<score-player id="{n}" src="{n}.play/score.json"><img alt="Score {n}"></score-player>' for n in [*MUSIC, "gone"]
    )
    (root / "index.html").write_text(f'<!DOCTYPE html><script type="module" src="player.js"></script>{players}')
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=root))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield root, f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()


@pytest.fixture(scope="module")
def browser():
    with playwright.sync_playwright() as p:
        try:
            chrome = p.chromium.launch(
                channel="chrome", args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"]
            )
        except playwright.Error as error:
            pytest.skip(f"Chrome did not start: {error}")
        yield chrome
        chrome.close()


@pytest.fixture
def page(site, browser):
    page = browser.new_page(viewport={"width": 900, "height": 1400})
    page.goto(site[1])
    page.wait_for_function("['one', 'two'].every((id) => document.getElementById(id).audio?.duration > 0)")
    yield page
    page.close()


def data(site, name):
    return {n["id"]: n for n in json.loads((site[0] / f"{name}.play/score.json").read_text())["notes"]}


def test_a_click_on_every_note_goes_to_it_and_colors_it(page, site):
    clicked = 0
    for name in ("one", "two"):
        notes = data(site, name)
        for head in page.locator(f"#{name} .NoteHead").all():
            note = head.get_attribute("data-note")
            head.click(force=True)
            page.wait_for_function("(id) => !document.getElementById(id).audio.seeking", arg=name)
            at, colored = page.evaluate(
                """([id, note]) => { const p = document.getElementById(id);
                return [p.audio.currentTime, p.shapes.get(note).every((s) => s.classList.contains('on'))]; }""",
                [name, note],
            )
            # Two voices can share a place on the page; then a click takes one of the two notes there.
            assert min(abs(at - n["start"]) for n in notes.values()) < 0.01
            if abs(at - notes[note]["start"]) < 0.01:
                assert colored
                clicked += 1
    total = page.locator("#one .NoteHead, #two .NoteHead").count()
    tied = 1  # its second head goes to the start of the first, which is the same note
    assert clicked >= total - tied


def test_colors_follow_the_sound(page, site):
    # In 3 of about 110 runs on a Mac, something outside the page paused the sound halfway. The cause was not found, but
    # it was not the player, whose only button had been clicked once. A reader would press play again, and so does this.
    page.evaluate("""() => {
      const p = document.getElementById('one'), seen = (window.seen = {});
      p.audio.addEventListener('pause', () => p.audio.ended || p.audio.play());
      p.audio.addEventListener('play', function watch() {
        for (const s of p.shadowRoot.querySelectorAll('.NoteHead.on')) seen[s.dataset.note] ??= p.audio.currentTime;
        if (!p.audio.ended) requestAnimationFrame(watch);
      });
    }""")
    page.locator("#one button").click()
    page.wait_for_function("document.getElementById('one').audio.ended", timeout=20000)
    seen = page.evaluate("window.seen")
    notes = data(site, "one")
    assert set(seen) == set(notes)
    late = {i: seen[i] - notes[i]["start"] for i in notes}
    print(f"\ncolored {min(late.values()) * 1000:.0f} to {max(late.values()) * 1000:.0f} ms after the sound")
    assert all(-0.01 <= x <= 0.05 for x in late.values())
    assert page.locator("#one .on").count() == 0, "nothing stays colored at the end"


def test_one_player_at_a_time(page):
    page.locator("#one button").click()
    page.wait_for_function("document.getElementById('one').audio.currentTime > 0.1")
    page.locator("#two button").click()
    page.wait_for_function("document.getElementById('two').audio.currentTime > 0.1")
    assert page.evaluate("[document.getElementById('one').audio.paused, document.getElementById('two').audio.paused]") == [
        True, False]
    assert page.locator("#one button").get_attribute("aria-label") == "Play Score one"
    assert page.locator("#two button").get_attribute("aria-label") == "Pause Score two"


def test_slider_by_keyboard(page):
    slider = page.locator("#two input")
    slider.focus()
    for _ in range(30):
        page.keyboard.press("ArrowRight")
    assert page.evaluate("document.getElementById('two').audio.currentTime") == pytest.approx(0.3, abs=0.02)
    assert page.locator("#two .NoteHead.on").count() == 1


def test_a_score_that_cannot_play_is_still_shown(page):
    page.locator("#repeat .NoteHead").first.wait_for()
    assert page.locator("#repeat button").count() == 0


def test_a_missing_file_shows_an_error_and_the_fallback(page):
    page.locator("#gone .error").wait_for()
    assert "score.json is missing (404)" in page.locator("#gone .error").inner_text()
    assert page.locator("#gone > img").is_visible()


def test_phone(site, browser):
    page = browser.new_page(viewport={"width": 390, "height": 800})
    page.goto(site[1])
    page.locator("#one button").wait_for()
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    page.close()
