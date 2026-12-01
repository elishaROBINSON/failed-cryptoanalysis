"""Reproduce the finite-source endpoints and the affine control with the standard library."""

from collections import Counter
from hashlib import sha256, shake_256
import json
from math import fsum, isclose, log2
from pathlib import Path

EVIDENCE = Path(__file__).with_name("evidence")
BASE = bytes([0xAA]) * 80
MASK32 = 2**32 - 1


def message(mode, bits, index):
    if mode == "random_codebook":
        return shake_256(b"sha-entropy-flow-random-codebook-v1" + index.to_bytes(4, "little")).digest(80)
    if mode == "prefix_low":
        shift = 16 - bits
        prefix = (int.from_bytes(BASE[:2], "big") & ((1 << shift) - 1)) | (index << shift)
        return prefix.to_bytes(2, "big") + BASE[2:]
    if mode == "nonce_scattered":
        nonce = (0x9E3779B1 * index + 0xA5A5A5A5) & MASK32
    elif mode == "nonce_low":
        nonce = (int.from_bytes(BASE[-4:], "little") & ~((1 << bits) - 1)) | index
    else:
        raise ValueError("Unrecognized source")
    return BASE[:76] + nonce.to_bytes(4, "little")


def h2(p):
    return -p * log2(p) - (1 - p) * log2(1 - p) if 0 < p < 1 else 0.0


def measure(rows):
    n = len(rows)
    frequencies = Counter(rows)
    # A 256-entry per-byte histogram avoids storing a matrix of individual bits.
    columns = [Counter(col) for col in zip(*rows)]
    bit_entropies = (h2(sum(count for byte, count in col.items() if (byte >> b) & 1) / n)
                     for col in columns for b in range(8))
    first = int.from_bytes(rows[0], "big")
    return {
        "unique_states": len(frequencies),
        "joint_entropy_bits": -fsum((m/n) * log2(m/n) for m in frequencies.values()),
        "sum_marginal_entropy_bits": fsum(bit_entropies),
        "mean_hamming_from_reference": sum((int.from_bytes(row, "big") ^ first).bit_count() for row in rows) / n,
    }


def check_measure(rows, expected):
    actual = measure(rows)
    for key, val in expected.items():
        if not isclose(actual[key], val, rel_tol=0, abs_tol=1e-8):
            raise ValueError(f"{key}: measured {actual[key]}, recorded {val}")
    return actual


def iid_expected_entropy_sum(n):
    # Exact binomial weights evaluated by ratios around the mode to avoid overflow.
    middle = n // 2
    weights = [0.0] * (n + 1)
    weights[middle] = 1.0
    for k in range(middle, 0, -1):
        weights[k-1] = weights[k] * k / (n-k+1)
    for k in range(middle, n):
        weights[k+1] = weights[k] * (n-k) / (k+1)
    return 256 * fsum(w * h2(k / n) for k, w in enumerate(weights)) / fsum(weights)


def rotate(x, n):
    return ((x >> n) | (x << (32 - n))) & MASK32


def affine_difference(block):
    """Propagate a block difference through the XOR core with a fixed incoming IV."""
    words = [int.from_bytes(block[i:i+4], "big") for i in range(0, 64, 4)]
    for i in range(16, 64):
        x, y = words[i-15], words[i-2]
        small0 = rotate(x, 7) ^ rotate(x, 18) ^ (x >> 3)
        small1 = rotate(y, 17) ^ rotate(y, 19) ^ (y >> 10)
        words.append(words[i-16] ^ small0 ^ words[i-7] ^ small1)
    a, b, c, d, e, f, g, h = (0,) * 8
    for word in words:
        t1 = h ^ rotate(e, 6) ^ rotate(e, 11) ^ rotate(e, 25) ^ word
        t2 = rotate(a, 2) ^ rotate(a, 13) ^ rotate(a, 22)
        a, b, c, d, e, f, g, h = t1 ^ t2, a, b, c, d ^ t1, e, f, g
    return b"".join(x.to_bytes(4, "big") for x in (a, b, c, d, e, f, g, h))


def check_affine():
    expected = json.loads((EVIDENCE / "affine-control.json").read_text())
    deltas = [0]
    for j in range(expected["source_bits"]):
        # The changed nonce starts at byte 12 of the variable 64-byte block.
        block = bytes(12) + (1 << j).to_bytes(4, "little") + bytes(48)
        difference = affine_difference(affine_difference(block) + bytes(32))
        column = int.from_bytes(difference, "big")
        deltas.extend([value ^ column for value in deltas])
    check_measure([v.to_bytes(32, "big") for v in deltas], {
        "unique_states": expected["unique_outputs"], "joint_entropy_bits": expected["joint_entropy"],
        "sum_marginal_entropy_bits": expected["sum_bit_entropy"], "mean_hamming_from_reference": expected["mean_distance"],
    })
    print("Affine XOR control: 4,096 outputs, 12 joint bits, 256 summed marginal bits, mean distance 128.")


def main():
    census = json.loads((EVIDENCE / "census.json").read_text())
    for row in census["ensembles"]:
        mode, k, n = row["mode"], row["bits"], row["samples"]
        if n != 1 << k:
            raise ValueError("Census size disagrees with source width")
        inputs = [message(mode, k, i) for i in range(n)]
        first = [sha256(m).digest() for m in inputs]
        check_measure(inputs, row["input"])
        if mode == "nonce_low" and k == 12:
            check_measure(first, census["primary_first_sha"])
        final = check_measure([sha256(m).digest() for m in first], row["output"])
        print(f"{mode} k={k:2}: {final['unique_states']:4} unique outputs, "
              f"{final['sum_marginal_entropy_bits']:.3f} marginal bits, iid expectation {iid_expected_entropy_sum(n):.3f}")
    check_affine()
    trace = json.loads((EVIDENCE / "historical-traces.json").read_text())
    tests = trace["tested_methods"] * trace["tested_nonce_dependent_rounds"]
    early = trace["tested_methods"] * trace["economically_early_rounds"]
    used = 64 + trace["first_crossing_second_sha_round"]
    print(f"Historical report: {tests:,} tests, {early:,} economically early, round-only ceiling 128/{used} = {128/used:.3f}x.")


if __name__ == "__main__":
    main()
