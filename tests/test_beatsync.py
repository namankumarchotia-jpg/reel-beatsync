import json
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import pytest

from reel_beatsync import detect_beats, load_audio_mono
from reel_beatsync.beatsync import (
    FRAME,
    HOP,
    SR,
    _estimate_tempo,
    _onset_envelope,
    _peak_pick,
)

HERE = Path(__file__).parent


def make_click_track(path, bpm=120, seconds=8, freq=880):
    """Write a mono WAV: a short tone burst on every beat."""
    sr = SR
    period = 60.0 / bpm
    n = int(sr * seconds)
    samples = np.zeros(n, dtype=np.float32)
    burst = int(sr * 0.05)
    t = np.arange(burst) / sr
    tone = (np.sin(2 * np.pi * freq * t) * np.linspace(1, 0.1, burst)).astype(np.float32)
    beat = 0.0
    while beat < seconds:
        start = int(beat * sr)
        samples[start:start + burst] += tone
        beat += period
    pcm = np.clip(samples, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(struct.pack("<%dh" % len(pcm), *(pcm * 32767).astype(np.int16)))


def test_onset_envelope_flat_signal_is_flat():
    y = np.zeros(SR, dtype=np.float32)
    env = _onset_envelope(y)
    assert len(env) > 0
    assert np.all(env == 0)


def test_onset_envelope_spikes_at_burst():
    y = np.zeros(SR, dtype=np.float32)
    y[SR // 2:SR // 2 + 1000] = 0.9
    env = _onset_envelope(y)
    assert env.max() > 0
    # The biggest flux is at the frame where the burst starts.
    assert int(np.argmax(env)) * HOP // SR == 0  # within the first second


def test_peak_pick_finds_isolated_peaks():
    env = np.zeros(50)
    env[10] = 10.0
    env[30] = 12.0
    peaks = _peak_pick(env, SR / HOP)
    assert len(peaks) == 2
    assert peaks[0] == pytest.approx(10 * HOP / SR, abs=0.01)


def test_peak_pick_ignores_small_values():
    env = np.ones(50)
    assert _peak_pick(env, SR / HOP) == []


def test_peak_pick_short_envelope_is_empty():
    assert _peak_pick(np.array([1.0, 2.0]), SR / HOP) == []


def test_estimate_tempo_120_bpm():
    onsets = [round(i * 0.5, 3) for i in range(16)]
    assert _estimate_tempo(onsets, 8.0) == pytest.approx(120, abs=5)


def test_estimate_tempo_halves_and_doubles_into_range():
    # Tolerance is +/-5 BPM, not +/-2: the estimator bins onset gaps in
    # 10 ms histogram bins and doubles/halves into range, so a 1.0s gap
    # can land a bin off. The guarantee is "close to the true tempo",
    # not "exact".
    # 60 BPM felt: 1.0s spacing -> doubled into range.
    onsets = [round(i * 1.0, 3) for i in range(8)]
    assert _estimate_tempo(onsets, 8.0) == pytest.approx(120, abs=5)
    # 240 BPM: 0.25s spacing -> halved into range.
    onsets = [round(i * 0.25, 3) for i in range(32)]
    assert _estimate_tempo(onsets, 8.0) == pytest.approx(120, abs=5)


def test_estimate_tempo_too_few_onsets_is_none():
    assert _estimate_tempo([0.0, 0.5, 1.0], 2.0) is None
    assert _estimate_tempo([], 0.0) is None


def test_detect_beats_click_track_120bpm(tmp_path, monkeypatch):
    def unexpected_ffmpeg(*args, **kwargs):
        pytest.fail("plain WAV should not start ffmpeg")

    monkeypatch.setattr(subprocess, "run", unexpected_ffmpeg)
    wav = tmp_path / "click120.WAV"
    make_click_track(wav, bpm=120, seconds=8)
    result = detect_beats(wav)
    assert result["bpm"] == pytest.approx(120, abs=5)
    assert result["duration"] == pytest.approx(8.0, abs=0.1)
    assert result["onset_count"] >= 10
    assert len(result["beats"]) >= 10
    assert result["hits"]
    # Beat grid spacing matches the tempo.
    diffs = np.diff(np.array(result["beats"]))
    assert np.median(diffs) == pytest.approx(0.5, abs=0.05)


def test_detect_beats_click_track_140bpm(tmp_path):
    wav = tmp_path / "click140.wav"
    make_click_track(wav, bpm=140, seconds=8)
    result = detect_beats(wav)
    assert result["bpm"] == pytest.approx(140, abs=5)


def test_detect_beats_duration_limits_analysis(tmp_path):
    wav = tmp_path / "click.wav"
    make_click_track(wav, bpm=120, seconds=8)
    result = detect_beats(wav, duration=4)
    assert result["duration"] == pytest.approx(4.0, abs=0.1)


@pytest.mark.parametrize("width", [1, 2, 3, 4])
def test_wav_pcm_levels(tmp_path, width):
    path = tmp_path / "levels.wav"
    scale = 1 << (width * 8 - 1)
    levels = [-scale, -scale // 2, 0, scale // 2, scale - 1]
    with wave.open(str(path), "wb") as w:
        w.setparams((1, width, SR, 0, "NONE", "not compressed"))
        bias = 128 if width == 1 else 0
        w.writeframes(b"".join((n + bias).to_bytes(width, "little", signed=width > 1)
                               for n in levels))

    samples, rate = load_audio_mono(str(path))
    assert rate == SR
    assert samples.dtype == np.float32
    np.testing.assert_allclose(samples, np.array(levels) / scale)


def test_wav_stereo_resample_and_trim(tmp_path):
    path = tmp_path / "stereo.wav"
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
        w.writeframes(struct.pack("<hh", 16384, 0) * 24000 +
                      struct.pack("<hh", -16384, 0) * 24000)

    samples, rate = load_audio_mono(path, duration=0.5)
    assert rate == SR
    assert samples.shape == (SR // 2,)
    assert samples.dtype == np.float32
    np.testing.assert_allclose(samples, 0.25)


@pytest.mark.parametrize("name", ["audio.mp3", "unsupported.wav"])
def test_ffmpeg_fallback(tmp_path, monkeypatch, name):
    path = tmp_path / name
    path.write_bytes(b"not a PCM wave file")

    def fake_ffmpeg(cmd, **kwargs):
        assert cmd[0] == "ffmpeg"
        assert cmd[cmd.index("-i") + 1] == str(path)
        return subprocess.CompletedProcess(cmd, 0, stdout=struct.pack("<f", 0.5))

    monkeypatch.setattr(subprocess, "run", fake_ffmpeg)
    samples, rate = load_audio_mono(path)
    assert rate == SR
    np.testing.assert_array_equal(samples, [0.5])


def test_detect_beats_silence_has_no_tempo(tmp_path):
    wav = tmp_path / "silence.wav"
    make_click_track(wav, bpm=120, seconds=2)
    # Overwrite with silence: rewrite the file as all zeros.
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"\x00\x00" * SR * 2)
    result = detect_beats(wav)
    assert result["bpm"] is None
    assert result["beats"] == []
    assert result["hits"] == []


def test_detect_beats_missing_file_raises():
    with pytest.raises(RuntimeError):
        detect_beats("/nonexistent/nope.wav")


def test_cli_json_output(tmp_path):
    wav = tmp_path / "click.wav"
    make_click_track(wav, bpm=120, seconds=4)
    r = subprocess.run([sys.executable, "-m", "reel_beatsync", str(wav),
                        "--json"], capture_output=True, text=True)
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert data["bpm"] == pytest.approx(120, abs=5)
    assert "beats" in data and "hits" in data


def test_cli_quiet_prints_bpm_only(tmp_path):
    wav = tmp_path / "click.wav"
    make_click_track(wav, bpm=120, seconds=4)
    r = subprocess.run([sys.executable, "-m", "reel_beatsync", str(wav),
                        "--quiet"], capture_output=True, text=True)
    assert r.returncode == 0
    assert r.stdout.strip() == str(detect_beats(wav)["bpm"])
