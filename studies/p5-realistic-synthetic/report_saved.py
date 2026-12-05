"""Summarize and plot saved build diagnostics; never fit or regenerate data."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    output = HERE / 'result/output'
    diagnostics = json.loads((output / 'diagnostics.json').read_text())
    manifest = json.loads((output / 'artifact_manifest.json').read_text())
    audit = json.loads((HERE / 'final_audit.json').read_text())
    if not audit['all_checks_pass']:
        raise ValueError('A passing final audit is required.')
    libraries = diagnostics['libraries']
    lines = [
        '# Experimental-style synthetic dataset — completed build', '',
        f"Locust job {audit['job_id']} completed with a passing artifact/resource audit.", '',
        f"The bundle contains {manifest['synthetic_libraries']} fixed-seed replicates, "
        f"{manifest['condition_count']} conditions per replicate, {manifest['candidate_count']} "
        f"composition rows and {manifest['spectral_channels']} spectral channels.", '',
        'The source is one reused Fe–Co–Ni spectral/composition archive. These are '
        'source-conditioned semisynthetic replicates, not independent experimental libraries. '
        'Measured property labels were not decoded or used. Targets are dimensionless synthetic '
        'values; coupling, hidden-process and additional-noise settings are assumptions.', '',
        '## Clean-spectrum similarity to held-out measurements', '',
        '| Seed | Unshifted spectral rank | Held-out / synthetic two-PC energy | Effective-rank ratio | Local spectral-roughness ratio | Similarity flags |',
        '|---|---:|---:|---:|---:|---|',
    ]
    flags = {}
    for seed, item in libraries.items():
        metric = item['conditions']['clean']['morphology']
        actual = metric['reference_holdout']['pc2_energy_fraction']
        synthetic = metric['synthetic_same_geometry_rows']['pc2_energy_fraction']
        gates = metric['engineering_morphology_gates']
        flags[seed] = {name: value['morphology']['engineering_morphology_gates'] for name, value in item['conditions'].items()}
        lines.append(f"| {seed} | {item['unshifted_clean_spectra']['centered_rank_relative_1e_10']} | "
                     f"{actual:.1%} / {synthetic:.1%} | {metric['effective_rank_ratio']:.3f} | "
                     f"{metric['median_local_roughness_ratio']:.3f} | {sum(gates.values())}/{len(gates)} pass |")
    lines += ['', 'The flags use predeclared engineering tolerances: two-PC energy difference '
              'at most 0.10, effective-rank ratio 0.5–2, and local spectral-roughness ratio 0.5–2. '
              'They describe spectral morphology, not calibrated physical realism. Every seed '
              'and condition is retained; no BO method was run or used for selection.', '',
              '## All-condition similarity qualification', '',
              '| Condition | Replicates passing all three flags | Local spectral-roughness ratio range |',
              '|---|---:|---:|']
    for name in manifest['conditions']:
        metrics = [item['conditions'][name]['morphology'] for item in libraries.values()]
        passed = sum(item['all_engineering_morphology_gates_pass'] for item in metrics)
        ratios = [item['median_local_roughness_ratio'] for item in metrics]
        lines.append(f'| {name} | {passed}/{len(metrics)} | {min(ratios):.3f}–{max(ratios):.3f} |')
    lines += ['', 'The nuisance and noisy variants are stress conditions. They exceed the '
              'measured local-roughness tolerance in all three seeds, despite passing the '
              'global spectral-energy and effective-rank flags. They must not be described '
              'as morphology-matched experimental replicas. The clean and leading-signal '
              'cases are the closest measured-morphology anchors in this bundle.', '',
              '## Conditions', '',
              'The six conditions are clean, nuisance, noisy, weak, no_direct_spectral_term '
              'and leading_signal. The leading-signal control changes the target map to the '
              'leading two generator components. The no-direct-term control removes the explicit '
              'spectral target term; composition can still associate spectra with the property, '
              'so this is not a statistical independence null.', '',
              '## Files and use', '',
              '- `result.zip`: complete output bundle, provenance and worker receipts.',
              '- `result/output/candidates.npz`: public composition geometry and row identities.',
              '- `result/output/seed-*/<condition>/assay_store.npz`: evaluator-owned observed arrays.',
              '- `result/output/evaluator_only/`: generator calibration, latent variables and noiseless truth.',
              '- `result/output/diagnostics.json`: all saved morphology and structural checks.',
              '- `final_audit.json`: source/configuration/output bindings and terminal Slurm/resource checks.', '',
              'Future policies must receive only public geometry and requested observations '
              'through the query interface. They must not receive complete assay stores, source '
              'calibration PCA or evaluator truth. No new BO comparison has been performed.', '',
              f"Diagnostics SHA-256: `{sha256((output / 'diagnostics.json').read_bytes()).hexdigest()}`.", '']
    (HERE / 'SUMMARY.md').write_text('\n'.join(lines), encoding='utf-8')
    (HERE / 'morphology_flags.json').write_text(json.dumps(flags, indent=2) + '\n')
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(figsize=(7, 4.3), constrained_layout=True)
    first = next(iter(libraries.values()))['conditions']['clean']['morphology']
    measured = first['reference_holdout']['singular_energy_cumulative']
    ax.plot(range(1, len(measured)+1), measured, color='black', linewidth=2.3, label='Held-out measured spectra')
    for seed, item in libraries.items():
        curve = item['conditions']['clean']['morphology']['synthetic_same_geometry_rows']['singular_energy_cumulative']
        ax.plot(range(1, len(curve)+1), curve, linewidth=1.5, label='Synthetic seed ' + seed)
    ax.axvline(2, color='gray', linestyle=':', linewidth=1)
    ax.set(xlim=(1, 15), ylim=(0, 1.01), xlabel='Number of spectral components',
           ylabel='Cumulative spectral variance explained', title='Saved spectral-complexity diagnostics')
    ax.grid(alpha=.2)
    ax.legend(fontsize=8, loc='lower right')
    fig.savefig(HERE / 'spectral_complexity.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    main()
