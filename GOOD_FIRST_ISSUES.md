# Seeded good-first-issues for reel-beatsync

These are real, small, scoped issues to file on GitHub once the repo
exists. File them one at a time (not all at once), label each
`good first issue`, and keep each one finishable in a single PR.
Do not file fake issues — each of these is a genuine gap in the
package as shipped in v0.1.0.

1. **Configurable tempo range** — the tempo is forced into 90–180 BPM.
   Add `--min-bpm` / `--max-bpm` options (defaults 90 / 180), with
   tests on a 60 BPM click track and a 200 BPM one.
   Labels: `good first issue`, `enhancement`.
2. **Downbeats are not shifted early** — `beats` and `hits` are shifted
   0.05s early for cutting, but `downbeats` still uses the unshifted
   grid. Make downbeats use the same shifted times, with a test.
   Labels: `good first issue`, `bug`.
3. **A clearer error when ffmpeg is missing** — today a missing ffmpeg
   fails inside `_decode_mono` with a confusing error. Catch it and
   raise a message that says "ffmpeg not found on PATH", with a test.
   Labels: `good first issue`, `bug`.
4. **WAV-only mode without ffmpeg** — for `.wav` input, decode with the
   stdlib `wave` module instead of ffmpeg, so the package works with
   no system dependency on plain WAV files. Add a test.
   Labels: `good first issue`, `enhancement`.
5. **CLI: `--beats-only` output** — print one beat time per line (no
   labels), so a shell script can feed it straight to ffmpeg. Add a
   test that the output parses as floats.
   Labels: `good first issue`, `enhancement`.
6. **Document the click-track generator** — `examples/generate_click_track.py`
   exists but is only mentioned in the README. Add a short section
   showing how to make a 120 BPM and a 140 BPM test file, and a test
   that the generator's output is detected at the right BPM.
   Labels: `good first issue`, `documentation`.
7. **Onset threshold as a parameter** — the peak-pick threshold is a
   fixed median + 3 MAD. Expose it as a `threshold_mad` argument on
   `detect_beats`, with a test that a higher threshold finds fewer
   onsets on the same file.
   Labels: `good first issue`, `enhancement`.
8. **Handle a file shorter than one frame** — a 0.05s clip today gives
   an empty envelope and no tempo, but the error path is untested.
   Add a test for a tiny file and document the behaviour.
   Labels: `good first issue`, `bug`.
