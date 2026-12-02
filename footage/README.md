# footage/

Non-manim video for the wheel-of-fortune video — the source clips (talking-head segments,
b-roll, screen recordings, …) cut into the final edit alongside the manim renders.

The clips themselves (`.mp4` / `.mov` / …) are **gitignored** (large binaries — see
the repo `.gitignore`), so git tracks only this folder + this README, not the
videos. Drop clips here locally; they are not committed or synced by git.

## `ad/` — the sponsor read

The Displate read's clips, named so name order is play order (`A_D&D.mov`, ...), with
`stock/` and `logos/` for supporting media. Bring new files into DaVinci with
`python -m bpkfigures.footage animations --segment ad --timeline` from the repo root:
they go into the `Ad` bin, and the top-level clips onto the `Ad` timeline. See
`bpkfigures/PUBLISHING.md` § Footage.
