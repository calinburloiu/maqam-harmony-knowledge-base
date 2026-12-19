# Score widget: a player for web pages

**Status:** design, not built. Researched on 19 December 2026. Needs the [shared core](score-core.md), which makes its
data.

The widget shows a score with a play button and a slider. Notes are colored while they sound, and a click on a note
moves the slider to it. A page can hold several, each with its own data.

**Conclusion:** it is feasible, and simpler than the video. A throwaway prototype of about 70 lines of JavaScript, with
no libraries, did all of this in Chrome with two different Sagittal scores on one page.

## Use

```html
<script type="module" src="score-player.js"></script>

<score-player src="ussak.play/score.json"></score-player>
<score-player src="hicaz.play/score.json"></score-player>
```

The script is loaded once. Each `<score-player>` loads its own `score.json`, and through it the SVG and the audio. Paths
in `score.json` are relative to that file, so a folder can be moved as a whole.

Anything inside the tag shows when the script does not run, for example an image of the score and a plain audio player.

This needs a web page. Markdown on GitHub does not run scripts, so the notes there keep their plain SVGs.

## Behavior

| Action                    | Result                                                                                |
| ------------------------- | ------------------------------------------------------------------------------------- |
| Play button               | Plays or pauses. Starting one widget pauses any other on the page.                    |
| Slider                    | Moves the audio and colors the notes at that place, also while paused                 |
| Click on a note           | Moves to the start of that note. If it was playing, it plays on, or else stays paused. |
| Click on a tied note      | Moves to the start of the first one, since they are one sound                         |
| Click on an unplayed note | Moves to its estimated time. The note stays black.                                    |
| Click next to a note      | Takes the nearest note head within 24 pixels, because heads are small on a phone      |

Long scores scroll inside the widget if the page sets a maximum height, and scroll by themselves to keep the sounding
notes in view. They stop doing so when the reader scrolls, until the next play or click.

The widget works with the keyboard: the button and the slider are ordinary HTML controls with labels. The score is an
image for screen readers, with the title as its description.

## How it works

- **A custom element with a shadow root.** This is what makes several widgets safe on one page: styles and IDs inside
  one cannot touch the page or another widget.
- **The SVG is placed inside the page**, not shown as an image, so that its notes can be colored and clicked.
- **The audio is the clock.** While it plays, each animation frame reads `audio.currentTime`, finds the notes that sound
  then, and changes only those that differ from the frame before. No timers, so nothing drifts.
- **Colors are CSS.** A sounding note gets a class, and LilyPond's shapes take the text color. A page can change
  `--playing` for the color and `--score-height` for the maximum height.
- **Light loading.** Only the audio's length is loaded at first, and the rest on play. With many widgets on a page, each
  loads its data when it comes near the screen.
- **Errors show in the widget**, for example when a file is missing, and do not stop other widgets.

## Traps

- **The web server must support range requests**, or seeking fails: in a test without them, a seek to 3 seconds went
  back to 0. `python3 -m http.server` does not support them, so it is no good for trying the widget.
- **Opening the page as a file does not work**, because browsers do not let such a page load other files. Use a local
  server.
- **After a seek, the audio can be a hair before the note.** Treat the clock as 5 ms later than it says, or the clicked
  note stays black.
- **Browsers slow down animation in background tabs.** The sound goes on, and the colors are right again when the tab
  returns. But automatic tests need each page in its own window.
- **If the data is on another website**, that site must allow it (CORS).

## Files

`lilypond/score-player.js`, with no libraries and no build step. The data folder is described in
[the core](score-core.md#input-and-output). The prototype's data, without audio, was 14 to 20 KB for each score.

## Build plan

1. **Player:** load, play, slider, colors, click on notes. *Done when* automatic tests in a browser, with two widgets on
   one page, show that a click on every note head goes to the right time and colors the right note, and that playing
   colors each note within 50 ms.
2. **Long scores:** following the music, loading on approach, errors.
3. **Browsers:** check Safari on a Mac and an iPhone, Firefox, and Chrome on Android by hand.

## Open questions

Each has a default, so nothing waits for it:

- Where is the web page hosted, and is it made with a site generator? Default: any static host with range requests.
- Should a click also start playing? Default: no, it only moves the slider.
- Dark pages? Default: the score is always black on white.
- Playing at a slower speed, or repeating a passage, would help with practice. Default: not in the first version.

## What was tested

In Chrome, with two widgets on one page. Their data came from a test script, not from a real performance.

| Claim | Evidence |
| --- | --- |
| A click on a note moves to it | 32 of 32 note heads went to the right time and colored the right note, ties and an unplayed note included |
| Colors follow the sound | All 11 notes of a piece were colored 11 to 29 ms after their start |
| Widgets are independent | Each kept its own position and colors, and starting the second paused the first |
| It fits a phone | At 390 pixels wide, the score and the controls were complete and readable |

Not tested: other browsers, real phones, long scores, scrolling, the keyboard, and the light loading for many widgets.
