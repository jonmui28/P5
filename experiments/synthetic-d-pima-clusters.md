# Property-free PIMA pilot on Synthetic D

## Question

Can a PIMA-style joint latent support three reproducible clusters when Synthetic D phase fractions vary continuously? This is a local representation-learning pilot. The model fits used only composition and XRD. No property arrays were loaded and no property, acquisition or optimization terms were used.

## Data and design

Use the four distinct phase maps archived by P4's Synthetic D transfer study, with phase seeds 719031, 1849067, 3940219 and 6077381. Each map has 177 identical candidate composition IDs and 281 spectral channels. The script checks the P4 manifest SHA-256 for the common composition and fingerprints file and every XRD and phase-truth file used. It verifies each archived spectrum equals its phase fractions times the fingerprint matrix.

Run each map in two forms:

- **Archived.** The archived spectra and phase fractions.
- **Softened.** Raise each phase fraction to the power of 1/4 and renormalize within each sample. Regenerate spectra using the same fixed phase fingerprints. Compositions and row indices stay fixed. This counterfactual uses phase truth for simulation. The trainer receives only the resulting composition and XRD arrays. Phase fractions are also used after fitting for evaluation.

Hold out the same 44 candidate IDs in each map and condition, using NumPy seed 20261203. Fit on the remaining 133. Fit all scaling on training rows. Use five neural network seeds (11, 23, 37, 53 and 71). Run the same model and training schedule with one standard Gaussian component and with three trainable diagonal Gaussian components. Initialize the latter from k-means after a common 100-epoch warmup. There are 80 neural fits in total. Fit a two-component PCA reference on training XRD, with a three-component Gaussian mixture for a descriptive partition. For its composition-only reference, use a fixed RBF ridge model to predict the PCA scores from composition.

The neural model uses two Gaussian encoders, product-of-experts fusion, a two-dimensional continuous latent, sampled composition and XRD reconstruction, and a weighted variational penalty with a categorical factor for the mixture. An independent composition-only encoder is distilled against the fused posterior after each fit, following the cross-modal strategy from the PIMA paper. Both neural arms use shared data-driven composition and XRD decoders. This is a PIMA-style variant with numerical choices specific to this pilot, including gradient updates of mixture parameters. It omits the paper's domain-specific physics experts. Using identical decoders controls for capacity in the prior comparison.

References: [Original PIMA §§2.1–2.4](https://arxiv.org/html/2202.03242#S2) and [P4 Synthetic D transfer data](https://github.com/jonmui28/P4/blob/56113703ce469e065e2def6626b0a661a610c259/benchmarks/synthetic-d-transfer/README.md).

## Results

The average fraction of held-out samples with a largest phase fraction of 0.65 or below rose from 14.2% to 57.4% after softening. The median largest phase fraction, averaged across maps, fell from 0.934 to 0.625.

| Held-out metric | Archived maps | Softened maps |
| --- | ---: | ---: |
| Paired PIMA K=3 fits with all three clusters represented | 20/20 | 20/20 |
| Paired PIMA K=3 assignment agreement across seeds (ARI) | 0.863 | 0.585 |
| Composition-only PIMA K=3 assignment agreement across seeds (ARI) | 0.773 | 0.549 |
| Paired PIMA K=3 agreement with argmax phase fraction (ARI) | 0.820 | 0.494 |
| Paired PIMA K=3 latent vs true phase distances (Spearman) | 0.894 | 0.941 |
| Paired PIMA K=1 latent vs true phase distances (Spearman) | 0.883 | 0.941 |
| Paired PCA latent vs true phase distances (Spearman) | 0.977 | 0.997 |
| Paired PIMA K=3 linear phase probe R² | 0.884 | 0.952 |
| Paired PIMA K=1 linear phase probe R² | 0.867 | 0.950 |
| Paired PCA linear phase probe R² | 1.000 | 1.000 |

ARI is the adjusted Rand index, which is invariant to relabeling. Cross-seed ARI averages all ten run pairs within each map, then weights four maps equally. Dominant phase ARI is a descriptive comparison against the largest simulated phase fraction. Samples can contain several phases, and the argmax labels merely partition the continuous fractions. Spearman correlation compares the ranks of pairwise Euclidean distances in the held-out latent and phase fraction spaces. For phase probe R², a post-fit linear probe uses training phase annotations and predicts held-out fractions. A probe does not alter any representation. Means are descriptive across these existing maps and seeds.

All three mixture components can be occupied while the partition becomes less reproducible. On softened maps, both neural prior choices captured similar continuous phase geometry. The three-component model had mean paired latent silhouette of 0.388 versus 0.523 on archived maps, and mean composition-only XRD NRMSE of 0.206 versus 0.178 for K=1 on softened maps. The fitted three-component prior provides partitions of the softened continuum. This pilot prespecified K and cannot establish that there are three naturally discrete clusters. PCA's exact phase probe on the paired view is expected from the rank-two linear spectral construction. The study evaluates interpolation on a finite synthetic grid with dense training coverage and cannot establish the same behavior on measured spectra or at 10–20 observations.

## Reproduction

Run from P5 with NumPy, SciPy, scikit-learn, PyTorch and Matplotlib available. Use a new output folder for each run.

    python experiments/synthetic_d_pima_clusters.py --source ../P4/benchmarks/synthetic-d-transfer/runs/input --output runs/synthetic-d-pima-clusters-pilot

The local output contains the complete per-fit measurements and held-out three-cluster embeddings in results.json, and the phase-latent figure in phase-latents.png. The figure uses the first phase map and first network seed by design. Cluster colors within each panel are arbitrary identifiers.
