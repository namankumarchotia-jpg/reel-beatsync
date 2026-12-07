# reel-beatsync

Lightweight beat/onset detection for short-form video. Decode an
audio file with ffmpeg, find onsets with a numpy spectral-flux
envelope, estimate the tempo, and snap a beat grid to the strongest
onsets — cut-ready, 1–2 frames early so a cut lands on the beat.
Deliberately no librosa: it pulls numba and is heavy for a small
tool. One Python dependency (numpy); ffmpeg must be on PATH.
No network, no API keys.

## Install

Not on PyPI yet — install from GitHub:

```bash
pip install git+https://github.com/namankumarchotia-jpg/reel-beatsync.git
```

ffmpeg must be installed separately (`apt install ffmpeg` / `brew
install ffmpeg`).

## Example (10 lines)

```python
from reel_beatsync import detect_beats

result = detect_beats("song.mp3")
print(result["bpm"])        # about 140 for a 140 BPM track (an estimate, not exact)
print(result["beats"][:5])  # first cut times, about one beat apart
print(result["hits"][:5])   # strong onsets: kicks, snares, drops
print(result["downbeats"])  # every 4th beat
```

Or from the command line:

```bash
reel-beatsync song.mp3
reel-beatsync song.mp3 --duration 30 --json > beats.json
reel-beatsync song.mp3 --quiet   # just the BPM
```

## How it works

- Decode mono 22050 Hz via ffmpeg.
- STFT with numpy (Hann window, 2048 frame, 512 hop), spectral-flux
  onset envelope, peak-pick onsets above a median + MAD threshold.
- Tempo from an onset-interval histogram, sanity-checked and
  halved/doubled into 90–180 BPM (phonk is typically 130–150 BPM,
  often felt half-time).
- Beat grid anchored on the first strong onset, back-filled to the
  start; hits are onsets in the top third of envelope strength.
- All times are shifted ~0.05s early (1–2 frames at 30fps) so the
  cut lands on the beat.

## Who this is for

If you edit short-form video — Instagram Reels, TikToks, YouTube
Shorts — and you cut to music, you have done this by hand: scrubbing
through a track, tapping along to find the beat, writing down
timestamps. This package does that part for you. Give it a song and
it returns the tempo, a beat grid, and the strong hits, so your cuts
land on the beat instead of near it.

It is built for the way reels are actually edited. Phonk edits at
130–150 BPM, where the beat is often felt half-time; hype cuts that
need the drop, not just the tempo; quiet videos where the only
onsets are a voice and a door closing. Video editors use the beat
times as cut points in ffmpeg or their editor of choice, and use the
hits for flashes and zoom punches. Music sync like this is also the
piece a reel automation pipeline needs before it can place clips:
without a beat grid, every cut is a guess.

## What it does not do

- No transcription, no key detection, no source separation.
- No video rendering. It returns cut times; ffmpeg does the cutting.
- No network, no keys, no accounts.

## Test audio

`examples/generate_click_track.py` writes a WAV with a tone burst on
every beat at a given BPM — useful for testing without a real song.
Make a 120 BPM file and a 140 BPM file:

```bash
python examples/generate_click_track.py --bpm 120 --seconds 8 --out click120.wav
python examples/generate_click_track.py --bpm 140 --seconds 8 --out click140.wav
```

Then point the detector at them. The BPM is an estimate, not exact:
onset peaks land on 512-sample frames (~23 ms), so a click track comes
back within about 5 BPM of the rate you asked for:

```console
$ reel-beatsync click120.wav
bpm: 116.5
duration: 8.0s, onsets: 15
$ reel-beatsync click140.wav
bpm: 144.6
duration: 8.0s, onsets: 18
```

`tests/test_beatsync.py` runs the generator at both rates and asserts
`detect_beats` reports the right BPM for each file, so the commands
above cannot drift from what the tool actually does.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Good first issues are
labelled `good first issue`.

## Licence

MIT. See [LICENSE](LICENSE).
