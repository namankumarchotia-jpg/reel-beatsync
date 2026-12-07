"""Make a test WAV: a short tone burst on every beat at a given BPM.

Usage:
    python generate_click_track.py --bpm 140 --seconds 8 --out click.wav
"""
import argparse
import struct
import wave

import numpy as np

SR = 22050


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bpm", type=float, default=120)
    p.add_argument("--seconds", type=float, default=8)
    p.add_argument("--freq", type=float, default=880)
    p.add_argument("--out", default="click.wav")
    args = p.parse_args()

    period = 60.0 / args.bpm
    n = int(SR * args.seconds)
    samples = np.zeros(n, dtype=np.float32)
    burst = int(SR * 0.05)
    t = np.arange(burst) / SR
    tone = (np.sin(2 * np.pi * args.freq * t)
            * np.linspace(1, 0.1, burst)).astype(np.float32)
    beat = 0.0
    while beat < args.seconds:
        start = int(beat * SR)
        samples[start:start + burst] += tone
        beat += period
    pcm = np.clip(samples, -1, 1)
    with wave.open(args.out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack("<%dh" % len(pcm), *(pcm * 32767).astype(np.int16)))
    print("wrote %s (%.0f BPM, %.0fs)" % (args.out, args.bpm, args.seconds))


if __name__ == "__main__":
    main()
