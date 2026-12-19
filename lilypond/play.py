#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.60.1", "mido==1.3.3", "numpy==2.3.5"]
# ///
"""Played scores: sheet music whose notes are colored while they sound. See lilypond/README.md."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from scoreplay.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
