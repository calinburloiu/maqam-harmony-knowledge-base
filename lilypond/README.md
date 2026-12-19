# Writing played scores

On the website, every score gets a player that colors the notes while they sound. GitHub shows the same files as plain
images or code. Nothing generated needs to be committed, except the SVGs that GitHub shows.

## In a note

**A score in its own file.** Write `NAME.ly` in a folder named after the note, render it with `lilypond/render.sh`, and
link the SVG as an image. It becomes a player because `NAME.ly` is next to it:

```markdown
![The D shape in its three positions](quartal-harmony/shapes.svg)
```

**A short score in the text.** A `lilypond score` block becomes a player too. `example.ily` is included for you,
unless the block has its own `\version`:

````markdown
```lilypond score
\score { \new Staff { a'4 bfui' csdi'' d'' } }
```
````

A plain `lilypond` block shows the code. GitHub shows both kinds as code, because it cannot draw the notes.

## Tempo

Without a `\tempo`, a score plays at 96 quarter notes a minute. To set another one without printing it:

```lilypond
\score { \new Staff { \tempo 4 = 60 \omit Score.MetronomeMark a'4 bfui' csdi'' d'' } }
```

Scores in one file play one after the other. A score with repeat signs is shown without a player for now. To
play it, put `\unfoldRepeats` before the music, which prints the repeated part twice.

## Sound

By default, the timing comes from the score, and the sound from a synthesizer. To use your own performance, put it next
to the score with the same name:

| Next to `NAME.ly`                       | Timing of the colors              | Sound                             |
| --------------------------------------- | --------------------------------- | --------------------------------- |
| nothing                                 | the score                         | synthesized                       |
| `NAME.mid` and `NAME.wav`               | your MIDI, matched to the score   | your audio                        |
| only `NAME.mid`                         | your MIDI, matched to the score   | your MIDI, synthesized            |
| only `NAME.wav`                         | the score                         | your audio                        |

- The audio can also be `.flac`, `.m4a`, `.mp3` or `.ogg`.
- The MIDI can be played freely, in MPE or MTS. Notes are matched by piano key. See what did not match with
  `lilypond/play.py check NAME.ly`.
- Use only audio when it was made from the MIDI that this tool writes, for example with a better synthesizer. That MIDI
  is in `_scores/`, in `score.mid` of the folder `NAME.play`.
- Audio that starts later than its MIDI is lined up by itself. If that goes wrong, write the delay in seconds in the
  score: `% play-offset: 0.25`.

Both files are binary, so think before committing them: [Recordings in git](#recordings-in-git).

**Another synthesizer** is any program that is called as `SYNTH IN.mid OUT.wav`. It must bend each channel separately
(MPE, with a bend range of 2 semitones, which the MIDI sets). Select it with `SCORE_SYNTH=path/to/program`. The default,
`lilypond/synths/piano.sh`, is FluidSynth with the CC0 SoundFont
[Upright Piano KW](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html); for another SoundFont, set
`SOUNDFONT`.

## Video

```
lilypond/play.py video NAME.ly -o NAME.mp4   [--size 4k] [--color-by staff]
```

It uses the same timing and sound as the player. Videos are ignored by git.

## Setup

```
brew install lilypond ffmpeg fluid-synth librsvg uv
lilypond/setup.sh
```

`setup.sh` downloads Ekmelily and the SoundFont, and tells you if the Bravura font is missing. Tests, with Chrome
installed for those of the player:

```
lilypond/test.sh
```

## Website

```
brew install ruby                                  # macOS has an old one
export PATH="/opt/homebrew/opt/ruby/bin:$PATH"
bundle install
bundle exec jekyll serve --livereload
```

`jekyll serve` also rebuilds a score when you save it. GitHub Actions builds and publishes the site on every push to
`main` (`.github/workflows/pages.yml`). GitHub's own Jekyll build cannot do it, because it runs no plugins of ours.

## Recordings in git

Nothing binary is committed now: MIDI, audio and video are built, and `_scores/` is ignored. Your own performances
cannot be built, so they need a place. Git LFS is the natural one: the repository stays small, and the website's
workflow already fetches LFS files. Before the first recording:

```
brew install git-lfs && git lfs install
git lfs track "*.mid" "*.wav" "*.flac" "*.m4a"
git add .gitattributes
```

FLAC is about half the size of WAV without any loss. LFS has monthly quotas for storage and downloads, and every
website build downloads the recordings.
