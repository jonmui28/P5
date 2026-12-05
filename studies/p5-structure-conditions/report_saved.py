"""Read verified complete episodes and frozen summaries; no new GP draws/fits."""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
REGIMES = ['proportional','distinct_scales']
RHOS = [0.,.5,1.]
LABELS = {'proportional':'Matching component scales','distinct_scales':'Different component scales'}


def read(path):
    return json.loads(Path(path).read_text())


def main():
    output = HERE/'result/output'
    final = read(HERE/'final_audit.json'); audit = read(HERE/'trajectory_audit.json')
    config = read(HERE/'frozen/config.json')
    if not final['all_checks_pass'] or audit['status'] != 'pass':
        raise ValueError('Both independent complete-study audits must pass.')
    records = read(output/'records.json'); summary = read(output/'summary.json')
    primary = read(output/'primary_contrasts.json')
    mechanisms = read(output/'mechanistic_known_covariance_diagnostics.json')
    diagnostics = read(output/'diagnostics.json')
    if len(records) != config['expected_episodes']:
        raise ValueError('Registered scientific cohort incomplete.')
    def mechanism(regime,rho):
        return float(np.mean([row['relative_mean_variance_reduction'] for row in mechanisms
                              if row['regime'] == regime and row['rho'] == rho]))
    def cell(regime,rho):
        return summary[regime][str(rho)]
    def interval(rho):
        return primary['contrasts'][f'distinct_scales/rho{rho}/joint-minus-composition']
    initial_contexts = {}
    for row in records:
        hist = read(output/row['history_file'])
        initial_contexts[(row['library_seed'],row['regime'],row['case_index'])] = (
            max(event['observed_y'] for event in hist['events'][:6]) == row['pool_max_evaluator_only'])
    ceiling = {'distinct_library_regime_start_contexts':len(initial_contexts),
        'initial_pool_optimum_contexts':sum(initial_contexts.values()),
        'terminal_pool_optimum_episodes':sum(row['terminal_confirmed_simple_regret'] == 0. for row in records),
        'complete_episodes':len(records),'budget_preserved':20,
        'scope':'No case excluded; duplicated coupling/policy controls are not independent libraries.'}
    (HERE/'ceiling_diagnostics.json').write_text(json.dumps(ceiling,indent=2)+'\n')
    reduced = [rho for rho in [.5,1.] if interval(rho)['approximate_simultaneous_interval'][1] < 0.]
    conclusion = ('The registered intervals support lower terminal regret for joint EI at '+
        ', '.join(f'rho={rho:g}' for rho in reduced)+' in the distinct-scale regime.' if reduced else
        'Neither registered interval establishes lower terminal regret for joint EI in this cohort.')
    lines = ['# When structural information helps: controlled Gaussian study', '',
        f"Locust job {final['job_id']} completed {len(records)} full optimization episodes across "
        f"{config['library_count']} independent generated GP libraries and {config['starts']} fixed "
        f"starts on a {config['pool_size']}-candidate domain. All {len(final['checks'])} artifact, "
        'source, resource and scheduler checks and the independent complete-trajectory audit passed.', '',
        '**Correlation alone is insufficient.** In the matched known-prior model, structure is '
        'redundant when its contribution has the same covariance pattern as the other property '
        'component and both outputs are observed together without measurement noise. This holds '
        'even at the strongest coupling. Different covariance patterns can make the observed '
        'structural component informative about properties of untested candidates.', '',
        conclusion+' Additional predictive information and improved terminal optimization remain '
        'separate conclusions; the complete results below preserve all null, adverse and saturated cases.', '',
        '## Controlled construction and observation rules', '',
        'The property is Y=z+u. Characterization is S_rho=rho*z+sqrt(1-rho^2)*v, '
        'where z, u and v are independent zero-mean Gaussian fields within each regime and v has '
        'the same covariance as z. Y is byte-identical across rho within each library/regime. '
        'The structural marginal law is identical across rho, although realized structural '
        'vectors and histograms differ. The same S is reused across covariance regimes; Y '
        'changes between regimes because u has a different spatial covariance.', '',
        'Component kernels are unit-variance Matérn 5/2: z length 0.12, u length 0.12 or 0.45. '
        'Each component includes the declared latent diagonal contribution 1e-10. Observation '
        'noise is zero; fields are never empirically centered or scaled. Pointwise prior '
        'correlation of S and Y is rho/sqrt(2) in both regimes. Thus a difference between regimes '
        'cannot be reduced to stronger same-point correlation.', '',
        'Both policies know the exact same marginal property prior and covariance parameters. '
        'Every episode contains twenty synthesis/property experiments, including six initial '
        'experiments. Joint EI receives the selected material\'s scalar characterization only '
        'after committing its experiment. No candidate-wide future characterization, extra '
        'confirmation, economic allocation, KG arm or learned spectral encoder is used.', '',
        '## Terminal optimization and conditional information', '',
        'Lower regret is better; a negative joint-minus-composition difference favors joint EI. '
        'Units are raw dimensionless GP-property units. Initial variance reduction is known-prior '
        'algebra at the six initial locations, averaged across starts. It is a mechanism diagnostic, '
        'not an isolated-action performance metric or advancement gate.', '',
        '| Component scales | Coupling rho | Initial property variance reduction | Composition EI regret | Joint EI regret | Joint − composition |',
        '|---|---:|---:|---:|---:|---:|']
    for regime in REGIMES:
        for rho in RHOS:
            c = cell(regime,rho)
            lines.append(f"| {LABELS[regime]} | {rho:g} | {100*mechanism(regime,rho):.3f}% | "
                f"{c['arms']['composition_ei']['mean_terminal_confirmed_simple_regret']:.6f} | "
                f"{c['arms']['joint_ei']['mean_terminal_confirmed_simple_regret']:.6f} | "
                f"{c['mean_joint_minus_composition_terminal_regret']:+.6f} |")
    lines += ['', 'The primary inferential family contains exactly the following two distinct-scale '
        'contrasts. Starts are first averaged within each independent field library. Twenty thousand '
        'shared whole-library bootstrap resamples preserve all cross-condition dependence; '
        'Bonferroni-adjusted percentile limits use quantiles 0.0125 and 0.9875. These are approximate '
        'simultaneous 95% intervals, not exact finite-sample guarantees.', '',
        '| Coupling rho | Mean terminal regret difference | Approximate simultaneous interval | Better / tied / worse libraries |',
        '|---|---:|---:|---:|']
    for rho in [.5,1.]:
        row = interval(rho); lo,hi = row['approximate_simultaneous_interval']
        counts = [row['negative_libraries'],row['tied_libraries'],row['positive_libraries']]
        lines.append(f"| {rho:g} | {row['mean']:+.6f} | [{lo:+.6f}, {hi:+.6f}] | "+' / '.join(map(str,counts))+' |')
    lines += ['', '## Controls, ceilings and complete trajectories', '',
        f"The recorded exact redundant-control trajectory identities total {len(diagnostics['control_trajectory_identities'])}. "
        'The independent verifier checks full Gaussian conditioning and every saved EI argmax, '
        'rather than treating a hardcoded identity as performance evidence. Shared forecast blobs '
        'deduplicate identical float64 arrays only; every episode runs and records its own receipts.', '',
        f"{ceiling['initial_pool_optimum_contexts']}/{len(initial_contexts)} distinct initial contexts "
        f"already contain the pool optimum, and {ceiling['terminal_pool_optimum_episodes']}/{len(records)} "
        'terminal outcomes attain it. All these cases are retained. The twenty-experiment horizon '
        'and candidate domain remain unchanged after outcomes.', '',
        '![Complete optimizer trajectories and controlled information conditions](structure_conditions.png)', '',
        'Curves include all initialization and adaptive experiments. Means give equal weight to '
        'starts within each library and then to libraries. Curve panels are descriptive; only '
        'the two registered terminal contrasts have the intervals shown.', '',
        '## What this does and does not identify', '',
        'Within this known Gaussian model, zero conditional cross-covariance between untested '
        'properties and acquired characterization, given the observed properties, means the '
        'additional characterization cannot change the objective posterior. Nonzero conditional '
        'cross-covariance can reduce predictive uncertainty by revealing components with different '
        'spatial behavior. Whether that changes useful decisions by experiment twenty is tested '
        'by the full episodes, rather than inferred from correlation or predictive variance alone.', '',
        'This is an explicit scalar mechanism benchmark, not physically calibrated XRD, a test '
        'of learning a spectral representation from six labels, or independent experimental '
        'validation. Known covariance parameters, noiseless co-location and a finite domain are '
        'essential assumptions. Proportional-kernel redundancy here does not rule out benefits '
        'from learning unknown parameters, different observation locations, nonlinear mappings '
        'or other real material processes. No universal necessary-and-sufficient dataset condition '
        'or empirical correlation threshold is established.', '',
        '## Evidence', '',
        '- DESIGN.md, SCIENTIFIC_SPEC.json, review_approval.json and frozen/config.json.',
        '- result/output/primary_contrasts.json, summary.json and records.json.',
        '- result/output/source_fields_index_before_episodes.json and evaluator_only/: sealed fields and innovations.',
        '- result/output/episodes/ and vector_store/: pre-query commitments, full histories and float64 forecasts.',
        '- trajectory_audit.json, final_audit.json and POST_RUN_REVIEW.md.', '',
        'The one authorized scientific study block is complete; further scientific execution does not follow automatically.', '']
    (HERE/'FINDINGS.md').write_text('\n'.join(lines),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes = plt.subplots(2,2,figsize=(11,8.6),constrained_layout=True)
    for ax,regime in zip(axes[0],REGIMES):
        for arm,label,color in [('composition_ei','Composition EI','#343434'),('joint_ei','Joint EI','#2474b5')]:
            selected = [row for row in records if row['regime']==regime and row['rho']==1. and row['arm']==arm]
            curves = []
            for row in selected:
                points = read(output/row['trajectory_file'])['points']
                if [p['experiment_count'] for p in points] != list(range(1,21)):
                    raise ValueError('Complete twenty-experiment curve required.')
                curves.append([p['simple_regret'] for p in points])
            ax.step(range(1,21),np.mean(curves,axis=0),where='post',color=color,label=label,linewidth=1.8)
        ax.set_title(LABELS[regime]+'; coupling rho=1')
        ax.set_xlabel('Synthesis/property experiment count');ax.set_ylabel('Confirmed simple regret')
        ax.set_xlim(1,20);ax.set_ylim(bottom=0);ax.grid(alpha=.2);ax.legend(fontsize=9)
    for regime,color,style in [('proportional','#777777','--'),('distinct_scales','#2474b5','-')]:
        axes[1,0].plot(RHOS,[100*mechanism(regime,rho) for rho in RHOS],style+'o',color=color,label=LABELS[regime])
        axes[1,1].plot(RHOS,[cell(regime,rho)['mean_joint_minus_composition_terminal_regret'] for rho in RHOS],style+'o',color=color,label=LABELS[regime])
    for rho in [.5,1.]:
        row=interval(rho);lo,hi=row['approximate_simultaneous_interval']
        axes[1,1].errorbar([rho],[row['mean']],yerr=[[row['mean']-lo],[hi-row['mean']]],fmt='none',ecolor='#2474b5',capsize=5)
    axes[1,0].set_title('Additional predictive information at initialization')
    axes[1,0].set_ylabel('Mean property variance reduction (%)');axes[1,0].set_ylim(bottom=0)
    axes[1,1].set_title('Primary terminal optimization comparisons')
    axes[1,1].set_ylabel('Joint minus composition terminal regret');axes[1,1].axhline(0,color='black',linewidth=.8)
    for ax in axes[1]:
        ax.set_xlabel('Structural coupling rho');ax.set_xticks(RHOS);ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Controlled structural information: correlation, prediction and optimization',fontsize=14)
    fig.savefig(HERE/'structure_conditions.png',dpi=170);plt.close(fig)
    print(json.dumps({'episodes':len(records),'independent_libraries':config['library_count'],
                      'ceiling_diagnostics':ceiling,'primary_conclusion':conclusion}))


if __name__ == '__main__':
    main()
