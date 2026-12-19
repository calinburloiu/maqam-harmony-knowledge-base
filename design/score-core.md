# Played scores: the shared core

**Status:** design, not built. Researched on 19 December 2026 with LilyPond 2.26.0 and Ekmelily `7538232`.

Two features show sheet music whose notes are colored while they sound:

- [Score video](score-video.md): an MP4 for YouTube and web pages.
- [Score widget](score-widget.md): a player inside a web page, with a play button, a slider and clickable notes.

Both need to know which shape is which note, and when it sounds. This core works that out once and writes it to a folder
that both features read.

**Conclusion:** it is feasible, for Sagittal too. Throwaway prototypes of both features worked on short microtonal
examples. The hard part is here in the core: matching a live performance to the written notes. A prototype did that on
simulated performances, by piano key alone, and found about 98% of the notes. Nothing has been tried on a real recording
yet.

## Input and output

| Input     | Requirement                                                                              |
| --------- | ---------------------------------------------------------------------------------------- |
| `NAME.ly` | A score in this repository's style, normally in Sagittal                                 |
| MIDI file | A live performance, in MPE or MTS, with all hands in one stream                          |
| Audio     | A high-quality rendition of that MIDI, so both have the same timing up to a fixed offset |

The output is a folder, `NAME.play/`:

| File                        | What it is                                                  | Used by |
| --------------------------- | ----------------------------------------------------------- | ------- |
| `score.json`                | The timeline: when each note sounds                         | Both    |
| `score.svg`                 | The whole score as one tall page, 150 mm wide               | Widget  |
| `audio.m4a`                 | The audio as AAC, for browsers                              | Widget  |
| `page-1.svg`, `page-2.svg`… | The score as 16:9 pages                                     | Video   |

```json
{
  "version": 1,
  "title": "Uşşak",
  "svg": "score.svg",
  "audio": "audio.m4a",
  "notes": [
    {"id": "n0", "start": 0.4, "end": 1.0},
    {"id": "n1", "start": 1.03, "end": null}
  ]
}
```

- Times are in seconds **of the audio**, with the offset already applied.
- In the SVGs, every note head, accidental and tie of a note has `data-note="n0"`. Tied heads are one note and share one
  ID.
- A written note that was not played has `"end": null`. It is never colored, and its `start` is estimated from its
  neighbors, so that a click on it still has a place to go.
- IDs come from the staff, voice, onset and pitch, not from the place on the page. So one timeline serves both layouts.
  This was tested: the same score had identical tags in both.

Not goals: making audio or MIDI, and recordings that have no MIDI (see [Later](#later)).

## Steps

1. **Render** the score twice with LilyPond, as 16:9 pages and as one tall page, with the [tags below](#tags).
2. **Read the score** from the tags alone. Join tied heads into one *written note* with several heads.
3. **Read the MIDI** into *played notes*: start, end and piano key. Tuning is ignored.
4. **Match** written notes to played notes. Report what does not match.
5. **Clean the SVGs.** Replace the tags with `data-note`, and turn the accidentals into [shapes](#no-fonts-needed).
6. **Write** `score.json`, with the offset applied, and convert the audio.

The tall page uses `page-breaking = #ly:one-page-breaking`, which fits the height to the music.

Both renders turn point-and-click off with `#(ly:set-option 'point-and-click #f)`. Otherwise every note carries a link
with the path of the score on the computer that rendered it.

## Are today's SVGs annotated?

No. They hold only shapes: no IDs, classes or data that say which shape is which note. `lilypond/render.sh` uses
LilyPond's Cairo backend, because its SVGs need no fonts, and that backend ignores tags.

LilyPond's plain SVG backend (`--svg` without `-dbackend=cairo`) can tag any object through the `output-attributes`
property. So the core does its own render with that backend. The SVGs in the notes stay as they are.

## Tags

This include was tested on a piano staff with two voices on one staff, a unison, a tied note and Sagittal accidentals.
It goes in `lilypond/tags.ily`, included only by the core.

```lilypond source
#(define (note-tags note)
  (let ((ev (event-cause note)))
   `((data-onset . ,(format #f "~a" (ly:moment-main (grob::when note))))
     (data-length . ,(format #f "~a" (ly:moment-main (ly:event-property ev 'length))))
     (data-step72 . ,(format #f "~a" (* 12 (ly:pitch-tones (ly:event-property ev 'pitch))))))))

#(define (Note_tag_engraver context)
  (let ((staff (ly:context-find context 'Staff)))
   (define (where)
    `((data-staff . ,(ly:context-id staff)) (data-voice . ,(ly:context-id context))))
   (make-engraver
    (acknowledgers
     ((note-head-interface engraver grob source)
      (ly:grob-set-property! grob 'output-attributes
       (let ((w (where)))
        ; a procedure, because the onset is not known yet
        (lambda (g) `((class . "NoteHead") ,@w ,@(note-tags g))))))
     ((tie-interface engraver grob source)
      (ly:grob-set-property! grob 'output-attributes
       (let ((w (where)))
        (lambda (g)
         (let ((l (ly:spanner-bound g LEFT)) (r (ly:spanner-bound g RIGHT)))
          `((class . "Tie") ,@w ,@(note-tags l)
            (data-to . ,(format #f "~a" (ly:moment-main (grob::when r))))))))))))))

\layout {
  \context { \Voice \consists #Note_tag_engraver }
  \context { \Score
    \override Accidental.output-attributes =
      #(lambda (g) (let ((note (ly:grob-parent g Y)))
         `((class . "Accidental")
           ,@(filter (lambda (a) (not (eq? (car a) 'class)))
                     (ly:grob-property note 'output-attributes))))) }
}
```

The result, for a B lowered by one step:

```xml
<g class="Accidental" data-staff="right" data-voice="a" data-onset="1" data-length="1/2" data-step72="65">
```

- `data-onset` and `data-length` are fractions of a whole note. `data-step72` counts from middle C, so it is also exact
  for ordinary piano notes, at 6 steps to the semitone.
- Staves and voices need names in the score (`\new Staff = "right"`), or the tag is empty. `\chordExample` in
  `lilypond/example.ily` must name its two staves.
- LilyPond draws glyphs in `currentColor`, so `style="color:#d1123f"` on the group colors everything in it.
- Stems, flags and dots have no tags, so they stay black.

## No fonts needed

LilyPond's plain SVGs hold note heads, clefs and rests as shapes, but Sagittal accidentals as text in the Bravura font.
The core replaces that text with the glyph's outline, read from the font with `fontTools`. Bravura is then needed only
for rendering, and never by a visitor's browser. This was tested.

Including Bravura in the web page is also allowed, since its license is the SIL Open Font License. The shapes are the
default because they leave one file less to load and nothing to go wrong.

Chord symbols and titles stay as text in an ordinary font.

## Sagittal and piano keys

Sagittal needs nothing special in the drawing: an accidental is one tagged group, arrow and flat together, and it colors
with its note. In a bar where a note repeats without its accidental, only the head is colored.

Nor does it in the matching. The MIDI is in MPE or MTS (1-byte, non-real-time), and in both the note number is the piano
key that was played. Tuning comes separately, as pitch bend or as a tuning message. So the tool compares keys only, and
skips bends and tuning messages. It also means that a note played a koma higher or lower than written still matches.

The key of a written note is the piano note nearest to it, which is the note without its arrows:

| Written                                | `data-step72` | Key                       |
| -------------------------------------- | ------------- | ------------------------- |
| B lowered by 1 or 2 steps              | 65, 64        | B                         |
| B flat raised by 1 or 2 steps          | 61, 62        | B flat                    |
| B half-flat: 3 steps, a quarter tone   | 63            | B or B flat, both count   |

In numbers, the key is 60 + `data-step72` / 6, rounded. A quarter tone lies exactly between two keys, and the player may
have tuned either one, so both are accepted.

## Matching

The performance is live and has no separate tracks for the staves, so all staves are matched together as one stream, in
two passes:

1. **Find the place.** Walk through the played notes in time order and decide which written onset each belongs to, with
   dynamic programming. A played note costs nothing if its key is in that onset, and about 1 if not. Skipping a written
   note costs 0.7. Pauses favor moving to the next onset, and notes less than 40 ms apart favor staying. This gives a
   time for every written onset, filling gaps from its neighbors.
2. **Pair the notes.** Pair each written note with the nearest free played note on its key, at most 0.4 s from the time
   found for its onset. The key next to it is also accepted, but counts as 0.15 s further away. This covers players who
   tune a neighboring key.

Two voices that share a note are one key on the piano, so that one played note colors both heads.

The report lists written notes that were not played, which stay black, and played notes that are not written, such as
ornaments and wrong notes, which color nothing. A missed note is normal in live playing, so the tool stops only when
more than 30% of the written notes are unmatched, which means a wrong score or a wrong MIDI file.

### Simulation

15 random pieces for each case, each of about 600 notes on two staves, with chords, microtones, repeated notes and
shared notes. The tempo drifts, hands are not together, some chords are rolled, and there are grace notes.

| Performance                                   | Played notes matched correctly | Written notes unmatched |
| --------------------------------------------- | ------------------------------ | ----------------------- |
| Normal: 2% each of missed, wrong, extra notes | 98%                            | 2 to 4%                 |
| Normal, 30% of microtones on the next key     | 96%                            | 2 to 5%                 |
| Sloppy: 6% each of missed, wrong, extra notes | 94%                            | 5 to 10%                |
| MIDI of a different piece                     | none is correct                | 64 to 79%               |

Matching took about 0.1 s a piece. About 1% of the pairs were wrong in normal playing and 4% in sloppy playing. "Matched
correctly" counts wrong keys as played notes, so it can never reach 100%.

The simulation rests on assumptions about live playing, so a real performance can do worse. Two cases are not
supported: going back to repeat a passage that is written once, and long improvised passages that are not in the score.
If real performances match badly, try [Parangonar](https://github.com/sildater/parangonar), which aligns scores with
performed MIDI. It works with standard note numbers, which are the piano keys used here.

## Timing

- Audio made from the MIDI can start later than it, by a plug-in's delay or silence at the start. The tool takes
  `--offset SECONDS`, and by default estimates it by comparing the first sounds in the audio with the first MIDI notes.
- All tempo changes come from the MIDI, so the score's tempo does not matter.
- A note is colored until its key is released. The sustain pedal is ignored, or whole bars would stay colored.
- Two notes that repeat at the same pitch need a visible gap between them: end the first 40 ms before the second starts.

Repeats are drawn once but played twice. The first version supports only scores without repeat signs, and fails with a
clear message when it finds one. `\unfoldRepeats` is the likely way to add them.

## Shape of the tool

One Python script, `lilypond/play.py`, run with `uv` so that its packages (`mido`, `fonttools`, and `numpy` for the
audio offset) need no setup. It uses LilyPond, Ekmelily and `ffmpeg`, and `rsvg-convert` for videos.

```
lilypond/play.py data  NAME.ly performance.mid audio.wav -o NAME.play    [--offset SECONDS] [--check]
lilypond/play.py video NAME.play audio.wav -o NAME.mp4                   [--size 4k] [--color-by staff]
```

`--check` only matches and prints the report. The widget needs no command: it reads the folder as it is.

## Build plan

1. **Tag, read and clean.** *Done when* the circles in `theory/quartal-harmony/` give the right notes, ties joined, in
   both layouts, and the SVGs use no music font.
2. **Read MIDI and match**, with `--check`. *Done when* the simulation above, rewritten as a test, gives similar
   numbers, and a real performance in MPE and one in MTS match with only explainable gaps.
3. **Write the folder**, with `--offset`, and later with offset detection.
4. **The [widget](score-widget.md#build-plan)**, then **the [video](score-video.md#build-plan)**. They do not depend on
   each other. The widget comes first because clicking notes and listening is also the quickest way to check the
   matching.

Step 2 carries the risk, so try it on a real file as early as possible.

## Decisions and open questions

Answered by the user on 19 December 2026:

- Match by the note as it looks on the piano. The microtone format does not matter. It can be MPE or MTS (1-byte,
  non-real-time).
- The MIDI is played live, so the rhythm is not exact.
- Staves have no tracks or channels of their own.
- Videos go on web pages or into longer YouTube videos.
- The widget is a second feature on the same core. A page can hold several, each with its own data.
- The SVGs may use shapes instead of the font, and the font may also be included in the page.

Still needed to start: **one real performance**, as a MIDI file, its audio and its score.

Still open, with a default so that nothing waits for it:

- Are there percussion or usul parts? Default: none. They have no key to match.
- Do performances repeat passages that are written once? Default: no.

## Later

- **Recordings without MIDI** need audio aligned with the score. [Sync Toolbox](https://github.com/groupmm/synctoolbox)
  does this with features for 12 pitch classes, so its accuracy on makam music is unknown.

## What was tested

| Claim | Evidence |
| --- | --- |
| Tags work for heads, ties and Sagittal accidentals | Plain SVG backend: all present. Cairo backend: none. |
| Staff and voice names tell a unison apart | Two voices on D5 gave two different tags |
| Both layouts name the notes alike | 23 of 23 tags were the same in one tall page and in two 16:9 pages |
| Accidentals work without the font | No Bravura text left in the SVG, and they look right in Chrome |
| Live playing can be matched by piano key | Simulated performances only, see [Simulation](#simulation) |
| Tied notes follow one MIDI note | 13 heads matched 9 played notes |

Not tested: a real MIDI file or recording, MTS files, offset detection, repeats, and pieces longer than a few bars,
except in the simulation.

## References

- LilyPond 2.26, [SVG output](https://lilypond.org/doc/v2.26/Documentation/notation/svg-output), for
  `output-attributes`, and [ly2video](https://lilypond.org/doc/v2.26/Documentation/usage/ly2video).
- Müller, Meinard, Yigitcan Özer, Michael Krause, Thomas Prätzlich and Jonathan Driedger. 2021. "Sync Toolbox: A Python
  Package for Efficient, Robust, and Accurate Music Synchronization." *Journal of Open Source Software* 6(64).
  [doi:10.21105/joss.03434](https://doi.org/10.21105/joss.03434).
- [72-EDO in mixed Sagittal](../research/sagittal-72-edo.md) and [LilyPond in general](../research/lilypond.md), in this
  repository.
