# Joint and marginal entropy across a finite SHA256d input family

Four thousand ninety-six equally likely synthetic inputs carried exactly 12 bits of uncertainty. Each produced a distinct double SHA-256 digest. The sum of the 256 individual output-bit entropies was 255.957 bits, leaving a 243.957-bit gap between the marginal sum and joint entropy. A deliberately affine version gave a marginal sum of exactly 256 bits and mean Hamming distance 128. This experiment shows why a balanced output-bit heatmap alone cannot certify nonlinear complexity or a shortcut to finding a small digest. [Paper (PDF)](paper.pdf) · [Editable HTML](paper.html)

Run `python3 studies/finite-source-entropy/verify.py` from the repository root. It recreates all seven source families, recomputes the standard SHA256d outcomes, evaluates the finite-sample independent-hash reference, and reconstructs the original affine control using twelve basis differences. All synthetic inputs exist only in memory.

| Evidence | Verification |
| --- | --- |
| [Finite censuses](evidence/census.json) | Enumerate every input in each stated support and compare the input and output statistics |
| [Affine control](evidence/affine-control.json) | Reconstruct all 4,096 output differences of the altered circuit and check their counts, entropy and distance |
| [Historical round traces](evidence/historical-traces.json) | Check aggregate counts and the 128/125 round-cost ceiling; historical individual traces and permutation draws are unavailable |

The trace study used 100 historical matched pairs. The first family-wise crossing came at round 61 of the second SHA. The 1.024× ceiling assumes a free rejection decision at that point and equal round cost. [Checksums](evidence/SHA256SUMS) · [Study citation](CITATION.cff)
