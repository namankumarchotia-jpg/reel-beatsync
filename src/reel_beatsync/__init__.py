"""reel-beatsync — lightweight beat/onset detection for short-form video.

Decodes audio with ffmpeg, finds onsets with a numpy spectral-flux
envelope, estimates tempo (sanity-checked to 90-180 BPM), and snaps a
beat grid to the strongest onsets — cut-ready, 1-2 frames early so a
cut lands on the beat. One Python dependency (numpy); ffmpeg must be
on PATH. No network, no API keys.
"""

from .beatsync import FRAME, HOP, SR, detect_beats, load_audio_mono

__all__ = ["FRAME", "HOP", "SR", "detect_beats", "load_audio_mono"]

__version__ = "0.1.0"
