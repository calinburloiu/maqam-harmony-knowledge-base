# Score video: an MP4 that colors notes as they play

**Status:** built on 19 December 2026, in `lilypond/scoreplay/video.py`. It needs the [shared core](score-core.md), which
gives it the pages and the timeline.

```
lilypond/play.py video NAME.ly -o NAME.mp4   [--size 4k] [--color-by staff]
```

## How it works

1. **Cut the piece** at every start and end in `score.json`. Between two cuts nothing changes, so each stretch needs one
   image.
2. **Draw** each image by setting `color` on the groups of the sounding notes, then converting it with `rsvg-convert`.
3. **Encode** the images, each with its duration, together with the audio.

Drawing one image per change, and not one per frame, is what makes it fast. The prototype's 7 seconds of video needed 11
images: 0.2 s to draw and 0.3 s to encode at 1920×1080.

The video has 60 frames per second, so a color change is at most 17 ms late. Audio runs on after the last note, so that
its reverb is not cut.

## Pages

The pages are LilyPond's own, on 16:9 paper of 240 × 135 mm. Larger paper made the notes too small. The music is centered,
and short scores are enlarged up to 1.5 times, all pages alike. A page shows until the first note of the next one starts.

Pages were chosen over a score that scrolls sideways because they keep whole phrases still, which suits harmony, and
need one image per change instead of one per frame. Scrolling can be added later as a second layout.

## Look

- Sounding notes in one strong color, `#d1123f`. Everything else black on white.
- Option `--color-by staff`, to tell melody from harmony.
- Chord symbols stay black in the first version.

## Output

The videos are for web pages and for use inside longer YouTube videos. On a web page, the
[widget](score-widget.md) is usually the better choice. One MP4 serves both: H.264 with AAC sound, 60
constant frames per second, which video editors need, and the index at the start of the file, so that it plays on a web
page while loading.

- **1920×1080** by default.
- **3840×2160** with `--size 4k`, for a YouTube video in 4K or for zooming in while editing. Notation is thin lines, so
  it gains from this.

Both were encoded from the prototype: 7 seconds of video took 0.7 s and 1.8 s, and made files of 0.2 and 0.3 MB.

Videos are large, and the audio comes from elsewhere, so neither goes in git.

## Alternatives considered

| Tool | Why not |
| --- | --- |
| [ly2video](https://github.com/aspiers/ly2video) | Closest match: LilyPond to a scrolling video, also with recorded audio. But its README describes a scrolling score, not colored notes, and warns that parts no longer work. Worth reading for its audio sync. GPL-3.0. |
| [MuseScore Studio](https://handbook.musescore.org/video/exporting-video) | Version 4.7 and later exports score videos, but the scores here are in LilyPond and would have to be entered again. |
| [Verovio](https://github.com/rism-digital/verovio) | Good tagged SVGs and a time map, but it reads MEI and MusicXML, not LilyPond, and support for mixed Sagittal was not confirmed. |
| Recording a browser | Works with the same SVGs, but adds a browser and gives no benefit over `rsvg-convert` for a video. |
| LilyPond's `event-listener.ly` | Lists notes with times and source positions, but does not link them to shapes in the SVG. The tags do both. |

Project states were checked on 19 December 2026. The tools were judged from their documentation, not run.

## What was tested

`lilypond/tests/test_build.py` finds every color change in a finished video within one frame of its time.

Not tested: turning pages in a video, and pieces longer than a few lines.
