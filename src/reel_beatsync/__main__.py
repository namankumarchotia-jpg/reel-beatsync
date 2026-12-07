"""Command line: reel-beatsync audio.mp3 [--duration 30] [--json]

Prints the BPM, beat-grid times, strong hits and downbeats.
``--json`` prints the full result dict instead.
"""

import argparse
import json
import sys
from pathlib import Path

from .beatsync import detect_beats


def main(argv=None):
    p = argparse.ArgumentParser(prog="reel-beatsync",
                                description=__doc__)
    p.add_argument("audio", type=Path, help="audio file (any ffmpeg-readable format)")
    p.add_argument("--duration", type=float, default=None,
                   help="only analyse the first N seconds")
    p.add_argument("--json", action="store_true",
                   help="print the full result as JSON")
    p.add_argument("--quiet", action="store_true",
                   help="only print the BPM")
    args = p.parse_args(argv)

    result = detect_beats(args.audio, duration=args.duration)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    if args.quiet:
        print(result["bpm"])
        return 0
    print("bpm: %s" % result["bpm"])
    print("duration: %ss, onsets: %d" % (result["duration"], result["onset_count"]))
    print("beats: %s" % ", ".join("%.2f" % b for b in result["beats"][:20]))
    print("hits: %s" % ", ".join("%.2f" % h for h in result["hits"][:20]))
    print("downbeats: %s" % ", ".join("%.2f" % d for d in result["downbeats"][:10]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
