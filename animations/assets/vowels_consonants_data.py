"""Scene 06's numbers: how likely a contestant is to know the answer, by how much of the
puzzle is filled in, and then by vowels and consonants separately.

The attempts are the vowels-and-consonants and regular-play notebooks': load_regular_calls(),
final-spin puzzles set aside, no date filter, load.attempts with a repeated letter and a
timeout counted as failures (both notebooks' defaults). A correct solve is a success; a wrong
solve or a missed letter a failure; anything else is not an attempt. Every value comes from
the shared functions those notebooks call; nothing is computed here. Written to the committed
vowels_consonants_cache.json so the render never reads math/.

  n_attempts, n_successes  -- the attempts (p onward)
  bands                    -- success by 5% band of the puzzle filled in: band k is
                              5k-5k+5%, with its rate (0-1) and attempt count
                              (notebook_charts.success_by_band, the notebooks' bars) (p)
  quartiles                -- the same, split by puzzle-length quartile over puzzles
                              (notebook_charts.length_quantile_groups, regular.ipynb's
                              split): each quartile's letter range, puzzles, attempts and
                              bands (q)
  total_fit                -- the logistic regression on the share filled in, t (points):
                              P = logistic(a + b t), and its 50% point (vowel_mix.joint_fits,
                              `total`) (s)
  cells                    -- success by 5% band of consonants (cband) and vowels (vband),
                              cells with at least MIN_ATTEMPTS attempts (vowel_mix.cv_cells)
                              (t onward)
  joint_fit                -- the logistic regression on both shares, without the
                              interaction (the user's call): P = logistic(a + bv v + bc c),
                              and the 50% line's slope dv/dc = -bc/bv (vowel_mix.joint_fits,
                              `main`) (u onward)

Run it to refresh the cache (needs math/'s local data):
    .venv/bin/python animations/assets/vowels_consonants_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "vowels_consonants_cache.json"

REPEAT_IS_FAILURE = True      # both notebooks' defaults (the user's call, 2026-10-21)
TIMEOUT_IS_FAILURE = True
MIN_ATTEMPTS = 50             # a cell's bar is shown at or above this (the user's call)
QUANTILES = 4


def _bands(stats, nc):
    return [{"band": int(k), "rate": float(r["mean"]), "n": int(r["size"])}
            for k, r in nc.success_by_band(stats).iterrows()]


def build():
    sys.path.insert(0, str(MATH))
    import notebook_charts as nc
    import vowel_mix as vm
    from load import load_regular_calls, attempts

    calls = load_regular_calls()
    reg_calls = calls[~calls["final_spin"]]
    att = attempts(reg_calls, REPEAT_IS_FAILURE, TIMEOUT_IS_FAILURE)
    stats = att.rename(columns={"letters_filled": "filled", "total_letters": "total"})

    cuts, parts = nc.length_quantile_groups(stats, QUANTILES)
    quartiles = [{"quartile": k + 1, "letters": [int(p["total"].min()), int(p["total"].max())],
                  "n_puzzles": n_puz, "n_attempts": len(p), "bands": _bands(p, nc)}
                 for k, p, n_puz in parts if not p.empty]

    cv = vm.cv_frame(vm.with_consonants(stats.join(vm.vowel_state(reg_calls))))
    main, total = vm.joint_fits(cv)
    a, b = float(total.params["const"]), float(total.params["t"])
    ma, bv, bc = (float(main.params[k]) for k in ("const", "v", "c"))
    cells = [{"cband": int(c), "vband": int(v), "rate": float(r["mean"]), "n": int(r["size"])}
             for (c, v), r in vm.cv_cells(cv).iterrows() if r["size"] >= MIN_ATTEMPTS]

    return {"n_attempts": len(stats), "n_successes": int(stats["success"].sum()),
            "bands": _bands(stats, nc),
            "quartile_cuts": [float(c) for c in cuts], "quartiles": quartiles,
            "total_fit": {"a": a, "b": b, "t50": -a / b},
            "min_attempts": MIN_ATTEMPTS, "cells": cells,
            "joint_fit": {"a": ma, "bv": bv, "bc": bc, "slope": -bc / bv}}


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(f"{data['n_attempts']:,} attempts, {data['n_successes']:,} successes")
    print(f"total fit: 50% at {data['total_fit']['t50']:.1f}% filled in")
    jf = data["joint_fit"]
    print(f"joint fit: bv {jf['bv']:.4f}, bc {jf['bc']:.4f}, 50% line slope dv/dc {jf['slope']:.2f}")
    print(f"{len(data['cells'])} cells with at least {MIN_ATTEMPTS} attempts")
    for q in data["quartiles"]:
        print(f"Q{q['quartile']}: {q['letters'][0]}-{q['letters'][1]} letters, "
              f"{q['n_puzzles']:,} puzzles, {q['n_attempts']:,} attempts")
