# Experiment 55: p5-spectral-replication-e55-v1-block

- Experiment number: **55**
- Experiment key: `campaign:p5-spectral-replication-e55-v1-block`
- Status: `complete`

Numbering provenance: historical program/run record.

Original publication record: `reports/p5-spectral-replication-ten-v1.md`.

Original record SHA-256: `d4ddb8c7610a49860949189f84472bb29500b765e76448bca48e8fee7477c191`.

## Experiment 55: On the exact E52 native FeCoNi coercivity cases, how does EI compare with posterior-mean greedy selection for composition-only and paired models over ten charged property observations?

State: complete.

Factory analysis (local execution artifact)

- Expected improvement (EI) produced lower average terminal regret than posterior-mean greedy selection in both models. For the paired composition-and-XRD model, the primary comparison was 2.4365 mT with EI versus 2.7601 mT with greedy selection. The mean paired difference was −0.3236 mT and the median was −0.0191 mT. EI did better on 16 starts, tied on 7, and did worse on 9. Regret measures the gap between the archive maximum and the best of all ten paid observations.
- For the composition-only model, mean regret was 2.3900 mT with EI versus 2.7428 mT with greedy selection. The mean paired difference was −0.3528 mT and the median was −0.0254 mT. EI did better on 16 starts, tied on 12, and did worse on 4.
- The average EI advantage was 0.0292 mT smaller in the paired model. At a fixed selection criterion, adding the paired spectral model gave slightly higher mean regret on these starts: +0.0466 mT under EI and +0.0173 mT under greedy selection. Both cross-model differences had a median of zero.
- The comparison used the exact 32 native E52 starts on the 921-row FeCoNi archive. The fixed schedule determined the six shared initial property observations for each case, so new seed metadata could not redraw them. All 64 EI first choices reproduced E52 exactly. Each controller then had four adaptive choices under the same 10.5-unit cap. Composition controllers spent 10.0 on ten properties. Paired controllers spent 10.1 on ten properties and ten XRD scans. All costs and receipts reconciled.
- EI and greedy selection chose different first adaptive candidates on all 32 starts in both models. Across all four adaptive steps, scoring both criteria on the same pre-query observations yielded agreement on 35 of 128 decisions along composition-EI paths, 25 along composition-greedy paths, 34 along paired-EI paths, and 22 along paired-greedy paths.

## Scope and limits

Synthetic cases use simulated measurements. Archived-domain cases replay existing measured labels and spectra; no new physical experiments or external publication.
Repeated starting cases on one archived library are dependent descriptive sensitivity cases, not independent physical validation or library replications. Synthetic readiness margins do not transfer to eV.
Oracle-spectrum diagnostics are not feasible BO policies or evidence of net measurement value.
The new replication uses conditional function-network predictions with Gaussian-input integration and parent-observed property updates; empirical kernel selection and a frozen PCA leave model uncertainty unresolved.
Confirmed regret is the gap between the best candidate property and the best actually measured property at the end of the budget. A KG mean-confirmation target can differ from that final best measured material.
KG comparisons retain the one-optimized-information-action controller followed by charged confirmation and remaining-budget EI; they do not measure a fully repeated-KG campaign.
Primary paired-EI benefit/null assurance and secondary meaningful KG comparisons use separately registered interval families. Adaptive sequential experiments do not have a program-wide coverage guarantee.
