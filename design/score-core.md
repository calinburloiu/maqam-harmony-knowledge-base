# Played scores: the shared core

**Status:** built on 19 December 2026, in `lilypond/scoreplay/`. To use it, see
[Writing played scores](../lilypond/README.md). This file explains why it works as it does.

Two features show sheet music whose notes are colored while they sound:

- [Score video](score-video.md): an MP4 for YouTube and web pages.
- [Score widget](score-widget.md): a player inside a web page, with a play button, a slider and clickable notes.

Both need to know which shape is which note, and when it sounds. This core works that out once and writes it to a folder
that both features read.

The hard part is matching a live performance to the written notes, by piano key alone. On simulated performances it
judges about 99% of the played notes correctly. **It has not been tried on a real recording yet.**

## Input and output

| Input     | Requirement                                                                              |
| --------- | ---------------------------------------------------------------------------------------- |
| `NAME.ly` | A score in this repository's style, in any notation. It can hold several `\score` blocks. |
| MIDI file | Optional: a live performance, in MPE or MTS, with all hands in one stream                |
| Audio     | Optional: a rendition of that MIDI, with the same timing up to a fixed offset            |

What is missing is made, so that every score plays:

| Given          | Timing                                       | Sound                        |
| -------------- | -------------------------------------------- | ---------------------------- |
| only the score | the score's, which the tags give exactly     | synthesized from a new MIDI  |
| MIDI and audio | the MIDI's, [matched](#matching) to the score | the audio                    |
| MIDI           | the MIDI's, matched                          | synthesized from that MIDI   |
| audio          | the score's: it was made from the MIDI here  | the audio                    |

The output is a folder, `NAME.play/`, under `_scores/`, which git ignores:

| File         | What it is                                                  |
| ------------ | ----------------------------------------------------------- |
| `score.json` | The timeline: when each note sounds                         |
| `score.svg`  | The whole score as one tall page, cropped to the music      |
| `audio.m4a`  | The audio as AAC, for browsers                              |
| `score.mid`  | The MIDI, for example for a better synthesizer              |

Videos use the same steps, but draw 16:9 pages and do not need the folder.

```json
{
  "version": 1,
  "title": "Uşşak",
  "svg": "score.svg",
  "audio": "audio.m4a",
  "notes": [
    {"id": "n0", "start": 0.4, "end": 1.0, "staff": "0"},
    {"id": "n1", "start": 1.03, "end": null, "staff": "1"}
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

A score that cannot play yet, such as one with repeat signs, gets `"notes": []` and no audio. It is still shown.

Not a goal: a live recording that has no MIDI (see [Later](#later)).

## Steps

1. **Render** the score with LilyPond, as one tall page or as 16:9 pages, with the [tags below](#tags).
2. **Read the score** from the tags alone. Join tied heads into one *written note* with several heads.
3. **Get the timing**: from the score's tempo, or by reading the MIDI and [matching](#matching) it.
4. **Get the sound**: the given audio, with its offset, or a synthesized one.
5. **Clean the SVGs.** Replace the tags with `data-note`, and turn the accidentals into [shapes](#no-fonts-needed).
6. **Write** the folder or the video.

The tall page uses `page-breaking = #ly:one-page-breaking`, which fits the height to the music. It keeps the 190 mm lines
of `example.ily`, so that a player looks like the SVG in the note. A narrower page was tried for phones, but it moved
the last bar of eight-chord examples to a line of its own.

Point-and-click is off. Otherwise every note carries a link with the path of the score on the computer that rendered it.

A folder is built again only when the score, a file it includes, a recording or the tool has changed.

## Are today's SVGs annotated?

No. They hold only shapes: no IDs, classes or data that say which shape is which note. `lilypond/render.sh` uses
LilyPond's Cairo backend, because its SVGs need no fonts, and that backend ignores tags.

LilyPond's plain SVG backend (`--svg` without `-dbackend=cairo`) can tag any object through the `output-attributes`
property. So the core does its own render with that backend. The SVGs in the notes stay as they are.

## Tags

`lilypond/tags.ily` tags every note head, tie and accidental. Only the core includes it, before the score.

The result, for a B lowered by one step:

```xml
<g class="Accidental" data-score="0" data-staff="0" data-voice="1" data-onset="1" data-grace="0" data-length="1/2" data-step72="65">
```

- `data-onset` and `data-length` are fractions of a whole note. `data-step72` counts from middle C, so it is also exact
  for ordinary piano notes, at 6 steps to the semitone.
- `data-score` counts the scores of a file, since each starts again at onset 0. They play one after the other.
- `data-grace` is negative for grace notes, which have the onset of the note after them. They sound just before it.
- Staves without a name are numbered in the order in which they first sound.
- A tie across a line break is drawn in two pieces, whose ends are not notes. Their tags come from the unbroken original.
- Tempo changes and repeat signs are not shapes, so the include writes them to a separate file.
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

| Performance                                   | Played notes judged correctly | Written notes unmatched | Wrong pairs |
| --------------------------------------------- | ----------------------------- | ----------------------- | ----------- |
| Normal: 2% each of missed, wrong, extra notes | 99%                           | 3%                      | 1%          |
| Normal, 30% of microtones on the next key     | 99%                           | 3%                      | 1%          |
| Sloppy: 6% each of missed, wrong, extra notes | 96%                           | 9%                      | 4%          |
| MIDI of a different piece                     | always refused                |                         |             |

A wrong or extra note is judged correctly when it is matched to nothing. The simulation is in
`lilypond/tests/simulation.py`.

The simulation rests on assumptions about live playing, so a real performance can do worse. Two cases are not
supported: going back to repeat a passage that is written once, and long improvised passages that are not in the score.
If real performances match badly, try [Parangonar](https://github.com/sildater/parangonar), which aligns scores with
performed MIDI. It works with standard note numbers, which are the piano keys used here.

## Timing

- Audio made from the MIDI can start later than it, by a plug-in's delay or silence at the start. The first sound gives
  a rough offset, and comparing all note starts of the first minute near it makes it exact, to 20 ms in tests. A line
  `% play-offset: SECONDS` in the score, or `--offset`, overrides it.
- With a performance, all tempo changes come from the MIDI. Otherwise they come from `\tempo`, or 96 quarter notes a
  minute.
- A note is colored until its key is released. The sustain pedal is ignored, or whole bars would stay colored.
- Two notes that repeat at the same pitch need a visible gap between them: end the first 40 ms before the second starts.

Repeats are drawn once but played twice. Scores with repeat signs are shown without a player for now.
`\unfoldRepeats` in the score writes the repeat out, and then it plays.

## Sound

Scores without a recording are written as MIDI and synthesized.

- **MPE, because a chord needs different bends at once.** Each note goes to a channel with the right bend, and a channel
  is bent again only when it has been silent longest, so that no ringing note slides. MTS octave tuning was not chosen:
  it has one tuning for each pitch class and channel, in steps of a cent.
- **The bend range is 2 semitones**, set in the MIDI. MPE's default of 48 moves in steps of 0.6 cents, this one in 0.02.
- **The default synthesizer is FluidSynth** with a sampled piano. Every note was within 5 cents of its pitch when measured
  in the sound. It also follows MTS, for performances tuned that way.
- **FluidSynth keeps channel 10 for drums.** Without drums in the SoundFont its notes are silent, with only a warning.
  `piano.sh` makes it an ordinary channel.

## Shape of the tool

`lilypond/play.py`, run with `uv` so that its Python packages need no setup. It uses LilyPond, Ekmelily, `ffmpeg` and a
synthesizer, and `rsvg-convert` for videos.

```
lilypond/play.py build [NAME.ly…]        the folders for the website
lilypond/play.py video NAME.ly -o NAME.mp4
lilypond/play.py check NAME.ly           only match a performance and print the report
```

`lilypond/test.sh` runs the tests.

## Decisions and open questions

Answered by the user on 19 December 2026:

- Match by the note as it looks on the piano. The microtone format does not matter. It can be MPE or MTS (1-byte,
  non-real-time).
- The MIDI is played live, so the rhythm is not exact.
- Staves have no tracks or channels of their own.
- Videos go on web pages or into longer YouTube videos.
- The widget is a second feature on the same core. A page can hold several, each with its own data.
- The SVGs may use shapes instead of the font, and the font may also be included in the page.
- Recordings can replace the generated MIDI and audio later. They go next to the score, with its name.

Still needed: **one real performance**, as a MIDI file, its audio and its score, to try the matching on.

Still open, with a default so that nothing waits for it:

- Are there percussion or usul parts? Default: none. They have no key to match.
- Do performances repeat passages that are written once? Default: no.

## Later

- **Recordings without MIDI** need audio aligned with the score. [Sync Toolbox](https://github.com/groupmm/synctoolbox)
  does this with features for 12 pitch classes, so its accuracy on makam music is unknown.

## What was tested

Automatic tests cover tags, ties, graces, tempo, both layouts, pitch in the sound, offsets, matching, and a simulated
recording next to a score. They run on macOS and in GitHub Actions.

Not tested: a real performance, repeats, and pieces longer than a few lines, except in the simulation.

## References

- LilyPond 2.26, [SVG output](https://lilypond.org/doc/v2.26/Documentation/notation/svg-output), for
  `output-attributes`, and [ly2video](https://lilypond.org/doc/v2.26/Documentation/usage/ly2video).
- Müller, Meinard, Yigitcan Özer, Michael Krause, Thomas Prätzlich and Jonathan Driedger. 2021. "Sync Toolbox: A Python
  Package for Efficient, Robust, and Accurate Music Synchronization." *Journal of Open Source Software* 6(64).
  [doi:10.21105/joss.03434](https://doi.org/10.21105/joss.03434).
- [72-EDO in mixed Sagittal](../research/sagittal-72-edo.md) and [LilyPond in general](../research/lilypond.md), in this
  repository.
