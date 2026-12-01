"""Verify the published aggregate records and reproduce the paper's arithmetic."""

import hashlib
import json
from fractions import Fraction
from pathlib import Path


EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
RECORDS = ("fit-receipt", "same-target", "development", "circuit-projection", "observations")
ARMS = ("sequential", "identity", "parallel")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_records():
    checksums = {}
    for line in (EVIDENCE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ")
        require(name not in checksums, f"Duplicate checksum for {name}")
        checksums[name] = digest
    require(set(checksums) == {name + ".json" for name in RECORDS}, "Unexpected evidence roster")
    data = {}
    for name in RECORDS:
        filename = name + ".json"
        raw = (EVIDENCE / filename).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == checksums[filename], f"Checksum mismatch for {filename}")
        data[name] = json.loads(raw)
    return data


def control_lower_bound(n, start_winners, start_controls, required_winners, pooled_credit):
    """Fewest controls consistent with the ranking-credit inequality in Section 4."""
    require(0 <= start_winners < required_winners <= n, "Invalid nested winner counts")
    for controls in range(start_controls, n + 1):
        credit = start_winners * (n - start_controls)
        credit += (required_winners - start_winners) * (n - controls)
        if credit <= pooled_credit:
            return controls
    raise ValueError("The starting point already exceeds the available ranking credit")


def uniform_path_count(digits, offset_a, offset_e):
    """Count legal base-four paths, carrying both additions and dropping terminal carries."""
    counts = {(0, 0): 1}
    for position in range(digits):
        a_digit = (offset_a >> (2 * position)) & 3
        e_digit = (offset_e >> (2 * position)) & 3
        next_counts = {}
        for (carry_a, carry_e), count in counts.items():
            for w in range(4):
                state = ((w + a_digit + carry_a) // 4, (w + e_digit + carry_e) // 4)
                next_counts[state] = next_counts.get(state, 0) + count
        counts = next_counts
    return sum(counts.values())


def verify_uniform():
    # Reduced-width exhaustive enumeration is independent of the carry recurrence.
    for width in (2, 4):
        m = 2 ** width
        for a in range(m):
            for e in range(m):
                legal = sum(
                    (x - w) % m == a and (y - w) % m == e
                    for w in range(m) for x in range(m) for y in range(m)
                )
                require(legal == uniform_path_count(width // 2, a, e) == m, "Reduced family count")
    for a, e in ((0, 0), (1, 2), (2**32 - 1, 2**31), (0xB6DB6DB6, 0x92492492)):
        mass = Fraction(uniform_path_count(16, a, e), 64**16)
        require(mass == Fraction(1, 2**64), "Full-width uniform mass")
    print("Uniform register mass: 2^32 / 64^16 = 2^-64")


def verify_grades(records):
    training = records["fit-receipt"]
    transfer = records["same-target"]
    dev = records["development"]
    cohorts = records["observations"]["cohorts"]
    for name, grade in (("same_target", transfer), ("development", dev)):
        intake = cohorts[name]
        require(intake["nbits"] == grade["nbits"] and intake["rows"] == 2 * grade["parents"], "Intake and grade disagree")
    ref = transfer["sequential_training_reference"]
    require(training["parents"] * 2 == training["templates"] == 2048, "Training size")
    require(ref["nbits"] == transfer["nbits"] and ref["pairs"] == 512, "Training reference")
    compact = int(transfer["nbits"], 16)
    target = (compact & 0x7fffff) << (8 * ((compact >> 24) - 3))
    require(0 < target < 2**192, "Expected two zero high words for this target")
    inverse = Fraction(2**192, target + 1)
    print(f"At 0x{transfer['nbits']}, about 1 in {float(inverse):,.0f} uniform digests with H7=H6=0 meets target.")
    print(f"Training at matched target: {ref['strict_wins']}/{ref['pairs']} strict wins, AUC {ref['pooled_auc_reported']:.6f}")
    print("Cohort         Encoder      Strict wins     Pooled AUC     Winner/control calls")
    for cohort, grade in (("Same target", transfer), ("Development", dev)):
        n = grade["parents"]
        need = 3 * n // 5 + 1
        cap = n // 20
        for arm in ARMS:
            data = grade["arms"][arm]
            wins, ties, losses = data["within_parent_wins_ties_losses"]
            require(wins + ties + losses == n and ties == 0, "Matched pairs must partition parents")
            if grade is transfer:
                exact = data["pooled_auc_exact"]
                auc = Fraction(exact["numerator"], exact["denominator"])
                require(float(auc) == data["pooled_auc"], "Transfer AUC disagrees with exact count")
                require(data["checkpoint_sha256"] == training["checkpoints"][arm]["sha256"], "Checkpoint")
                point = data["strict_count_ceiling"]
                w, c = point["witnessed_calls"], point["presumed_control_calls"]
                require(c <= cap and w < need, "Threshold sweep")
            else:
                # With 256 per class these recorded values have exact binary expansions.
                auc = Fraction(data["pooled_auc"])
                w, c = data["witnessed_true"], data["control_true"]
                require(data["witnessed_total"] == data["presumed_controls_total"] == n, "Class sizes")
            credit = auc * n**2
            require((2 * credit).denominator == 1, "Expected integer or half-integer ranking credit")
            require(credit < need * (n - cap), "Ranking permits the registered operating point")
            print(f"{cohort:14} {arm:11} {wins:3}/{n}          {float(auc):.5f}         {w}/{c}")
            if arm == "sequential":
                minimum = control_lower_bound(n, w, c, need, credit)
                expected = 39 if grade is transfer else 49
                require(minimum == expected, "Reported cutoff bound")
                print(f"  At least {minimum}/{n} controls required for {need} winners "
                      f"(available credit {credit} of {n**2}).")
    require(dev["gate_passed"] is False and dev["certified_negative_count"] == 0, "Development decision")
    for kind in ("witnessed", "presumed_control"):
        lo, hi = dev["whole_parent_block_intervals"]["sequential:" + kind]
        print(f"Development {kind} calls, reported block interval: {100*lo:.2f}% to {100*hi:.2f}%")


def verify_secondary(records):
    proof = records["circuit-projection"]
    require(proof["exact_source_count_of_relaxation"] == 2**32, "Relaxation support")
    print(f"Circuit relaxation: {proof['initial_nonlinear_scope_gates']:,} gates, all 2^32 source words")
    obs = records["observations"]
    rows = obs["soft_round_probe"]["rows"]
    require(all(row["hard_mixed_bit_pct"] == 100 for row in rows), "Hard-round reference")
    for row in rows:
        print(f"Round {row['rounds']:2}: soft mixed bits {row['soft_mixed_bit_pct']:6.2f}%, "
              f"exact states {row['soft_exact_state_pct']:6.2f}%")
    for win in obs["single_miner_windows"]["windows"]:
        print(f"{win['stage']}: {win['mean_dispatched_per_second']:.2f} dispatches/s, "
              f"queue empty {win['queue_empty_samples']}/{win['sample_count']}")
    pool = obs["pool_observation"]
    counts = pool["gateway_counts"]
    require(counts["cutoff"] == records["development"]["arms"]["sequential"]["cutoff"], "Pilot cutoff")
    require(pool["network_hits_in_receipts"] == pool["recorded_network_hits"] == 0, "Pilot network hits")
    print(f"Above cutoff among scored: {100*counts['passed']/counts['scored']:.2f}%, "
          f"among sent: {100*counts['sent_passed']/counts['sent']:.2f}%")
    passing, tagged = pool["accepted_above_cutoff"], pool["accepted_with_recorded_score"]
    print(f"Accepted pool shares: {pool['distinct_accepted_hashes']} distinct, "
          f"{passing}/{tagged} scored shares above cutoff ({100*passing/tagged:.2f}%), 0 recorded network hits")


if __name__ == "__main__":
    try:
        records = read_records()
        verify_uniform()
        verify_grades(records)
        verify_secondary(records)
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(f"Verification failed: {error}") from error
