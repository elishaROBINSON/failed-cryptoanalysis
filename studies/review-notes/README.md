# Four additional experiments

These shorter notes preserve results with a narrower scope. Each has a retained numerical report. The strongest claims apply to a specific input family, encoding or replay. The companion file contains only selected aggregates and the source-document fingerprints. [Numerical evidence](evidence/summary.json) · [Checksums](evidence/SHA256SUMS)

## Does flipping a nonce bit give a reproducible output bias?

The audit evaluated 2,215,026 complete SHA256d values across a 32-by-256 grid of input-bit flips and digest-bit differences. Calibration locked eight cells. On three new, disjoint nonce domains over the same 88 replication groups, the combined mean signed deviation from the random reference was **+0.000090** with a grouped interval of **[−0.002210, +0.002346]**. The largest absolute deviation anywhere in the replication grid was 0.010196, below the simultaneous threshold of 0.013684. No cell cleared it. This experiment constrains this specific one-bit statistic at its measured sample size. [Related entropy experiment](../finite-source-entropy/)

## Can a solver certify small empty nonce ranges more cheaply than enumeration?

Three boxes with eight free nonce bits contained 256 candidates apiece. A full-round bit-vector encoding timed out in all three. It spent 30.151266 seconds in total. Direct CPU enumeration confirmed that all three boxes were empty in 0.001140 normalized seconds in total, as rounded in the report. Time already spent was **about 26,400 times** the enumeration cost. A known winning nonce passed the positive sentinel. The timeouts give a lower bound for this encoding and budget. They give no estimate of how solving time scales beyond these boxes.

## Could a perfect duration predictor improve the scheduling replay?

A replay used 394 uncensored job intervals from 31 previous-block groups. At an assumed 1,199-microsecond command boundary, fixed half-second segments achieved a 0.987039 useful-work fraction. A selector given the future arrival time achieved 0.988290. Continuous stock scheduling retained 1.000000 in the replay. The assumed command overhead came from one timing measurement. This result bounds choosing among the three segment lengths in this replay. It supplies no measured hardware throughput gain.

## Did restoring shared circuit constraints exclude any nonce words?

A 15-gate tail of one target-constrained circuit had 384 feasible assignments to its retained pins. Requiring a common pin assignment across single-gate extensions reduced the count to 256. The effective filter was independent of the source. All eight three-bit boundary values remained feasible. Covering 513,591 late-gate pairs found no further exclusions. The relaxation left its source upper bound at 2³², and the recorded full-circuit production interval remained [0, 4,294,650,816]. No candidate received a score. This is a verified statement about the retained constraints and the hidden variables they still relax. [Related circuit result in the first paper](../../paper/paper.pdf)
