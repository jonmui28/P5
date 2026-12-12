# Experiment 80. Can EI learn enough from acquired XRD coupling?

The factory's E79 analysis and next-experiment components chose a controlled synthetic comparison. E75 tested optimization when the cross-output law was known. E80 holds the marginal models, target and measurement schedule fixed and changes whether the source–target coupling is known or estimated. The 177 public site compositions come from the audited HTEM 10793 replay. Measured band gaps and diffraction arrays are excluded. The structural input is a synthetic scalar readout with a fixed ideal projection.

## Fixed data-generating process

Set d to the median strictly positive Euclidean distance between distinct public candidate compositions. Draw independent Gaussian fields L and U with unit-diagonal squared-exponential kernel of length d, and H with length d/4. Use the same fixed diagonal regularization in generation and inference, (K + 1e-8 I)/(1 + 1e-8). The two target–source worlds share the target Y = (L + H)/sqrt(2), a flat known mean, and a generative target standard deviation of one. Their source values are 0.8 L + 0.6 U (coupled) and U (independent). The source marginals agree by construction. An individual synthetic world is the unit for paired inference.

## Five policies and legal access

A common composition-only expected-improvement baseline sees the same fixed target marginal and six initial sites as four source policies. Run known-coupling EI and learned-coupling EI on each source condition. The known comparator uses the generating loading, 0.8 or 0, as an evaluator-supplied model parameter. Learned EI fits only the cross-coupling on its acquired pairs by exact joint Gaussian likelihood over the fixed grid i/50, i = -49 through 49. Resolve likelihood ties by smallest absolute loading then smaller signed value. The unit-diagonal source and target marginal kernels, means and scales remain identical. All policies use the same deterministic candidate tie-break and exclude acquired sites.

Run 4,096 separately seeded worlds without outcome-based selection. Within each world all arms share six ordered start sites drawn without replacement and complete fourteen unique adaptive queries. Reveal the target and permitted source readout only after committing the selected candidate. Candidate predictions may use only public composition and each policy's acquired history. Known-zero-coupling EI must reproduce the complete composition-only query path exactly. Its fitted cross-coupling stays zero regardless of the acquired source.

## Final regret and decision rules

The sole performance measure is best-observed simple regret after measurement 20. Report all five absolute means and paired means for each improvement over composition EI (positive favors the source policy), each policy's coupled-minus-independent improvement, the difference in pairing improvement between the known and learned policies, and the known-minus-learned difference in the directly coupled improvements.

Report paired pointwise 95% percentile intervals using 20,000 resamples of intact whole worlds with fixed seed 202612128002. A 0.05 target-standard-deviation reduction is the registered worthwhile size for this synthetic challenge. Known capability requires that the lower bounds for both the known coupled improvement and known pairing benefit exceed 0.05. Learned benefit requires that both analogous learned lower bounds exceed 0.05. When either upper bound is below 0.05, that corresponding requirement is excluded. Intervals spanning or touching the threshold are unresolved. Only describe an estimation bottleneck when known capability is established and both the direct coupled advantage of knowing the parameter and the paired learning gap favor known coupling with their lower bounds above zero. Reporting the direct comparison prevents harm from a null source from masquerading as an optimization gain. These decisions apply to the registered synthetic law and fixed 20-measurement policies.

## Execution

One bounded Locust job covers the complete study. Lock the exact worker, its configuration and geometry hashes, the independent implementation checks, resource evidence, and the factory's completed review before launch. Preserve all worlds and outcomes. The returned evidence and numbered report must pass independent audit and GitHub verification before the next proposal can become an executable study.
