"""Build the original Astral Age pilot using Python's standard library and ffmpeg."""

import array
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import wave


ROOT = Path(__file__).resolve().parent
FFMPEG = "/usr/bin/ffmpeg"
DURATION = 60
FPS = 30
SHOT_SECONDS = 7.5
SAMPLE_RATE = 44100
TAU = 2 * math.pi


def soundtrack(path):
    """Synthesize stereo pads and a bell-like original pentatonic sequence."""
    pads = (110.0, 164.813778, 220.0, 277.182631, 329.627557)
    # A major pentatonic, arranged as a rising and returning constellation.
    notes = (440.0, 554.365262, 659.255114, 739.988845,
             880.0, 659.255114, 554.365262, 493.883301)
    with wave.open(str(path), "wb") as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        for second in range(DURATION):
            samples = array.array("h")
            for offset in range(SAMPLE_RATE):
                t = second + offset / SAMPLE_RATE
                fade = min(1.0, t / 3.0, (DURATION - t) / 4.0)
                left = right = 0.0
                for index, frequency in enumerate(pads):
                    lfo = 0.72 + 0.28 * math.sin(TAU * t / (13 + index * 3) + index)
                    tone = 0.067 * lfo * math.sin(TAU * frequency * t)
                    shimmer = 0.012 * lfo * math.sin(TAU * frequency * 2 * t)
                    pan = 0.2 + index * 0.15
                    left += (tone + shimmer) * (1 - pan)
                    right += (tone + shimmer) * pan
                # Overlap the previous bell's decay with each new 1.25s note.
                step = int(t / 1.25)
                for previous in range(3):
                    event = step - previous
                    age = t - event * 1.25
                    if event >= 0:
                        frequency = notes[event % len(notes)]
                        envelope = (1 - math.exp(-age * 18)) * math.exp(-age * 1.6)
                        bell = 0.085 * envelope * (
                            math.sin(TAU * frequency * age)
                            + 0.18 * math.sin(TAU * frequency * 2 * age)
                        )
                        pan = 0.3 if event % 2 else 0.7
                        left += bell * (1 - pan)
                        right += bell * pan
                samples.extend((round(left * fade * 32767), round(right * fade * 32767)))
            if sys.byteorder != "little":
                samples.byteswap()
            output.writeframes(samples.tobytes())


def run(arguments):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "warning", "-y", *arguments],
                   check=True)


def main():
    sources = [ROOT / "assets" / f"shot-{i}.webp" for i in range(1, 9)]
    for source in sources:
        if not source.is_file():
            raise FileNotFoundError(source)
    destination = ROOT / "video.mp4"
    with tempfile.TemporaryDirectory(prefix="astral-age-") as scratch:
        work = Path(scratch)
        audio = work / "original-score.wav"
        print("Synthesizing original ambient score...", flush=True)
        soundtrack(audio)
        segments = []
        for index, source in enumerate(sources):
            segment = work / f"shot-{index + 1}.ts"
            filters = [
                "scale=2160:3840:flags=lanczos",
                "zoompan=z='1+0.08*on/224':x='iw/2-iw/zoom/2':"
                "y='ih/2-ih/zoom/2':d=225:s=1080x1920:fps=30",
                "setsar=1",
            ]
            if index == 0:
                filters.append("fade=t=in:st=0:d=0.75")
            if index == 7:
                filters.append("fade=t=out:st=6.75:d=0.75")
            print(f"Rendering shot {index + 1}/8...", flush=True)
            run(["-i", str(source), "-vf", ",".join(filters),
                 "-frames:v", str(round(SHOT_SECONDS * FPS)), "-an",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                 "-threads", "2", "-pix_fmt", "yuv420p", "-r", str(FPS),
                 "-map_metadata", "-1", "-f", "mpegts", str(segment)])
            segments.append(segment)
        print("Muxing video and original soundtrack...", flush=True)
        run(["-i", "concat:" + "|".join(map(str, segments)), "-i", str(audio),
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "128k", "-t", str(DURATION),
             "-map_metadata", "-1", "-movflags", "+faststart", str(destination)])
    metadata = json.loads(subprocess.check_output([
        "/usr/bin/ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(destination),
    ]))
    video = [stream for stream in metadata["streams"] if stream["codec_type"] == "video"]
    audio = [stream for stream in metadata["streams"] if stream["codec_type"] == "audio"]
    if not (len(video) == len(audio) == 1
            and video[0]["codec_name"] == "h264"
            and video[0]["width"] == 1080 and video[0]["height"] == 1920
            and video[0]["pix_fmt"] == "yuv420p"
            and video[0]["avg_frame_rate"] == "30/1"
            and audio[0]["codec_name"] == "aac"
            and 59 <= float(metadata["format"]["duration"]) <= 61
            and destination.stat().st_size <= 100 * 1024 * 1024):
        raise RuntimeError("Encoded video failed the required media limits")
    print(destination)
    print(f"Duration: {float(metadata['format']['duration']):.3f} seconds")
    print(f"Size: {destination.stat().st_size} bytes")


if __name__ == "__main__":
    main()
