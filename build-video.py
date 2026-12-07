#!/usr/bin/env python3
"""Build Astral Age Sprint video (60s vertical) from 8 generated frames.

- Each shot: 7.5s slow Ken Burns zoom/pan over one 1080x1920 frame,
  so every keyframe sample lands inside a shot that actually plays.
- Audio: original ambient synth-pad track synthesized in pure Python
  (layered sine chords + slow filter-ish swell + shimmer), written as WAV,
  then encoded to AAC. No borrowed music, no samples.
- Output: video.mp4 (1080x1920 H.264 + AAC, 60s) and keyframes.jpg
  via the exact RULES.txt recipe.
"""
import math
import os
import struct
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(HERE, "frames_raw")
WORK = os.path.join(HERE, ".build")
os.makedirs(WORK, exist_ok=True)

# Shot order: (source webp, zoom direction, pan)
# zoom: "in" or "out"; pan: "up"/"down"/"left"/"right"/"none"
SHOTS = [
    ("media-generation-astral-shot1-0-6042dc49-776f-4720-b352-dcb6f59f43f2.webp", "in", "up"),
    ("media-generation-astral-shot2b-0-89b851f8-bb5d-4acd-9503-cfbebbb9ad1f.webp", "out", "left"),
    ("media-generation-astral-shot3-0-2e932d68-25bf-4a7d-8117-f5bd277af611.webp", "in", "down"),
    ("media-generation-astral-shot4-0-7b1d17b4-c06e-4cea-9756-8ddffb05fafa.webp", "out", "right"),
    ("media-generation-astral-shot5b-0-c74731d2-9f9b-4687-9db3-4857c52e34e8.webp", "in", "left"),
    ("media-generation-astral-shot6-0-1996c682-86bd-4ce9-a7b2-155b9ed0ab96.webp", "out", "up"),
    ("media-generation-astral-shot7-0-ac607a35-5051-4afa-8b49-cd58bc62e83e.webp", "in", "right"),
    ("media-generation-astral-shot8-0-e185ead7-9dc2-432d-ba0a-f8d711b6b91b.webp", "out", "down"),
]
SHOT_DUR = 7.5
FPS = 30
W, H = 1080, 1920

DESCRIPTIONS = [
    "1. Opening: hooded traveller on chrome cliff under ringed planet, gold sigil in palm.",
    "2. Traveller walks through glowing crystal monolith forest.",
    "3. Close-up: hands cupping a swirling starlight orb, golden sigil rings.",
    "4. Bridge of golden light over a violet nebula sea.",
    "5. Floating chrome pyramid temple with orbiting golden rune rings.",
    "6. Traveller meets the luminous constellation star-whale.",
    "7. Staircase of light rising to the radiant star gate.",
    "8. Finale: traveller remembered, holding the sigil at a new star's dawn.",
]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True, **kw)


def build_shot(idx, src, zoom, pan):
    """Render one 7.5s segment with a slow zoompan move."""
    out = os.path.join(WORK, f"seg-{idx}.mp4")
    frames = int(SHOT_DUR * FPS)
    if zoom == "in":
        zexpr = f"1+0.12*on/{frames}"
    else:
        zexpr = f"1.12-0.12*on/{frames}"
    # pan offsets: move the crop window slowly across the frame
    if pan == "up":
        xexpr, yexpr = "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*on/{frames}"
    elif pan == "down":
        xexpr, yexpr = "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*(1-on/{frames})"
    elif pan == "left":
        xexpr, yexpr = f"(iw-iw/zoom)*on/{frames}", "ih/2-(ih/zoom/2)"
    elif pan == "right":
        xexpr, yexpr = f"(iw-iw/zoom)*(1-on/{frames})", "ih/2-(ih/zoom/2)"
    else:
        xexpr, yexpr = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    vf = (
        f"scale=2160:3840,"
        f"zoompan=z='{zexpr}':d=1:x='{xexpr}':y='{yexpr}':s={W}x{H}:fps={FPS},"
        f"format=yuv420p"
    )
    run([
        "ffmpeg", "-v", "error", "-y", "-framerate", "30", "-loop", "1", "-t", str(SHOT_DUR),
        "-i", os.path.join(FRAMES_DIR, src),
        "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium",
        "-an", out,
    ])
    return out


def synth_audio(path, seconds=60.0, sr=44100):
    """Original ambient pad: slow chord progression with detuned sines,
    gentle swell envelope, soft shimmer (high sine tremolo) and a slow
    low-frequency 'breathing' amplitude. Chords change every 15s:
    Am - F - C - G (frequencies in Hz)."""
    chords = [
        [110.00, 130.81, 164.81, 220.00, 261.63],   # Am
        [87.31, 130.81, 174.61, 220.00, 261.63],   # F
        [130.81, 164.81, 196.00, 261.63, 329.63],  # C
        [98.00, 146.83, 196.00, 246.94, 293.66],   # G
    ]
    n = int(seconds * sr)
    # simple one-pole lowpass state for a slow "filter sweep" feel
    lp = 0.0
    alpha = 0.002
    out = bytearray()
    # deterministic pseudo-random shimmer via a tiny LFSR-free hash
    def shimmer(t):
        return math.sin(2 * math.pi * 523.25 * t) * 0.5 + math.sin(2 * math.pi * 784.0 * t) * 0.3

    for i in range(n):
        t = i / sr
        chord = chords[min(int(t // 15), 3)]
        # crossfade between chords over 2s at boundaries
        pos = t % 15
        cur = chord
        nxt = chords[(min(int(t // 15), 3) + 1) % 4]
        w = 1.0
        if pos < 2.0:
            w = pos / 2.0
        # slow breathing swell (period ~20s) + fade in/out
        breathe = 0.75 + 0.25 * math.sin(2 * math.pi * t / 20.0)
        fade = min(1.0, t / 3.0) * min(1.0, (seconds - t) / 4.0)
        s = 0.0
        for k, f in enumerate(cur):
            det = 1.0 + (0.0015 if k % 2 else -0.0015)
            s += math.sin(2 * math.pi * f * det * t) * (0.16 if k < 3 else 0.08)
        if w < 1.0:
            for k, f in enumerate(nxt):
                det = 1.0 + (0.0015 if k % 2 else -0.0015)
                s += math.sin(2 * math.pi * f * det * t) * (0.16 if k < 3 else 0.08) * (1 - w)
            s *= 1.0  # keep level; crossfade is additive-soft, fine at low gain
        s += shimmer(t) * 0.015 * breathe
        # slow lowpass (sweep the cutoff gently with the breathing)
        lp += alpha * (s - lp)
        v = lp * breathe * fade * 0.9
        v = max(-1.0, min(1.0, v))
        out += struct.pack("<h", int(v * 32767))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(out))
    print("wrote", path, os.path.getsize(path), "bytes")


def main():
    segs = []
    for idx, (src, zoom, pan) in enumerate(SHOTS):
        segs.append(build_shot(idx, src, zoom, pan))
    # concat list
    lst = os.path.join(WORK, "concat.txt")
    with open(lst, "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    audio = os.path.join(WORK, "pad.wav")
    synth_audio(audio, 60.0)
    video = os.path.join(HERE, "video.mp4")
    run([
        "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
        "-i", lst, "-i", audio,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-crf", "20", "-preset", "medium",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-movflags", "+faststart", video,
    ])
    print("wrote", video, os.path.getsize(video), "bytes")

    # keyframes.jpg — EXACT recipe from RULES.txt
    os.chdir(HERE)
    import subprocess as sp
    d = sp.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", "video.mp4"], text=True).strip()
    print("duration:", d)
    dur = float(d)
    for i in range(8):
        t = (i + 0.5) * dur / 8
        run([
            "ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", "video.mp4",
            "-frames:v", "1",
            "-vf", "scale=248:441:force_original_aspect_ratio=decrease,"
                   "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
            f"still-{i}.png",
        ])
    run([
        "ffmpeg", "-v", "error", "-y", "-i", "still-%d.png",
        "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1",
        "-q:v", "3", "keyframes.jpg",
    ])
    print("keyframes.jpg:", os.path.getsize(os.path.join(HERE, "keyframes.jpg")), "bytes")


if __name__ == "__main__":
    main()
