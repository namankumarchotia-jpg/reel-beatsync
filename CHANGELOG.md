# Changelog — reel-beatsync

All notable changes to this project are documented here. Dates are in
UTC as recorded in the commit history on `main`.

## [0.1.0] — 2026-12-07

First release.

### Added

- Lightweight beat/onset detection for short-form video: decode audio
  with ffmpeg, find onsets with a numpy spectral-flux envelope,
  estimate tempo, and snap a beat grid to the strongest onsets.
  `detect_beats` returns BPM, beat times, strong hits (kicks, snares,
  drops), and downbeats. Cut times are 1–2 frames early so a cut lands
  on the beat.
- Deliberately no librosa: one Python dependency (numpy); ffmpeg must
  be on PATH.
- CLI `reel-beatsync`.
- Example `examples/generate_click_track.py`.
- Tests: `tests/test_beatsync.py`.
- GitHub Actions CI workflow running the tests, with ffmpeg installed
  in CI so audio decoding works there.
- Documentation: README, CONTRIBUTING, CODE_OF_CONDUCT,
  GOOD_FIRST_ISSUES, bug-report and feature-request issue templates,
  MIT LICENSE.
