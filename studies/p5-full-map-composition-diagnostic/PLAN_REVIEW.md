# Independent plan review for the full achieved-composition map

**Decision: approved for execution on the exact frozen inputs and code below.** This follow-up adds a single hindsight policy to E179. It uses the same eight worlds, two assignment conditions, same 80 commands and archived outcomes, four ordered 12-assay starts per world, and 40-assay cap. The E179 prepared tape, comparator trajectories and original assessment hashes match the archived bytes.

I verified the source and information boundaries. `FullMapPolicy` receives the nominal and achieved composition coordinates for each command. The evaluator provides the target property only for a selected command, and the scorer receives those values only through its paid prefix. The loader extracts no spectral or spectral-feature data. It uses the E179 paid-only property standardization and incumbent, the same two length scales, nominal-plus-achieved kernel, noise and deterministic EI tie rule. [Preregistration](PREREGISTRATION.md) · [Worker](full_map_worker.py)

The drift reduction is valid. Once paid and candidate achieved coordinates are fixed, the covariance and EI for a given length scale are the same under every drift hypothesis. The weighted drift-density sum is common to both length scales. The original equal length-scale priors and paid-property likelihood then give the same length-scale weights as the full mixture. In the identity condition the two covariance halves are equal, so the kernel reduces to ordinary recipe EI. Independent fabricated checks confirmed exact identity scores, parity with the explicit six-component mixture, an independent dense GP choice and invariance to perturbing every unselected target. Archived ordered identity path parity is required after execution.

The early endpoint averages confirmed normalized regret over assays 13–20. The companion endpoint is assay 40. The comparison uses paired whole-world draws on all six contrasts with simultaneous percentile adjustment. The practical margin is 0.05 of the within-world target range. Treat results as sensitivity to candidate geometry for this archive and policy. Full-map access is privileged hindsight.

| Exact artifact | SHA-256 |
| --- | --- |
| `PREREGISTRATION.md` | `970e3132a3ad7249842f5f9f74bb792c47239bfef0f08d66be47cbe8eb618983` |
| `full_map_worker.py` | `15d7fc946f502df1f76a4efadc49c259d2fef145ff5b63a5fcdadf13c23c231f` |
| `analyze.py` | `e3b5cbee0192f970799f10f547cd4eae01cdda4f9ab89034df0cdf803a85862a` |
| E179 `prepared.npz` | `4d1748e3ccdad988ba5f3b2c14de3073d8e6b01b8b68ac6ad81bf93947c43857` |
| E179 `paths.jsonl` | `d62a3de2dae6a892f5c032f476f6c65b2cfd99a8acf1a8fd5a1513e9e145ac1d` |
| E179 `summary.json` | `61124bddf7d94d732fdb8b042fd8935453294bc5496b8c596b5ffa4caac8db45` |
| E179 `campaign_worker.py` | `3dd2512924f7f12fee41fa73d744294dc5d7c86b2a6efb7285782699244e235f` |
| E179 `composition_gp.py` | `22a6d9f8dd4aa1300d36f61f3558abc6fd9131d4b5dba7e2cca39210f58448f2` |
