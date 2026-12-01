"""Derive finite-roster ensemble ceilings from class margins and known intersections."""

from fractions import Fraction
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent
EVIDENCE = STUDY / "evidence"


def load(name):
    return json.loads((EVIDENCE / name).read_text())


def require(value, message):
    if not value:
        raise ValueError(message)


def main():
    for group in load("eight-flags.json")["groups"]:
        n = group["n_per_class"]
        limit, needed = n // 20, 3*n // 5 + 1
        votes = group["margins_winner_control"]
        overlap = group["paired_layer_large_prototype_intersection"]
        require(len(votes) == 8 and all(0 <= x <= n for row in votes.values() for x in row), "Invalid vote table")
        for col, count in enumerate(overlap):
            require(0 <= count <= min(votes[arm][col] for arm in ("paired-layer", "large-prototype")),
                    "Impossible intersection")
        winner_max = min(n, sum(v[0] for v in votes.values()) - overlap[0])
        silent_controls = max(0, n - sum(v[1] for v in votes.values()) + overlap[1])
        require(silent_controls > limit and winner_max < needed, "Finite-roster ceiling")
        randomized_max = winner_max + (n-winner_max)*Fraction(limit, silent_controls)
        print(f"Group {group['group']}: at least {silent_controls} all-zero controls; deterministic winners "
              f"at most {winner_max}/{n} ({100*winner_max/n:.2f}%), shortfall {needed-winner_max}. "
              f"Randomized expected winners at most {float(randomized_max):.2f}.")
    transfer = json.loads((STUDY.parents[1] / "evidence" / "same-target.json").read_text())
    caps = [transfer["arms"][name]["strict_count_ceiling"] for name in ("sequential", "identity", "parallel")]
    require(all(c["presumed_control_calls"] <= transfer["parents"]//20 for c in caps), "Transfer control budget")
    union = sum(c["witnessed_calls"] for c in caps)
    print(f"Three-score OR: at most {union}/{transfer['parents']} winners at the combined budget.")
    tail = load("tail.json")
    for arm in ("baseline", "modified"):
        d = tail[arm]
        require(sum(d["pair_wins_ties_losses"]) == tail["parents"], "Tail-loss roster")
        print(f"Tail loss {arm}: {d['witnessed_calls']} winner calls, {d['presumed_control_calls']} control calls.")
    mix = load("mixer.json")
    for arm, d in mix["arms"].items():
        n = mix["parents"]
        wins, ties, losses = d["pair_wins_ties_losses"]
        require(wins + ties + losses == n, "Mixer roster")
        print(f"Adjacent-position {arm}: {d['witnessed_calls']}/{d['presumed_control_calls']} calls, "
              f"at most {wins + n//20} winners at six control calls.")


if __name__ == "__main__":
    main()
