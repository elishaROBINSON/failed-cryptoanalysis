# What eight frozen model decisions can recover on historical Bitcoin templates

On two groups of 4,096 witnessed templates and 4,096 presumed controls, at least 2,525 and 2,542 controls respectively received the same all-zero vector from eight binary models. Calling that vector would exhaust a 204-control budget. Rejecting it limits any deterministic eight-flag rule to at most 1,741 and 1,648 winners. Even a randomized rule using only those flags falls short of the 60% requirement in expectation. [Paper (PDF)](paper.pdf) · [Editable HTML](paper.html)

| Evidence | What it establishes |
| --- | --- |
| [Eight flags](evidence/eight-flags.json) | The class margins and one measured pair intersection on each roster. All eight-flag bounds can be derived from these counts. |
| [Adjacent-position experiment](evidence/mixer.json) | On 128 previously used pairs, strict pair wins plus the control budget bound every single-score cutoff. |
| [Tail-weighting experiment](evidence/tail.json) | On 256 previously used pairs, fixed calls rose from 4 winners and 12 controls to 9 winners and 10 controls. |
| [Three-score companion grade](../../evidence/same-target.json) | In a separate 240-parent cohort, an OR of threshold decisions from three frozen scores could recover at most 34 winners within the combined budget. |

The early controls replaced the Merkle root using HMAC. The 240-parent transfer cohort and the separate 128- and 256-pair diagnostics used coinbase-reconstructed siblings. Neither construction certifies that each sibling's entire nonce range misses the target. The finite bounds concern the indicated functions on the specified rosters. They leave open other features, unthresholded score ensembles and other populations.

Run `python3 studies/frozen-votes/verify.py` from the repository root to derive the bounds. Exact overlaps beyond the published intersection and individual score vectors are outside the release. [Checksums](evidence/SHA256SUMS) · [Study citation](CITATION.cff)
