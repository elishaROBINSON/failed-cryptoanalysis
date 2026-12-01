# Testing a learned Bitcoin template ranker at fixed difficulty

**Robin Elisha Robinson** · 1 December 2026 · Research report v1.0.0

Fuzzy-A1 tried to choose Bitcoin block-header templates before a miner searched their nonces. At the same network difficulty, the frozen model ranked the witnessed winner above its matched sibling in **472 of 512 training pairs (92.19%)** and **125 of 240 new pairs (52.08%)**. Even the best cutoff on the new pairs found only 12 of 240 winners while accepting at most 12 sibling controls. [Read the paper (PDF)](paper/paper.pdf) · [Editable manuscript (HTML)](paper/paper.html)

| Sequential model | Matched wins | Pooled AUC | Witnessed winners and controls called |
| --- | ---: | ---: | --- |
| Training subset at matched difficulty | 472 / 512 | 0.926785 | Training reference |
| New parents at the same difficulty | 125 / 240 | 0.51321 | 12 winners, 12 controls at the best retrospective cutoff within budget |
| Separate development cohort | 134 / 256 | 0.49355 | 9 winners, 12 controls at the cutoff fixed on earlier data |

The project required more than 60% winner recall at a control call rate of at most 5%. The published rankings rule this out for every higher-score cutoff on both unseen cohorts. To recover enough winners, a lower cutoff would have to accept **at least 39/240 (16.25%)** and **49/256 (19.14%)** controls, respectively. These are lower bounds. The controls are reconstructed siblings whose full nonce ranges have unknown outcomes. [Grade records and evidence guide](evidence/README.md)

The paper also examines two reasons an apparent shortcut can fail. Under uniform weights, the exact early-register calculation gives identical mass to every template. In a separate SHA round experiment, feeding clipped bit probabilities back into the circuit drove mixed-bit accuracy from 99.95% at four rounds to 49.44% at eight. The two experiments address different models. [Methods, results and limitations](paper/paper.pdf)

A one-miner pilot reached 396.17 ASIC job dispatches per second in its final two-minute window. Its receipt log contains 276 distinct accepted pool shares and zero network-target hits. Unequal work allocation and missing per-group hash counts prevent estimating a mining advantage. [Pilot measurements](evidence/observations.json)

## Reproduce the reported arithmetic

Run the following command from the repository root using Python 3.8 or newer. It uses the standard library and reads only the five included JSON records.

```sh
python3 scripts/verify.py
```

The verifier checks the SHA-256 manifests, recomputes the cutoff bounds, exercises the uniform-mass result, and prints the reported ranks, rollout and pilot measurements. The release supports aggregate verification. Recomputing the historical predictions or the bootstrap from individual parents requires the underlying data and scores. [Evidence and provenance](evidence/README.md)

To regenerate the PDF from the self-contained HTML, use Chromium and qpdf 11 or newer. The build uses local fonts and a temporary browser profile. Set `CHROMIUM` to an executable path if necessary. Rendering can vary with the browser and installed fonts.

```sh
python3 scripts/build_paper.py
```

## Authorship and citation

Robin Elisha Robinson directed the project. Correspondence is welcome at elisha.rob@gmail.com. OpenAI Codex assisted with analysis, writing and verification. Thread 4 assisted with methods review. The report documents their contributions in section 8.

Robinson, R. E. (2026). *Testing a learned Bitcoin template ranker at fixed difficulty* (Version 1.0.0). Research report. [Machine-readable citation](CITATION.cff)
