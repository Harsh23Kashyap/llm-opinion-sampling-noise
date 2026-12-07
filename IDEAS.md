# Ideas

## Candidates
1. Sampling-noise account of the knowledge-to-simulation gap. For each model, draw 30 answers from its own verbalized distribution, score that histogram against the human target, and compare with the model's observed Seq TV. Needs only released outputs.
2. Key alignment audit of the TV computation. Recompute TV on matched answer keys and count questions where the stored value order differs between the model and human dictionaries. Needs only released outputs.
3. Bootstrap unit. The released leaderboard resamples single (group, question) TVs independently, although the same 100 questions repeat across groups and steering methods. Re-estimate intervals with questions as the resampling cluster.

## Novelty check
- Not searched (quick depth). Closest paper met in the reading: the paper itself (arXiv 2411.05403v1), whose "Discretization Error (Seq)" baseline samples 30 draws from the human distribution rather than from each model's V distribution. Candidate 1 extends that baseline per model; whether later work does this is unknown.

## Chosen hypothesis
- Candidate 1. Mechanism: Seq is a 30-draw histogram, so its TV carries multinomial noise on top of whatever distribution the model holds. If the model's sampled answers came from its verbalized distribution, the observed Seq TV would equal the TV of 30 draws from V, up to noise.
- Outcomes that can be told apart, per model, with D = observed Seq TV minus expected TV of a 30-draw sample of V:
  - D within the equivalence margin: sampling noise accounts for the gap; the model samples what it verbalizes.
  - D above the margin: the model samples from a distribution further from the target than its verbalized one; a gap remains after noise.
  - D below minus the margin: sampling beats its own verbalized distribution once noise is accounted for.
- Candidate 2 runs as a mechanism check because a key-order mismatch would change both TVs.
