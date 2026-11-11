"""Scene 18's numbers: what the Million Dollar Wedge is really worth, against an $800 first spin.

Every value from the notebooks, at their settings, nothing new computed here:

  mdw    -- wedges.ipynb's "What a pickup is worth: the wedge's EV" (math/mdw_value.py): the
            million's present value (20 payments of $50,000 at 5%, the first now), less the
            $100,000 envelope it replaces, times 1 in 24, times the bonus round win rate (the
            last 5 years), times the chance the picker wins the game; then the EV of a pickup
            (kept AND won), for every pickup and by the round it was picked up in (1-3: no
            pickup in round 4), and for one on the first spin of the game (mdw_value.first_spin_ev)
  spin   -- regular.ipynb's "One value, step by step" (math/first_consonant.py): the top
            consonant on $800, strategy "All letters after consonant 1": $800 a copy, times
            the average copies, times the chance it is banked, plus access to vowels, plus the
            bonus round EV
  average -- the same worth over $0 averaged over the S44 Round 1 wheel's cash spaces, each
            value weighted by how many spaces carry it (first_consonant.wedge_average)

The build checks it reproduces the notebooks' saved output (NOTEBOOK below).

The annuity's bars (18b): payment k (k = 0..19) is worth 1/1.05^k of the first, the
discounting the present value uses (the user, 2026-11-10, over the script's .95^k).

Run it to refresh the committed cache (needs math/'s local data, several minutes):
    .venv/bin/python animations/assets/million_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "million_cache.json"

STEP_VALUE = 800                                  # the script's
STEP_STRATEGY = "All letters after consonant 1"   # regular.ipynb's STEP_STRATEGY
WIN_YEARS = 5                                     # regular.ipynb's
USABLE_ONLY, THEME_FILTER = True, True            # regular.ipynb's
# the notebooks' saved output: what the build must reproduce (rounded as printed)
NOTEBOOK = {
    "pv": 654266, "gain": 554266, "per_spin": 23094, "if_held": 9020, "holder": 3431,
    "p_bonus": 39.1, "p_game": 38.0,
    "ev": {"1": 1357, "2": 1559, "3": 2511, "all": 1770},
    "spin": {"copies": 1692.37, "a": 895.05, "cash": 909.36, "total": 1340.99},
    "worths": {500: 859, 550: 940, 600: 1020, 650: 1100, 700: 1180, 800: 1341, 850: 1421,
               900: 1501, 2500: 4016},
}


def build():
    sys.path.insert(0, str(MATH))
    import first_consonant as fc
    import mdw_value as mv
    from bonus_analysis import load_filtered, bonus_win_and_prize

    # the wedge
    pickups = mv.notebook_pickups()
    v = mv.value_steps(pickups)
    ev = mv.ev_table(pickups, v["if_held"], v["p_game"])
    split, _, _ = mv.first_spin_table(pickups)
    first = mv.first_spin_ev(split, v["if_held"])
    fs = split.loc["first spin"]
    mdw = {"prize": mv.MDW_PRIZE, "pv": v["pv"], "gain": v["gain"], "per_spin": v["per_spin"],
           "p_bonus": v["p_bonus"], "if_held": v["if_held"], "p_game": v["p_game"],
           "holder": v["if_held"] * v["p_game"],
           "ev": {str(k): float(ev.loc[k, "EV of a pickup $"]) for k in ev.index},
           "ev_exact": {str(k): v["if_held"] * ev.loc[k, "kept and won"] / ev.loc[k, "pickups"]
                        for k in ev.index},
           "first_spin": first, "first_spin_kept_won": int(fs["kept and won"]),
           "first_spin_pickups": int(fs["pickups"]),
           "payments": [1 / (1 + mv.DISCOUNT_RATE) ** k for k in range(mv.ANNUITY_YEARS)]}

    # the $800 spin
    s, all_games, usable = fc.notebook_setup()
    _, _, _, _, _, _, p_game = fc.round1_fit(all_games, usable, USABLE_ONLY, THEME_FILTER, WIN_YEARS)
    kb = bonus_win_and_prize(load_filtered()[0], WIN_YEARS)
    _, st = fc.step_table(s, STEP_STRATEGY, STEP_VALUE, p_game, kb["p_win"], kb["prize"])
    spin = {"value": STEP_VALUE, "k_mean": float(st["k_mean"]),
            "copies": STEP_VALUE * float(st["k_mean"]), "p_banked": float(st["p_weighted"]),
            "a": float(st["a"]), "cash": float(st["a"] + st["cash"]),
            "total": float(st["total"])}
    worths = {w: float(sum(fc.worth_over_zero(s, STEP_STRATEGY, w, p_game, kb["p_win"], kb["prize"])))
              for w in sorted(set(fc.ROUND_CASH))}
    avg, spaces = fc.wedge_average(worths)

    # the check against the notebooks
    got = {"pv": mdw["pv"], "gain": mdw["gain"], "per_spin": mdw["per_spin"],
           "if_held": mdw["if_held"], "holder": mdw["holder"]}
    for k, want in got.items():
        assert round(want) == NOTEBOOK[k], (k, want, NOTEBOOK[k])
    assert round(100 * mdw["p_bonus"], 1) == NOTEBOOK["p_bonus"], mdw["p_bonus"]
    assert round(100 * mdw["p_game"], 1) == NOTEBOOK["p_game"], mdw["p_game"]
    assert {k: round(x) for k, x in mdw["ev"].items()} == NOTEBOOK["ev"], mdw["ev"]
    for k, want in NOTEBOOK["spin"].items():
        assert round(spin[k], 2) == want, (k, spin[k], want)
    assert {k: round(x) for k, x in worths.items()} == NOTEBOOK["worths"], worths

    data = {"mdw": mdw, "spin": spin, "worths": {str(k): x for k, x in worths.items()},
            "average": avg, "spaces": {str(k): n for k, n in spaces.items()}}
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(f"wrote {CACHE.name}: the wedge ${mdw['pv']:,.0f} -> ${mdw['gain']:,.0f} -> "
          f"${mdw['per_spin']:,.0f} -> ${mdw['if_held']:,.0f} -> ${mdw['holder']:,.0f} -> "
          f"${mdw['ev']['all']:,.0f} (R1 {mdw['ev']['1']:,.0f}, R2 {mdw['ev']['2']:,.0f}, "
          f"R3 {mdw['ev']['3']:,.0f}); first spin ${first:,.0f} ({mdw['first_spin_kept_won']} "
          f"kept and won of {mdw['first_spin_pickups']})")
    print(f"  $800: x{spin['k_mean']:.3f} ${spin['copies']:,.2f}, x{spin['p_banked']:.1%} "
          f"${spin['a']:,.2f}, vowels ${spin['cash']:,.2f}, bonus ${spin['total']:,.2f}; "
          f"average over {sum(spaces.values())} cash spaces ${avg:,.2f}")
    return data


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    build()
