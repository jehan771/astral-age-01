# Astral Age Sprint — One Minute of Star Magic

[![Astral Age Sprint](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/jehan771/astral-age-01/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/jehan771/astral-age-01/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

## About

**Astral Age** is a 60-second vertical pilot for an 80s New Age space-magic
fantasy series. A hooded traveller crosses a violet nebula world — crystal
forests, a bridge of golden light, a floating chrome temple, a constellation
star-whale — and is remembered in the final shot, holding the golden sigil
beneath a new rising star.

Everything in the video is original: the eight frames were generated as
original art for this entry (no borrowed footage, art, music, logos or
characters, no real people), and the ambient synth-pad soundtrack was
synthesized from scratch in `build-video.py` (layered sine chords, no
samples). Each of the eight shots plays for ~7.5 seconds with a slow
Ken Burns zoom/pan, so every still in `keyframes.jpg` is a real frame of a
shot that plays.

## Files

- `video.mp4` — the 60s vertical (1080x1920) pilot, H.264 + AAC.
- `keyframes.jpg` — the 8-still sheet (1004x886), made from `video.mp4`
  with the exact recipe in the competition rules.
- `build-video.py` — the program that made the video (frames, motion,
  synthesized audio, keyframes sheet) plus a shot manifest in the source.
- `main.ts` — the entry program: copies `keyframes.jpg` to
  `/output/entry.png` and prints the path.
- `frames/` — shot manifest describing each of the 8 shots (the raw
  generated frame files themselves are not committed).

## How to rebuild

```sh
python3 build-video.py
```

Requires `ffmpeg`/`ffprobe` (8.x) and Python 3. The generated frames live
in `frames_raw/` on the build machine and are not part of this repository.
