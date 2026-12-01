# Testing a learned Bitcoin template ranker at fixed difficulty

Fuzzy-A1 scores a 76-byte Bitcoin header prefix before the miner searches its four-byte nonce. At the same difficulty it favored the witnessed winner in 92.19% of matched training pairs and 52.08% of 240 new pairs. On the new pairs, calling at most 12 sibling controls admitted at most 12 witnessed winners. The exact ranking bounds quantify why lowering the score cutoff cannot reach the original goal on these pairs. [Paper (PDF)](../../paper/paper.pdf) · [Editable HTML](../../paper/paper.html)

| Evidence | Unit |
| --- | --- |
| [Matched-target transfer grade](../../evidence/same-target.json) | 240 new parent pairs, with a reference on 512 training pairs |
| [Development grade](../../evidence/development.json) | 256 new pairs, with cutoffs fixed on 256 earlier controls |
| [Circuit projection](../../evidence/circuit-projection.json) | One partially retained circuit, with all 2³² source words feasible |
| [Pilot and rollout observations](../../evidence/observations.json) | Three dispatch windows, aggregate pool receipts and seven soft-round lengths |

Run `python3 scripts/verify.py` from the repository root to verify the five evidence files and reproduce the ranking arithmetic, uniform-mass examples and reported counts. Original case-level scores and training data are unavailable in the release. [Evidence guide](../../evidence/README.md) · [Study citation](CITATION.cff)
