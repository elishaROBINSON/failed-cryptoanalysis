"""Recompute screening denominators, paired design maxima and work budgets."""

import csv
import json
from collections import Counter
from math import isclose
from pathlib import Path

EVIDENCE = Path(__file__).with_name("evidence")


def require(truth, message):
    if not truth:
        raise ValueError(message)


def main():
    audit = json.loads((EVIDENCE / "screening.json").read_text())
    hist = {int(k): v for k, v in audit["model_hit_histogram"].items()}
    n = sum(hist.values())
    hits = sum(k * v for k, v in hist.items())
    baseline = audit["fixed_random_hits"]
    require(n == audit["graded_screens"] == 100 and hits == 1914, "Graded screen counts")
    require(audit["attempted_screens"] - n == 1, "Ungraded attempt count")
    require(abs(hits / audit["attempted_screens"] - audit["archived_mean_using_attempt_count"]) < 0.00005,
            "Archived denominator")
    print(f"Screening: {hits} hits summed over {n} graded runs, {hits/n:.2f} per graded run. "
          f"Best {max(hist)}/{baseline} = {max(hist)/baseline:.4f}x.")
    above = sum(v for k, v in hist.items() if k > baseline)
    enriched = sum(v for k, v in hist.items() if 2*k >= 3*baseline)
    print(f"{above} graded runs beat the comparator; {enriched} reached 1.5x.")
    for row in audit["combined_confirmation"]:
        ratio = row["combined_model_b8_hits"] / row["combined_random_b8_hits"]
        require(row["combined_random_b8_hits"] == baseline * audit["training_seeds_per_confirmation"],
                "Confirmation comparator total")
        require(row["combined_template_bootstrap_ci95"][0] <= 1 and not row["qualifies"],
                "Confirmation interval does not support the recorded verdict")
        print(f"{row['label']}: {ratio:.4f}x, combined interval {row['combined_template_bootstrap_ci95']}")
    with (EVIDENCE / "full-digest.csv").open(newline="") as f:
        records = list(csv.DictReader(f))
    design = json.loads((EVIDENCE / "cost-and-design.json").read_text())
    for cohort, expected in (("heatmap", design["heatmap_completed"]),
                             ("recurrent", design["recurrent_design_settings"] * design["recurrent_design_seeds"])):
        rows = [r for r in records if r["cohort"] == cohort]
        require(len(rows) == expected, "Incomplete design")
        if cohort == "recurrent":
            require(len({(r["setting"], r["seed_slot"]) for r in rows}) == expected and
                    set(Counter(r["setting"] for r in rows).values()) == {2}, "Unpaired settings")
        for arm in ("fixed", "generated"):
            best = max(rows, key=lambda r: float(r[arm]))
            require(all(int(r[arm+"_model_hits"]) == int(r[arm+"_random_hits"]) == 0 for r in rows),
                    "Unexpected network-target hit count")
            require(float(best[arm]) < 1, "One-bit gate could open")
            print(f"{cohort} {arm}: {float(best[arm]):+.4f} bits "
                  f"[{float(best[arm+'_lo']):+.4f}, {float(best[arm+'_hi']):+.4f}]")
    partial = design["partial_sha"]
    n, k, r = partial["proposal_size"], partial["retained"], partial["second_sha_prefix_rounds"]
    rounds = n * (64+r) + k * (64-r)
    budgets = rounds // 128, (rounds + n * partial["lookup_round_equivalents_per_proposal"]) // 128
    require(budgets == (240, 336), "Work-equivalent budgets")
    pooled = sum(partial["new_pool_points_bits"]) / len(partial["new_pool_points_bits"])
    require(isclose(pooled, partial["combined_new_pools_bits"][0], abs_tol=1e-6), "Rounded pool average")
    print(f"Partial SHA: random budgets {budgets[0]} and {budgets[1]}, fresh-pool mean {pooled:+.6f} bits.")
    for row in design["logical_routes"]:
        count = row["jobs"] * row["routes"] * row["candidates_per_route_job"]
        require(count == row["total_evaluations"], "Logical route evaluation budget")
        print(f"Route {row['trial']}: {count:,} evaluations, observed minus null mean "
              f"{row['oracle_bits'] - row['iid_mean_bits']:+.4f} bits, nominal p {row['nominal_upper_tail']:.4f}.")


if __name__ == "__main__":
    main()
