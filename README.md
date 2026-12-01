# What learned rankings recovered in Bitcoin proof of work

Four technical reports examine whether information available before a complete double SHA-256 evaluation helps choose Bitcoin headers or nonces. The experiments produced measurable signals in training, in individual output bits, and late in the hash computation. None demonstrated an increase in network-target hits per unit of work. The most informative results identify exactly what a particular score, representation or budget could recover.

| Study | Main result | Paper |
| --- | --- | --- |
| [Fuzzy-A1 at fixed difficulty](studies/fuzzy-a1/) | The frozen model ranked the witnessed winner first in 472/512 training pairs and 125/240 new pairs at the same difficulty. Its best cutoff within the 5% control budget recovered 12/240 winners. | [PDF](paper/paper.pdf) |
| [Selection and work accounting](studies/ranking-and-work/) | The strongest of 100 graded screens found 35 hits against 18. The same model configuration tied 54–54 across three confirmation seeds on the same validation templates. A separate partial-hash filter lost its apparent gain when work was matched. | [PDF](studies/ranking-and-work/paper.pdf) |
| [Joint and marginal entropy](studies/finite-source-entropy/) | Enumerating 4,096 inputs gave exactly 12 joint bits and 255.957 summed one-bit entropies after SHA256d. An affine control achieved 256 summed bits and a mean Hamming distance of 128. Both experiments can be regenerated. | [PDF](studies/finite-source-entropy/paper.pdf) |
| [Limits of eight frozen decisions](studies/frozen-votes/) | At a 5% control budget, every deterministic rule using only the eight recorded flags could recover at most 42.50% and 40.23% of winners on two historical groups. The target was more than 60%. | [PDF](studies/frozen-votes/paper.pdf) |

Four shorter results cover one-bit nonce differences, a solver on small nonce ranges, a scheduling replay and a partial-circuit proof. Each entry states which larger question its measurements leave open. [Additional experiment notes](studies/review-notes/)

## What the experiments measured

A pool share, a lower best digest and a historical network-target hit have different meanings. In the live Fuzzy-A1 pilot, a miner returned **276 distinct accepted pool shares and zero Bitcoin blocks**. Hash exposure per score group was unavailable. The historical studies compare witnessed winning templates with presumed controls whose complete nonce ranges have unknown outcomes. The frozen-vote study documents how the controls were built for each comparison. [Pilot evidence](evidence/observations.json) · [Control constructions](studies/frozen-votes/)

## Verify the results

From the repository root, run the following with Python 3.10 or newer. The command uses the standard library, checks the evidence manifests and runs entirely offline.

```sh
python3 scripts/verify_all.py
```

The finite-source study regenerates its synthetic inputs in memory and hashes them. The other checks derive counts, bounds and work budgets from the included aggregates. Training data, individual predictions, historical traces and operational logs are outside this release. The original paper, evidence directory and single-paper command retain their original paths. [First paper’s verification guide](evidence/README.md)

Each study links to its editable HTML and its citation record. To rebuild a PDF, use local Chromium and qpdf 11 or newer. For example, the second command below builds the entropy paper. Browser and font versions can affect rendering.

```sh
python3 scripts/build_paper.py
python3 scripts/build_paper.py studies/finite-source-entropy
```

These are research reports. AI tools assisted with preparation and methods review. Each study states the limits of reproducibility. The citation files credit the reports collectively as *Research archive*. [Collection citation](CITATION.cff)
