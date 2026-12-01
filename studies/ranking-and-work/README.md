# Selection and work accounting in SHA256d candidate ranking

A favorable run can reflect the choice of a training seed, a candidate pool or a budget. The largest eight-zero-bit screening result was 35/18. The selected model revision tied its fixed random comparator 54/54 across three confirmation seeds on the same 277 validation templates. In a separate study, a filter's +0.0260-bit gain on one pool became −0.0047 bits over three new pools on the same headers. Matching SHA round work on the original pool gave −0.0870 bits. [Paper (PDF)](paper.pdf) · [Editable HTML](paper.html)

| Evidence | What it contains |
| --- | --- |
| [Screening and confirmation](evidence/screening.json) | Distribution of hit counts from 100 graded attempts, the ungraded attempt's denominator effect, the fixed comparator and four three-seed confirmation summaries |
| [Full-digest comparisons](evidence/full-digest.csv) | 21 completed heatmap evaluations and 36 recurrent-model evaluations, with fixed-pool and generated-candidate gains, their reported grouped intervals and network-hit counts |
| [Budgets and replication](evidence/cost-and-design.json) | Selection and lookup charges, per-pool replication estimates, and the six-route hindsight oracle and independent-hash null in two trials |

Run `python3 studies/ranking-and-work/verify.py` from the repository root. It recomputes the screened counts, maximum gains, evaluation budgets and arithmetic comparisons. The earlier screening mean divided by 101 attempts and implicitly assigned zero hits to a run with no grade. The measured mean uses 100. Recreating training or resampling historical candidates requires inputs outside the release. [Checksums](evidence/SHA256SUMS) · [Study citation](CITATION.cff)
