"""beatsync — lightweight beat/onset detector (numpy spectral flux).
Deliberately no librosa: it pulls numba and is heavy for a small tool.
Method: decode mono 22050 Hz via ffmpeg, STFT with numpy (Hann window,
2048 frame, 512 hop), spectral flux onset envelope, peak-pick onsets,
estimate tempo from onset autocorrelation, snap a beat grid to the
strongest onsets. Cut 1-2 frames BEFORE the beat — feels tighter.
Phonk is typically 130-150 BPM (often felt half-time): the tempo is
sanity-checked and halved/doubled into 90-180 BPM.

Needs ffmpeg on PATH to decode audio. numpy is the only Python
dependency.
"""
import math
import subprocess
from pathlib import Path

import numpy as np

SR = 22050
FRAME = 2048
HOP = 512


def _decode_mono(path, duration=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1",
           "-ar", str(SR), "-f", "f32le", "-"]
    if duration:
        cmd = ["ffmpeg", "-v", "error", "-t", str(duration), "-i",
               str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=300)
    except FileNotFoundError as exc:
        raise RuntimeError("ffmpeg not found on PATH. Install FFmpeg or add its "
                           "directory to PATH.") from exc
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("could not decode audio for beat detection: "
                           + (r.stderr.decode() or "")[-300:])
    return np.frombuffer(r.stdout, dtype=np.float32)


def _onset_envelope(y):
    window = np.hanning(FRAME)
    n_frames = 1 + max(0, (len(y) - FRAME) // HOP)
    prev = None
    flux = np.zeros(n_frames)
    for i in range(n_frames):
        frame = y[i * HOP:i * HOP + FRAME] * window
        if len(frame) < FRAME:
            frame = np.pad(frame, (0, FRAME - len(frame)))
        mag = np.abs(np.fft.rfft(frame))
        if prev is not None:
            flux[i] = np.sum(np.maximum(0, mag - prev))
        prev = mag
    return flux


def _peak_pick(env, sr_hop):
    """Onsets: local maxima above a moving median + MAD threshold."""
    if len(env) < 5:
        return []
    med = np.median(env)
    mad = np.median(np.abs(env - med)) or 1.0
    thresh = med + 3.0 * mad
    peaks = []
    for i in range(1, len(env) - 1):
        if env[i] > thresh and env[i] >= env[i - 1] and env[i] >= env[i + 1]:
            # Enforce min 80 ms between onsets.
            if peaks and (i - peaks[-1]) * HOP / SR < 0.08:
                if env[i] > env[peaks[-1]]:
                    peaks[-1] = i
                continue
            peaks.append(i)
    return [p * HOP / SR for p in peaks]


def _estimate_tempo(onsets, duration):
    """Tempo from onset-interval histogram, sanity-checked to 90-180 BPM."""
    if len(onsets) < 4:
        return None
    diffs = np.diff(np.array(onsets))
    diffs = diffs[(diffs > 0.2) & (diffs < 1.2)]
    if len(diffs) < 3:
        return None
    # Histogram over 0.2-1.2s in 10 ms bins; best bin -> period.
    hist, edges = np.histogram(diffs, bins=np.arange(0.2, 1.21, 0.01))
    period = float(edges[np.argmax(hist)] + 0.005)
    bpm = 60.0 / period
    while bpm < 90:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    return round(bpm, 1)


def detect_beats(audio_path, duration=None):
    """Returns {bpm, beats, hits, downbeats, onset_count, duration}.
    beats: beat-grid times; hits: strong onsets (kick/snare/drops) for
    flashes/zoom punches; downbeats: every 4th beat from the first
    strong onset. All times in seconds, cut-ready (1-2 frames early)."""
    y = _decode_mono(audio_path, duration)
    dur = len(y) / SR
    env = _onset_envelope(y)
    onsets = _peak_pick(env, SR / HOP)
    bpm = _estimate_tempo(onsets, dur)
    # Strong hits: onsets in the top third of envelope strength.
    if onsets and len(env):
        vals = [env[min(len(env) - 1, int(t * SR / HOP))] for t in onsets]
        cut = np.percentile(vals, 66) if vals else 0
        hits = [t for t, v in zip(onsets, vals) if v >= cut]
    else:
        hits = []
    if bpm:
        period = 60.0 / bpm
        anchor = hits[0] if hits else (onsets[0] if onsets else 0.0)
        beats = []
        t = anchor
        while t < dur:
            beats.append(round(t, 3))
            t += period
        # Back-fill beats before the anchor so the grid covers the start.
        t = anchor - period
        while t >= 0:
            beats.insert(0, round(t, 3))
            t -= period
        downbeats = beats[::4]
    else:
        beats, downbeats = [], []
    # Cut 1-2 frames early (~0.05s at 30fps) so the cut lands on the beat.
    early = 0.05
    beats = [round(max(0.0, b - early), 3) for b in beats]
    hits = [round(max(0.0, h - early), 3) for h in hits]
    return {"bpm": bpm, "beats": beats, "hits": hits,
            "downbeats": downbeats, "onset_count": len(onsets),
            "duration": round(dur, 2)}


def load_audio_mono(path, duration=None):
    """Decode an audio file to mono float32 samples at 22050 Hz.
    Returns (samples, sample_rate). Needs ffmpeg on PATH."""
    return _decode_mono(path, duration), SR


__all__ = [
    "FRAME",
    "HOP",
    "SR",
    "detect_beats",
    "load_audio_mono",
]
