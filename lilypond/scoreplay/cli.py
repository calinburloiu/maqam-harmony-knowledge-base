import argparse
import sys
import tempfile
from pathlib import Path

from . import REPO, PlayError, build, video
from .score import require


def main() -> int:
    parser = argparse.ArgumentParser(prog="play.py", description="Played scores: notes are colored while they sound.")
    commands = parser.add_subparsers(dest="command", required=True)
    own = argparse.ArgumentParser(add_help=False)
    own.add_argument("--midi", type=Path, help="a performance; default: NAME.mid next to the score, if it exists")
    own.add_argument("--audio", type=Path, help="its sound; default: NAME.wav, .flac, .m4a, .mp3 or .ogg, if it exists")
    own.add_argument("--offset", type=float, metavar="SECONDS", help="how much later the audio is than the MIDI")
    own.add_argument("--synth", help="a program called as SYNTH IN.mid OUT.wav; default: $SCORE_SYNTH or the piano")

    it = commands.add_parser("build", parents=[own], help="write the folders for the web player")
    it.add_argument("scores", nargs="*", type=Path, metavar="NAME.ly", help="default: every score in the repository")
    it.add_argument("--out", type=Path, default=build.OUT)
    it.add_argument("--force", action="store_true", help="also if nothing changed")

    it = commands.add_parser("video", parents=[own], help="export an MP4")
    it.add_argument("score", type=Path, metavar="NAME.ly")
    it.add_argument("-o", "--output", type=Path, help="default: NAME.mp4 in the current folder")
    it.add_argument("--size", choices=video.SIZES, default="1080p")
    it.add_argument("--color-by", choices=["note", "staff"], default="note")

    it = commands.add_parser("check", parents=[own], help="only match a performance and print the report")
    it.add_argument("score", type=Path, metavar="NAME.ly")

    args = parser.parse_args()
    options = build.Options(args.midi, args.audio, args.offset, args.synth)
    try:
        require("lilypond", "ffmpeg")
        if args.command == "build":
            if len(args.scores) != 1 and (args.midi or args.audio or args.offset is not None):
                parser.error("--midi, --audio and --offset need exactly one score")
            scores = args.scores or sorted([*REPO.glob("theory/**/*.ly"), *REPO.glob("lilypond/demos/*.ly")])
            return 0 if build.build_all(scores, options, args.out, args.force) else 1
        if args.command == "video":
            require("rsvg-convert")
            target = args.output or Path(args.score.stem + ".mp4")
            print(video.export(args.score, target, options, args.size, args.color_by == "staff"))
        else:
            with tempfile.TemporaryDirectory() as work:
                print(build.prepare(args.score, options, Path(work)).report or "no performance next to the score")
    except PlayError as error:
        print(f"{getattr(args, 'score', '')}: {error}".lstrip(": "), file=sys.stderr)
        return 1
    return 0
