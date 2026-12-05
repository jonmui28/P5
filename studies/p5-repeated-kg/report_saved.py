"""Report completed full-budget episodes and plot saved cost trajectories only."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ARMS = ['composition_ei', 'paired_ei_intact', 'paired_ei_shuffled', 'repeated_kg_intact', 'repeated_kg_shuffled']
LABELS = ['Composition EI', 'Paired EI, intact', 'Paired EI, shuffled', 'Repeated KG, intact', 'Repeated KG, shuffled']


def family(name):
    if name.startswith('measured-'):
        return 'Measured FeCoNi'
    return 'Clean synthetic' if name.endswith('-clean') else 'Leading-signal synthetic'


def main():
    output = HERE / 'result/output'
    config = json.loads((HERE / 'frozen/config.json').read_text())
    final = json.loads((HERE / 'final_audit.json').read_text())
    verified = json.loads((HERE / 'trajectory_audit.json').read_text())
    if not final['all_checks_pass'] or verified['status'] != 'pass':
        raise ValueError('Both source/resource and independent trajectory audits must pass.')
    records = json.loads((output / 'records.json').read_text())
    ranges = verified['evaluator_pool_ranges']
    starting_contexts = {}
    for record in records:
        history = json.loads((output/record['history_file']).read_text())
        initial_best = max(event['observed_y'] for event in history['events'][:6])
        starting_contexts[(record['dataset'], record['case_index'])] = abs(initial_best-ranges[record['dataset']]['maximum']) <= 1e-12
    terminal_hits = {arm: sum(record['terminal_confirmed_simple_regret'] <= 1e-12 for record in records if record['arm'] == arm) for arm in ARMS}
    numerical = verified['kg_numerical_diagnostics_by_episode']
    numerical_summary = {
        'KG_episodes': len(numerical),
        'registered_KG_decisions': sum(record['kg_recomputations'] for record in records),
        'all_action_gains_exact_zero': sum(item['all_action_gains_exact_zero'] for item in numerical.values()),
        'selected_score_exact_ties': sum(item['selected_score_exact_ties'] for item in numerical.values()),
        'first_audit_agreements': sum(item['first_larger_fantasy_audit_agreement'] is True for item in numerical.values()),
        'first_audit_disagreements': sum(item['first_larger_fantasy_audit_agreement'] is False for item in numerical.values()),
        'scope': 'Numerical estimation/tie diagnostics, not isolated-action performance metrics'}
    (HERE/'numerical_summary.json').write_text(json.dumps(numerical_summary, indent=2)+'\n')
    (HERE/'ceiling_diagnostics.json').write_text(json.dumps({
        'unique_starting_contexts': len(starting_contexts),
        'initial_optimum_contexts': sum(starting_contexts.values()),
        'terminal_optimum_episodes_by_arm': terminal_hits,
        'primary_horizon_unchanged': True,
        'scope': 'Saved complete-episode ceiling checks only; no new fitting or policy selection'}, indent=2)+'\n')
    families = ['Clean synthetic', 'Leading-signal synthetic', 'Measured FeCoNi']
    prices = [.01, .25]
    def group(fam, price, arm):
        return [r for r in records if family(r['dataset']) == fam and r['xrd_price'] == price and r['arm'] == arm]
    def mean(fam, price, arm, key, normalized=False):
        rows = group(fam, price, arm)
        return float(np.mean([r[key]/ranges[r['dataset']]['range'] if normalized else r[key] for r in rows]))
    def effect(fam, price, first, second):
        return mean(fam, price, first, 'terminal_confirmed_simple_regret', True)-mean(fam, price, second, 'terminal_confirmed_simple_regret', True)
    lines = ['# Full-budget repeated cost-aware KG findings', '',
        f"Locust job {final['job_id']} completed with {len(records)} complete optimization episodes. "
        f"All {len(final['checks'])} source/input/output/resource checks and the independent "
        f"audit of {verified['verified_full_episodes']} complete trajectories passed.", '',
        '**The primary endpoint is ceiling-limited.** Composition EI, intact paired EI '
        'and intact repeated KG all reach zero terminal pool regret in every registered '
        'episode. Paired EI with shuffled spectra also reaches zero throughout; shuffled '
        'KG misses the optimum in four synthetic episodes. These results do not establish '
        'a terminal KG advantage or statistical equivalence of the policies.', '',
        f"None of the {len(starting_contexts)} distinct dataset/start contexts initially "
        'contained the pool optimum, so the terminal ties arose after paid sequential '
        'optimization. The 49-row pool and full budget nevertheless leave little '
        'terminal discrimination. The registered budget and endpoint are preserved; '
        'earlier points on the curves are not substituted as a new primary horizon.', '',
        f"Each episode uses {config['pool_size']} target-free candidate rows, six initial property observations "
        f"and total measurement-cost cap {config['total_budget']}. There are {config['starts']} fixed "
        'starts per dataset, three clean and three leading-signal source-conditioned synthetic '
        'datasets, and one reused measured FeCoNi archive. Every scan/property observation is paid; '
        'the KG controller recomputes after each receipt, followed only by its registered charged closing assay.', '',
        '## Primary terminal regret comparisons', '',
        'Values below are differences in terminal confirmed best-observed simple regret, '
        'expressed as percentage points of each finite pool\'s target range. Negative favors '
        'the first named policy. Equal-sized starts are averaged within each dataset, and '
        'the three synthetic seed means receive equal weights. Raw mT and synthetic units '
        'are not pooled. These are descriptive conditional results, with no physical-population intervals.', '',
        '| Dataset family | XRD price | KG intact − composition | KG intact − paired EI intact | KG intact − KG shuffled | Paired EI intact − shuffled |',
        '|---|---:|---:|---:|---:|---:|']
    comparison_data = []
    for fam in families:
        for price in prices:
            values = [effect(fam, price, 'repeated_kg_intact', 'composition_ei'),
                      effect(fam, price, 'repeated_kg_intact', 'paired_ei_intact'),
                      effect(fam, price, 'repeated_kg_intact', 'repeated_kg_shuffled'),
                      effect(fam, price, 'paired_ei_intact', 'paired_ei_shuffled')]
            lines.append(f'| {fam} | {price:.2f} | '+' | '.join(f'{100*v:+.3f}' for v in values)+' |')
            comparison_data.append({'family': fam, 'price': price, 'normalized_terminal_regret_deltas': values})
    lines += ['', '## Terminal outcomes and actual measurement allocation', '',
        '| Family | XRD price | Policy | Mean regret (% pool range) | Property count | XRD count | Unused cost |',
        '|---|---:|---|---:|---:|---:|---:|']
    for fam in families:
        for price in prices:
            for arm, label in zip(ARMS, LABELS):
                lines.append(f"| {fam} | {price:.2f} | {label} | "
                    f"{100*mean(fam,price,arm,'terminal_confirmed_simple_regret',True):.3f} | "
                    f"{mean(fam,price,arm,'property_count'):.2f} | {mean(fam,price,arm,'xrd_count'):.2f} | "
                    f"{mean(fam,price,arm,'unused'):.3f} |")
    lines += ['', '## Measured archive in native units', '',
        '| XRD price | Policy | Terminal confirmed regret (mT) |', '|---|---|---:|']
    for price in prices:
        for arm, label in zip(ARMS, LABELS):
            lines.append(f"| {price:.2f} | {label} | {mean('Measured FeCoNi',price,arm,'terminal_confirmed_simple_regret'):.6f} |")
    lines += ['', '## Numerical and cost-resolution limitations', '',
        f"Across {numerical_summary['registered_KG_decisions']} registered KG decisions, "
        f"{numerical_summary['all_action_gains_exact_zero']} have every legal action's finite-fantasy gain estimate exactly zero. "
        f"There are {numerical_summary['selected_score_exact_ties']} selected-score ties. "
        'The registered cost/index tie rule still executes the policy, but scanning '
        'therefore cannot be interpreted as evidence that every purchased scan had '
        'positive information value. Estimated zero is not proof of zero exact value.', '',
        f"The independent larger-fantasy ranking agrees at the first decision in "
        f"{numerical_summary['first_audit_agreements']}/{len(numerical)} KG episodes. "
        'Only the first decision was audited at the larger fantasy count; this does '
        'not establish precision of late-stage near-zero rankings. No action or '
        'result was replaced by the audit.', '',
        'At XRD price 0.01, buying every spectrum in the 49-row pool costs 0.49, '
        'which fits inside the 0.50 remainder left after twenty property assays. '
        'Both cheap KG arms therefore buy all 49 spectra while still buying twenty '
        'properties. This regime does not impose a property-count opportunity cost '
        'for those extra scans. The more expensive regime changes that tradeoff.', '',
        '## Full cost trajectories', '',
        '![Full-budget confirmed regret versus cumulative total cost](cost_trajectories.png)', '',
        'The curves use stepwise saved confirmed outcomes at actual paid costs. '
        'XRD-only purchases do not invent an immediate confirmed property gain. '
        'Unused fractions carry the final confirmed outcome to the cost cap. '
        'Lines are conditional means over the fixed starts/source seeds, not confidence bands.', '',
        '## Scope and interpretation', '',
        'The primary reference optimum is the declared target-free finite candidate pool, '
        'not the full 921-row archive. Full-source ceiling gaps are reported separately '
        'as context in records.json. Two starts and source-conditioned synthetic seeds '
        'are a resource-bounded pilot, not independent physical validation.', '',
        'The XRD prices are sensitivity assumptions. The structured policies use a frozen '
        'initial two-PC encoder, empirical kernel parameters and a conditional-network '
        'mixture with paid-history updates. A fixed 1e-8 latent source-score covariance '
        'residual is added once at initially unobserved nodes; it is not physical noise. '
        'Property-only structured actions require a previously observed spectrum. '
        'This is approximate constrained repeated KG, not fully Bayesian or unrestricted KG.', '',
        'KG versus paired EI changes both the acquisition criterion and the ability to '
        'allocate standalone scans, so that contrast is a repeated-policy increment, '
        'not an isolated causal effect of scan allocation. The fixed within-pool '
        'shuffle preserves the spectral multiset while disturbing its assignment to '
        'composition/property rows. A single shuffle is not a population null.', '',
        'All results are complete-budget outcomes. No single-additional-measurement '
        'performance metric or advancement gate is used. Unmeasured recommendation '
        'quality remains separate from confirmed performance. No further job follows automatically.', '',
        '## Evidence', '',
        '- `DESIGN.md`, `SCIENTIFIC_SPEC.json`, `frozen/config.json`, `review_approval.json`.',
        '- `result/output/records.json`, `summary.json`, `pool_and_schedule.json`.',
        '- `result/output/episodes/`: paid receipts, decisions, model commitments and full histories.',
        '- `final_audit.json` and `trajectory_audit.json`.', '']
    (HERE / 'FINDINGS.md').write_text('\n'.join(lines), encoding='utf-8')
    (HERE / 'terminal_comparisons.json').write_text(json.dumps(comparison_data, indent=2)+'\n')
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return
    grid_ticks = np.arange(int(round(config['total_budget']*100))+1)
    fig, axes = plt.subplots(3, 2, figsize=(11, 10), sharex=True, constrained_layout=True)
    colors = ['#343434', '#2474b5', '#8cb8db', '#bc421e', '#d99b7f']
    for row, fam in enumerate(families):
        for col, price in enumerate(prices):
            ax = axes[row, col]
            for arm, label, color in zip(ARMS, LABELS, colors):
                curves = []
                for item in group(fam, price, arm):
                    curve = json.loads((output/item['trajectory_file']).read_text())['points']
                    costs = np.array([p['cumulative_cost_ticks'] for p in curve], int)
                    values = np.array([p['simple_regret'] for p in curve], float)/ranges[item['dataset']]['range']
                    positions = np.searchsorted(costs, grid_ticks, side='right')-1
                    selected = np.full(len(grid_ticks), np.nan)
                    valid = positions >= 0
                    selected[valid] = values[positions[valid]]
                    curves.append(selected)
                array = np.array(curves)
                valid = np.any(np.isfinite(array), axis=0)
                average = np.full(len(grid_ticks), np.nan)
                average[valid] = np.nanmean(array[:, valid], axis=0)
                ax.plot(grid_ticks/100, 100*average, color=color,
                        linestyle='--' if arm.endswith('shuffled') else '-', label=label, linewidth=1.7)
            ax.set_title(f'{fam}; XRD cost {price:.2f}')
            ax.set_xlim(0, config['total_budget'])
            ax.set_ylim(bottom=0)
            ax.grid(alpha=.2)
            if col == 0:
                ax.set_ylabel('Confirmed regret (% pool range)')
            if row == 2:
                ax.set_xlabel('Cumulative measurement cost (property assay = 1)')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncol=3, fontsize=9)
    fig.suptitle('Full-budget optimization: paid, confirmed outcomes', fontsize=15)
    fig.savefig(HERE/'cost_trajectories.png', dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    main()
