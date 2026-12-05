"""Describe sealed full episodes only; no source-data fitting or policy reruns."""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ARMS = ['composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'paired_kg_intact', 'paired_kg_shuffled']
LABELS = ['Composition EI', 'Paired EI, intact', 'Paired EI, shuffled',
          'Paired KG + terminal EI, intact', 'Paired KG + terminal EI, shuffled']
FAMILIES = ['Clean synthetic', 'Leading-signal synthetic', 'Measured FeCoNi']
CONTRASTS = [('paired_ei_intact', 'composition_ei'), ('paired_kg_intact', 'composition_ei'),
             ('paired_kg_intact', 'paired_ei_intact'), ('paired_ei_intact', 'paired_ei_shuffled'),
             ('paired_kg_intact', 'paired_kg_shuffled')]


def family(dataset):
    if dataset.startswith('measured-'):
        return FAMILIES[2]
    return FAMILIES[0] if dataset.endswith('-clean') else FAMILIES[1]


def main():
    output = HERE/'result/output'
    config = json.loads((HERE/'frozen/config.json').read_text())
    final = json.loads((HERE/'final_audit.json').read_text())
    audit = json.loads((HERE/'trajectory_audit.json').read_text())
    if not final['all_checks_pass'] or audit['status'] != 'pass':
        raise ValueError('Both complete-study audits must pass before analysis.')
    records = json.loads((output/'records.json').read_text())
    if len(records) != config['expected_episodes']:
        raise ValueError('Registered cohort incomplete.')
    def group(fam, arm):
        return sorted([row for row in records if family(row['dataset']) == fam and row['arm'] == arm],
                      key=lambda row: (row['dataset'], row['case_index']))
    def average(fam, arm, key):
        # Every seed has the same number of starts; therefore equal case weights
        # also give each source-conditioned synthetic seed equal total weight.
        return float(np.mean([row[key] for row in group(fam, arm)]))
    contexts = {}
    for row in records:
        history = json.loads((output/row['history_file']).read_text())
        initial_best = max(event['observed_y'] for event in history['events'][:6])
        contexts[(row['dataset'], row['case_index'])] = abs(initial_best-row['pool_max_evaluator_only']) <= 1e-12
    hits = {arm: sum(row['terminal_confirmed_simple_regret'] <= 1e-12 for row in records if row['arm'] == arm) for arm in ARMS}
    kg = [row for row in records if row['arm'].startswith('paired_kg')]
    numerical = {'kg_episodes': len(kg), 'kg_recomputations': sum(row['kg_recomputations'] for row in kg),
                 'all_action_gains_exact_zero': sum(row['zero_gain_kg_decisions'] for row in kg),
                 'exact_leading_score_ties': sum(row['exact_leading_tie_kg_decisions'] for row in kg),
                 'scope': 'Finite-fantasy numerical diagnostics, not isolated-action performance endpoints.'}
    independent_numerical = audit['numerical_kg_diagnostics_by_episode']
    numerical['first_64_128_fantasy_agreements'] = sum(row['first_64_128_agreement'] is True for row in independent_numerical.values())
    numerical['first_64_128_fantasy_disagreements'] = sum(row['first_64_128_agreement'] is False for row in independent_numerical.values())
    ceiling = {'distinct_initial_contexts': len(contexts), 'initial_optimum_contexts': sum(contexts.values()),
               'terminal_pool_optimum_hits_by_arm': hits, 'episodes_per_arm': len(records)//len(ARMS),
               'registered_budget_and_pool_unchanged': True}
    (HERE/'ceiling_diagnostics.json').write_text(json.dumps(ceiling, indent=2)+'\n')
    (HERE/'numerical_summary.json').write_text(json.dumps(numerical, indent=2)+'\n')
    contrasts = []
    for fam in FAMILIES:
        for first, second in CONTRASTS:
            a, b = group(fam, first), group(fam, second)
            if [(r['dataset'],r['case_index']) for r in a] != [(r['dataset'],r['case_index']) for r in b]:
                raise ValueError('Unmatched comparison cases.')
            native = np.array([x['terminal_confirmed_simple_regret']-y['terminal_confirmed_simple_regret'] for x,y in zip(a,b)])
            normalized = np.array([x['normalized_terminal_confirmed_regret']-y['normalized_terminal_confirmed_regret'] for x,y in zip(a,b)])
            contrasts.append({'family': fam, 'first': first, 'second': second,
                'mean_normalized_terminal_regret_delta': float(normalized.mean()),
                'mean_native_terminal_regret_delta': float(native.mean()) if fam == FAMILIES[2] else None,
                'better_tied_worse': [int(np.sum(native < -1e-12)),int(np.sum(abs(native) <= 1e-12)),int(np.sum(native > 1e-12))],
                'per_case_normalized_deltas': [{'dataset':r['dataset'],'case_index':r['case_index'],'delta':float(d)} for r,d in zip(a,normalized)]})
    (HERE/'terminal_comparisons.json').write_text(json.dumps(contrasts, indent=2)+'\n')
    synthetic_hits = {arm: sum(row['terminal_confirmed_simple_regret'] <= 1e-12
        for row in records if row['arm'] == arm and row['dataset'].startswith('synthetic-')) for arm in ARMS}
    synthetic_count = sum(row['arm'] == 'composition_ei' and row['dataset'].startswith('synthetic-') for row in records)
    cases_by_arm = {arm: {(row['dataset'],row['case_index']):row for row in records if row['arm'] == arm} for arm in ARMS}
    terminal_ei_kg_ties = sum(abs(row['terminal_confirmed_simple_regret']-cases_by_arm['paired_ei_intact'][key]['terminal_confirmed_simple_regret']) <= 1e-12
                              for key,row in cases_by_arm['paired_kg_intact'].items())
    lines = ['# Optimization at matched synthesis/property experiment count', '',
        f"Locust job {final['job_id']} completed {len(records)} full optimization episodes. "
        f"All {len(final['checks'])} source/input/output/resource checks and the independent "
        f"audit of {audit['verified_full_episodes']} complete trajectories passed.", '',
        '**The result is a narrow synthetic improvement, without demonstrated measured-data or incremental KG benefit.** '
        f"Intact paired EI and paired KG each find the pool optimum in {synthetic_hits['paired_ei_intact']}/{synthetic_count} "
        f"and {synthetic_hits['paired_kg_intact']}/{synthetic_count} synthetic cases, respectively, "
        f"versus {synthetic_hits['composition_ei']}/{synthetic_count} for composition EI. "
        f"But shuffled paired EI also finds it in {synthetic_hits['paired_ei_shuffled']}/{synthetic_count}: "
        'the observed EI endpoint improvement cannot be attributed to intact spectral association from this control.', '',
        f"Intact KG and intact paired EI have identical terminal confirmed outcomes in {terminal_ei_kg_ties}/{len(cases_by_arm['paired_kg_intact'])} "
        'matched cases; this is not evidence of policy equivalence. On measured FeCoNi, mean regret is '
        f"{average(FAMILIES[2],'composition_ei','terminal_confirmed_simple_regret'):.3f} mT for composition EI and "
        f"{average(FAMILIES[2],'paired_ei_intact','terminal_confirmed_simple_regret'):.3f} mT for both intact structured policies. "
        'The larger pool partly removes the complete terminal ceiling, but most cases still saturate. '
        'These results do not establish general dataset conditions for structural-information benefit.', '',
        f"Each episode has exactly **20 synthesis/property experiments**, including six initialization "
        f"experiments, on a common **{config['pool_size']}-candidate** target-free geometric pool. "
        f"There are {config['starts']} fixed starts per dataset: three clean synthetic seeds, "
        'three leading-signal seeds, and the reused measured FeCoNi archive. These are numerical replays, not new physical experiments.', '',
        'Structured policies receive the selected material\'s spectrum and property only after committing its experiment. '
        'They do not see prospective candidate spectra in advance. Composition EI observes properties only. '
        'The KG policy uses 13 successive receipt-updated paired KG decisions at experiments 7–19 and '
        'one integrated paired-EI terminal boundary at experiment 20. This boundary is included in the '
        '20-experiment budget; it is not pure all-steps KG or the historical one-KG-action/EI-remainder policy. '
        'There is no economic comparison, characterization-price parameter, standalone scan or extra closing experiment.', '',
        '## Registered primary terminal outcomes', '',
        'Regret is relative to the declared candidate-pool optimum. Values are percentages of each '
        'dataset\'s pool target range, averaged over starts within each dataset and equally over the '
        'three source-conditioned seeds within each synthetic family. Native synthetic units and mT '
        'are not pooled. Results are descriptive conditional cases, without physical-population intervals.', '',
        '| Dataset family | Composition EI | Paired EI intact | Paired EI shuffled | Paired KG + terminal EI intact | Paired KG + terminal EI shuffled |',
        '|---|---:|---:|---:|---:|---:|']
    for fam in FAMILIES:
        lines.append('| '+fam+' | '+' | '.join(f"{100*average(fam,arm,'normalized_terminal_confirmed_regret'):.3f}" for arm in ARMS)+' |')
    lines += ['', 'Negative differences below favor the first named policy. Better/tied/worse counts '
        'describe matched dataset/start cases; they are not independent physical replications.', '',
        '| Family | First policy − second policy | Regret difference (percentage points of pool range) | Better / tied / worse |',
        '|---|---|---:|---:|']
    for row in contrasts:
        first, second = LABELS[ARMS.index(row['first'])], LABELS[ARMS.index(row['second'])]
        lines.append(f"| {row['family']} | {first} − {second} | {100*row['mean_normalized_terminal_regret_delta']:+.3f} | "+' / '.join(map(str,row['better_tied_worse']))+' |')
    lines += ['', '## Measured archive in native units', '',
        '| Policy | Mean confirmed terminal regret (mT) |', '|---|---:|']
    for arm, label in zip(ARMS, LABELS):
        lines.append(f"| {label} | {average(FAMILIES[2],arm,'terminal_confirmed_simple_regret'):.6f} |")
    lines += ['', '## Ceiling and numerical diagnostics', '',
        f"{sum(contexts.values())}/{len(contexts)} distinct initial contexts contain the pool optimum. "
        'All registered cases are retained, including initial optima if present.', '',
        '| Policy | Terminal pool optimum found / episodes |', '|---|---:|']
    for arm, label in zip(ARMS,LABELS):
        lines.append(f"| {label} | {hits[arm]} / {ceiling['episodes_per_arm']} |")
    lines += ['', f"Across {numerical['kg_recomputations']} registered KG decisions, "
        f"{numerical['all_action_gains_exact_zero']} have all estimated gains exactly zero and "
        f"{numerical['exact_leading_score_ties']} have an exact leading-score tie. "
        'Finite-fantasy zero estimates do not prove exact information value is zero. '
        'The registered candidate-index tie rule remains unchanged; any larger-fantasy audit '
        'is numerical diagnostics only and does not replace the policy action.', '',
        f"The independently seeded 128-fantasy ranking agrees with the registered 64-fantasy first choice "
        f"in {numerical['first_64_128_fantasy_agreements']}/{len(kg)} KG episodes. "
        'Only the first choice is audited this way; this does not establish late-stage ranking precision.', '',
        '## Complete experiment-count trajectories', '',
        '![Confirmed regret through all 20 synthesis/property experiments](experiment_count_trajectories.png)', '',
        'Curves show confirmed best-observed regret at every counted experiment, including initialization. '
        'Lines are conditional family means, not confidence bands. The terminal endpoint remains '
        'experiment 20; no favorable earlier horizon is substituted after seeing results.', '',
        '## Interpretation limits', '',
        'The clean and leading-signal families change target dimensionality and coordinate placement '
        'together. A family difference cannot isolate either factor, establish a universal dataset '
        'condition, or demonstrate independent measured transfer. Synthetic seeds and starts depend '
        'on one reused physical source. Intact-versus-shuffled comparisons use one fixed artificial '
        'within-pool derangement, preserving the spectral multiset; this is not a population null.', '',
        'Paired EI and KG share the frozen initial-only two-PC encoder and conditional empirical '
        'mixture model; actual receipts update the fitted source/property posteriors, while initial '
        'hyperparameters/encoder are fixed. The one-time 1e-8 latent covariance residual is model '
        'regularization, not calibrated physical noise. These are approximate policies, not fully '
        'Bayesian or unrestricted function-network inference. Failure of this model does not '
        'establish that structural information is intrinsically useless.', '',
        'The reference optimum is the fixed target-free subset, not necessarily the full 921-row '
        'archive or a global physical optimum. Full-source ceiling gaps and unmeasured posterior '
        'recommendation quality are reported separately in records.json. The primary metric uses '
        'only properties actually observed within the 20 counted experiments.', '',
        '## Evidence', '',
        '- DESIGN.md, SCIENTIFIC_SPEC.json, frozen/config.json and review_approval.json.',
        '- result/output/records.json, summary.json and pool_and_schedule.json.',
        '- result/output/episodes/: decisions committed before receipts, initial models, full histories and curves.',
        '- final_audit.json, trajectory_audit.json and POST_RUN_REVIEW.md.', '',
        'The authorized one-block study is complete. No automatic follow-on or replacement run is authorized.', '']
    (HERE/'FINDINGS.md').write_text('\n'.join(lines), encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,3,figsize=(13,4.8),sharex=True,constrained_layout=True)
    colors = ['#343434','#2474b5','#8cb8db','#bc421e','#d99b7f']
    for ax,fam in zip(axes,FAMILIES):
        for arm,label,color in zip(ARMS,LABELS,colors):
            curves = []
            for row in group(fam,arm):
                points = json.loads((output/row['trajectory_file']).read_text())['points']
                if [p['experiment_count'] for p in points] != list(range(1,21)):
                    raise ValueError('Full twenty-experiment trajectory required.')
                curves.append([p['normalized_simple_regret'] for p in points])
            ax.step(range(1,21),100*np.mean(curves,axis=0),where='post',color=color,
                    linestyle='--' if arm.endswith('shuffled') else '-',label=label,linewidth=1.7)
        ax.set_title(fam); ax.set_xlim(1,20); ax.set_ylim(bottom=0); ax.grid(alpha=.2)
        ax.set_xlabel('Synthesis/property experiment count\n(initialization included)')
    axes[0].set_ylabel('Confirmed regret (% pool target range)')
    handles,labels = axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=3,fontsize=9)
    fig.suptitle('Complete optimization at matched expensive-experiment counts',fontsize=14)
    fig.savefig(HERE/'experiment_count_trajectories.png',dpi=170)
    plt.close(fig)
    print(json.dumps({'episodes':len(records),'ceiling_diagnostics':ceiling,'numerical_diagnostics':numerical}))


if __name__ == '__main__':
    main()
