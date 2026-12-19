"""Played scores: notes that are colored while they sound. See design/score-core.md."""

from pathlib import Path

LILYPOND_DIR = Path(__file__).resolve().parent.parent
REPO = LILYPOND_DIR.parent


class PlayError(Exception):
    """Something the user can fix. Shown without a traceback."""


class Unplayable(PlayError):
    """A valid score that cannot be played yet, such as one with repeat signs. It is still shown."""
