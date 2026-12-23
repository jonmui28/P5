# Run the authors’ CAMEO controller directly

This offline entry point runs the MATLAB campaign loop released with Kusne et al. The phase learner, risk minimization, switch, regional GP fitting in target units, region ranking, boundary penalty and final selection use the author code. The generated patches show each source change. The public demo calculates the UCB library count from an empty variable. The entry point fills in the full library size specified by the paper’s Eq. 9. The interface also removes interactive plotting, uses a fixed counted endpoint, and routes acquisitions through a callback that supplies a recipe’s data after commitment. [Published paper](https://doi.org/10.1038/s41467-020-19597-w) · [Authors’ archived release](https://doi.org/10.5281/zenodo.3998287)

## Run the authors’ Fe–Ga–Pd example

Extract the [runnable bundle](../../artifacts/p5-experiment-0212-direct-cameo-controller.zip). Use MATLAB R2024b, the Statistics and Machine Learning Toolbox, and the authors’ Graph Cut MEX for your platform. The recorded verification used Windows. The upstream Voronoi routine emits a scalar-colon warning on R2024b, so recheck the fixtures before upgrading MATLAB. In a terminal at the extracted bundle directory, run the following commands.

```text
git clone https://github.com/KusneNIST/CAMEO_NComm.git ../CAMEO_NComm
git -C ../CAMEO_NComm checkout f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3
python -B prepare_cameo.py ../CAMEO_NComm
matlab -wait -batch "r=cameo_fegapd(fullfile(pwd,'..','CAMEO_NComm'),212001,12); disp(r.paid)"
```

`cameo_fegapd` uses the authors’ public 278-site data, their magnetization smoothing code, and one random initial recipe drawn from the specified seed. An optional fourth argument supplies the initial recipe IDs to reproduce a matched P5 start. The budget counts the initial recipes. For a compatible ternary library, call `cameo_offline(upstream, composition, spectrum_axis, observe, budget, start)`. Supply compositions as fractions in a three-column matrix in candidate order. The observation callback takes committed MATLAB one-based row IDs and returns their corresponding spectral rows and target values. This public entry point uses the original demo’s no-graph-prior setting. It expects a geometry the original graph and boundary routines can handle.

## Verification

The offline entry point matched the corrected standalone release on **336 of 336** exact next-recipe choices, including **86 phase choices and 250 property choices**. It also matched **all 12 uninterrupted 40-measurement sequences**. Four reruns changed every unselected outcome behind the observation callback and reproduced the same choices. The separate single-start fixture matched all 11 adaptive decisions through count 12, including nine phase choices and two property choices.

Re-run `verify_direct` on the archived matched fixtures and `verify_single_start` on the single-start fixture. The verifier checks expected recipe IDs and splits the agreement into phase and property choices. It compares the continuous trace and independently restores each of the 336 reference states to check the next decision. It checks phase assignments, uncertainty diagnostics, switch decisions, regional acquisition scores and observation access. The bundle includes the versioned source receipts, original fixture recipe IDs, diagnostic traces and validation scripts.

```text
matlab -wait -batch "p=fullfile(pwd,'..','CAMEO_NComm'); verify_direct(p,0,11); verify_single_start(p)"
python -B summarize_verification.py
```

The check establishes agreement with the corrected released controller on Fe–Ga–Pd. On public Synthetic D candidate coordinates, the original graph builder produced one connected graph with 177 vertices and 462 edges. A full P5 comparison with the direct controller is still pending. The live Ge–Sb–Te run used a full-library raw ellipsometry prior. The public release does not include the inputs needed to reproduce that trajectory. Treat E212’s earlier across-dataset results as results for the E212 adaptation. [E212 audit](CAMEO-IMPLEMENTATION-AUDIT.md) · [Matched transfer plan](CAMEO-REPRODUCTION-PLAN.md)
