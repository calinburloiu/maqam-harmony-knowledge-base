"""Exports an MP4 in which notes are colored while they sound. See design/score-video.md."""

import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import audio
from .build import Options, Performance, prepare
from .score import zoom

FPS = 60
SIZES = {"1080p": (1920, 1080), "4k": (3840, 2160)}
COLORS = ["#d1123f", "#1456c8", "#0b7a4b", "#a35200"]  # one per staff with --color-by staff


def export(source: Path, target: Path, options: Options, size: str = "1080p", by_staff: bool = False) -> str:
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        performance = prepare(source, options, work, layout="pages")
        length = len(audio.samples(performance.audio)) / audio.RATE
        stretches = cut(performance, length)
        images = _draw(performance, stretches, work, SIZES[size], by_staff)
        listing = work / "images.txt"
        lines = ["ffconcat version 1.0"]
        for (first, last, *_), image in zip(stretches, images):
            lines += [f"file {image.name}", f"option framerate {FPS}", f"duration {(last - first) / FPS:.6f}"]
        listing.write_text("\n".join([*lines, f"file {images[-1].name}", f"option framerate {FPS}"]) + "\n")
        frames = stretches[-1][1]
        audio.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing, "-i", performance.audio,
             "-map", "0:v", "-map", "1:a",
             "-vf", f"fps={FPS},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-frames:v", frames,
             "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-tune", "animation",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", target.resolve()],
            "ffmpeg", cwd=work,
        )
    return "\n  ".join(filter(None, [f"{target}: {length:.1f} s, {len(set(images))} images", performance.report]))


def cut(performance: Performance, length: float) -> list[tuple[int, int, int, frozenset]]:
    """Splits the piece wherever something changes: first frame, frame after the last, page, sounding notes."""
    spans, page_of = performance.spans, performance.score.page_of
    sounding = {name: span for name, span in spans.items() if span[1] is not None}
    frame = lambda seconds: round(seconds * FPS)
    turns = {}
    for name, (start, _) in spans.items():
        turns[page_of[name]] = min(turns.get(page_of[name], start), start)
    total = max(frame(length), 1)
    edges = {0, total} | {frame(t) for span in sounding.values() for t in span} | {frame(t) for t in turns.values()}
    edges = sorted(e for e in edges if 0 <= e <= total)
    stretches = []
    for first, last in zip(edges, edges[1:]):
        page = max((p for p, t in turns.items() if frame(t) <= first), default=0)
        on = frozenset(n for n, (start, end) in sounding.items() if frame(start) <= first < frame(end))
        stretches.append((first, last, page, on))
    return stretches


def _draw(performance: Performance, stretches, work: Path, size: tuple[int, int], by_staff: bool) -> list[Path]:
    """Draws each different picture once."""
    staves = sorted({(n.score, n.staff) for n in performance.score.notes})
    names = list(dict.fromkeys(staff for _, staff in staves))
    color = {n.id: COLORS[names.index(n.staff) % len(COLORS)] if by_staff else COLORS[0] for n in performance.score.notes}
    pages, pictures = zoom(performance.score.svgs), {}
    for _, _, page, on in stretches:
        pictures.setdefault((page, on), work / f"image-{len(pictures):05}.png")

    def draw(item):
        (page, on), target = item
        svg = re.sub(
            r'data-note="(n\d+)"',
            lambda m: f'{m[0]} style="color:{color[m[1]]}"' if m[1] in on else m[0],
            pages[page],
        )
        audio.run(["rsvg-convert", "-w", size[0], "-h", size[1], "-b", "white", "-o", target], "rsvg-convert",
                  input=svg.encode())

    with ThreadPoolExecutor(min(8, os.cpu_count() or 2)) as pool:
        list(pool.map(draw, pictures.items()))
    return [pictures[page, on] for _, _, page, on in stretches]
