# Astral Age — One Minute of Star Magic

A 60-second vertical pilot for an 80s New Age space magic fantasy series.
An original hooded traveller encounters a chrome monolith, crosses a crystal
field, awakens a sigil, enters a star temple, follows a light bridge, discovers
a crystal crown, and releases stardust before returning to the glowing monolith.

The eight original generated frames and original synthesised soundtrack are
turned into the video by the program in this repository. Each frame plays for
7.5 seconds with a slow zoom. Layered sine pads and a gentle pentatonic arpeggio
are synthesised from scratch with Python's standard library, without samples
or borrowed audio. There are no text overlays or watermarks.

[Watch or download video.mp4](video.mp4) · [View the contact sheet](keyframes.jpg)

## Run it

Use Python 3.13 and ffmpeg/ffprobe (with libx264 and AAC); no Python packages
are needed. Run from this repository's root:

```sh
python3 build_video.py
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 0 1 2 3 4 5 6 7; do T=$(awk -v i=$i -v d="$D" 'BEGIN { printf "%.3f", (i + 0.5) * d / 8 }'); ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png; done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
```

The video is 1080×1920, 30 fps, H.264/yuv420p with 128k AAC stereo audio.
The builder uses temporary binary media outside the repository and cleans it
up automatically. Delete the temporary `still-*.png` images after making the
sheet. The required sheet is 1004×886 and must be at most 1,048,576 bytes;
if it exceeds that limit, repeat the final command with `-q:v 8`.

`python3 main.py` copies the committed JPEG sheet to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`) and prints the
path. The `.png` output name is required by the harness; its contents are JPEG.
The sandbox entrypoint uses only the standard library and needs no ffmpeg.

## Competition

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/cffilham-jpg/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/cffilham-jpg/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

MIT licensed; see [LICENSE](LICENSE).
