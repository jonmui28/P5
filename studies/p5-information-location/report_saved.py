"""Report only audited, sealed information-location episodes and summaries."""
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
ARMS=['composition_ei','joint_near','joint_far','joint_null']
LABELS=['Composition EI','Information in prior-promising A','Information in other region B','Independent null information']
COLORS=['#343434','#2474b5','#c35827','#999999']


def read(path):return json.loads(Path(path).read_text())


def main():
    output=HERE/'result/output'
    final=read(HERE/'final_audit.json');audit=read(HERE/'trajectory_audit.json');config=read(HERE/'frozen/config.json')
    if not final['all_checks_pass'] or audit['status']!='pass':
        raise ValueError('Both completed artifact/source and independent trajectory audits required.')
    records=read(output/'records.json');summary=read(output/'summary.json');primary=read(output/'primary_contrasts.json')
    mechanics=read(output/'initial_known_covariance_diagnostics.json')
    if len(records)!=config['expected_episodes']:raise ValueError('Incomplete registered cohort.')
    def contrast(comparator):return primary['contrasts']['joint_near-minus-'+comparator]
    means=summary['arms']
    near_comp=contrast('composition_ei');near_far=contrast('joint_far')
    benefit=near_comp['approximate_simultaneous_interval'][1]<0
    location=near_far['approximate_simultaneous_interval'][1]<0
    if benefit and location:
        conclusion='Both registered contrasts support a mean terminal advantage for information in the prior-promising region.'
    elif benefit:
        conclusion='Information in the prior-promising region improves on composition EI, but its advantage over information elsewhere remains unresolved.'
    elif location:
        conclusion='Information placement changes the terminal comparison, but improvement over composition EI is not established.'
    else:
        conclusion='The registered comparisons do not establish the claimed location-specific terminal optimization benefit.'
    contexts={};optima={}
    for row in records:
        history=read(output/row['history_file'])
        contexts[(row['library_seed'],row['case_index'])]=max(event['observed_y'] for event in history['events'][:6])==row['pool_max_evaluator_only']
        optima[row['library_seed']]=row['actual_optimum_region_evaluator_only']
    ceiling={'unique_library_start_contexts':len(contexts),'initial_optimum_contexts':sum(contexts.values()),
        'terminal_optimum_episodes_by_arm':{arm:means[arm]['optimum_found'] for arm in ARMS},
        'independent_libraries_with_optimum_in_A':sum(value==0 for value in optima.values()),
        'independent_libraries_with_optimum_in_B':sum(value==1 for value in optima.values()),
        'all_registered_libraries_retained':True,'registered_horizon_preserved':20}
    (HERE/'ceiling_and_region_diagnostics.json').write_text(json.dumps(ceiling,indent=2)+'\n')
    def gain(variant):
        return float(np.mean([row['relative_mean_initial_variance_reduction'] for row in mechanics if row['source_variant']==variant]))
    lines=['# Does structural information help when it concerns promising materials?','',
        f"Locust job {final['job_id']} completed {len(records)} full optimization episodes across "
        f"{config['library_count']} independent generated libraries, {config['starts']} fixed mirrored "
        f"initialization{'s' if config['starts'] != 1 else ''} "
        f"and {config['pool_size']} candidates. All {len(final['checks'])} source/artifact/resource/scheduler "
        'checks and the independent complete source/trajectory/statistical audit passed.','',
        '**'+conclusion+'**','',
        '## Controlled intervention','',
        'The candidate domain contains two independent, symmetric regions A and B. Both have the same '
        'local Matérn 5/2 component kernels (lengths 0.12 and 0.45, unit component variance and a '
        'declared 1e-10 latent diagonal). The known property mean is +1 in A and 0 in B, fixed before '
        'any field is drawn. Every arm shares the exact realized property landscape Y=m+z+u, '
        'the same correct property prior and exactly twenty synthesis/property experiments.','',
        'Near characterization reveals z in A and independent v in B. Far characterization reverses '
        'those assignments. The null channel uses independent v in both regions. All structural '
        'channels have the same full marginal Gaussian process law. Their realized arrays need not '
        'have identical histograms. Six mirrored initial observations, three per region, match the '
        'initial global variance reduction for Near and Far. Equal information is not imposed after '
        'adaptive histories diverge. Structure arrives only after committing the selected material.','',
        f"The mean initial global property-variance reductions are {100*gain('near'):.3f}% for Near, "
        f"{100*gain('far'):.3f}% for Far and {100*gain('null'):.3f}% for Null. "
        'These are known-prior mechanism calculations, not isolated-step performance metrics or gates.','',
        '## Registered terminal outcomes','',
        'Regret is relative to the full declared finite-pool optimum after experiment twenty. '
        'Values are raw dimensionless GP-property units. Starts are averaged within each library, '
        'then libraries receive equal weight.','',
        '| Policy | Mean terminal confirmed regret | Pool optimum found / episodes | Mean experiments in A / B |',
        '|---|---:|---:|---:|']
    for arm,label in zip(ARMS,LABELS):
        row=means[arm]
        lines.append(f"| {label} | {row['mean_terminal_confirmed_simple_regret']:.6f} | "
            f"{row['optimum_found']} / {row['episodes']} | {row['mean_A_experiments']:.3f} / {20-row['mean_A_experiments']:.3f} |")
    lines+=['','Negative differences favor Near. The two registered comparisons form one family; '
        '20,000 shared whole-library paired bootstrap resamples and Bonferroni percentile limits '
        '(0.0125,0.9875) give approximate simultaneous 95% intervals. Both upper bounds must be '
        'below zero to support the prespecified claim of a location-specific mean optimization gain.','',
        '| Comparison | Mean terminal regret difference | Approximate simultaneous interval | Better / tied / worse libraries |',
        '|---|---:|---:|---:|']
    for comparator,label in [('composition_ei','Near − composition'),('joint_far','Near − Far')]:
        row=contrast(comparator);lo,hi=row['approximate_simultaneous_interval']
        counts=[row['negative_libraries'],row['tied_libraries'],row['positive_libraries']]
        lines.append(f"| {label} | {row['mean']:+.6f} | [{lo:+.6f},{hi:+.6f}] | "+' / '.join(map(str,counts))+' |')
    lines+=['','## Region outcomes and complete trajectories','',
        f"The realized optimum is in A in {ceiling['independent_libraries_with_optimum_in_A']} libraries "
        f"and in B in {ceiling['independent_libraries_with_optimum_in_B']}. All are retained; the prior "
        'promising-region label is never redefined using the realized optimum. ', '',
        f"{ceiling['initial_optimum_contexts']}/{len(contexts)} distinct initial contexts contain the pool optimum. "
        'All ceilings, nulls, adverse outcomes and fixed starts remain in the registered analysis. '
        'Independent libraries, rather than arms or repeated starts, are the inferential units.','',
        '![Full twenty-experiment trajectories, initial information and terminal contrasts](information_location.png)','',
        'Curves and experiment allocations are descriptive complete-episode context. They do not '
        'replace the terminal endpoint or select a favorable earlier horizon. Region-specific '
        'subgroup outcomes, if inspected, remain exploratory and cannot replace the registered cohort.','',
        '## Scope of the conclusion','',
        'This study isolates the assignment of useful characterization to a prior-promising region '
        'within a correctly specified known-prior Gaussian model. It holds the target realization, '
        'structural marginal law, observation budget and initialization fixed. Adaptive sampling '
        'can change how much useful structural information is actually collected; that is part of '
        'the policy response to information placement, not an additional matched-history invariant.','',
        'The known regional mean, independent blocks, noiseless scalar readouts, fixed kernels and '
        'fixed initialization are deliberate mechanism assumptions. This is not calibrated XRD, '
        'learned-representation evidence, measured-material validation or universal sufficient '
        'conditions for structural usefulness. An inconclusive comparison does not prove that '
        'information location or structural BO is generally ineffective.','',
        '## Evidence','',
        '- DESIGN.md, SCIENTIFIC_SPEC.json, review_approval.json and frozen/config.json.',
        '- result/output/summary.json, primary_contrasts.json, records.json and sealed evaluator fields.',
        '- result/output/episodes/ and vector_store/: pre-query commitments, full histories and float64 forecasts.',
        '- trajectory_audit.json, final_audit.json, POST_RUN_REVIEW.md and DESIGN_INTERPRETATION.md.','',
        'The single authorized scientific block is complete; no automatic further start follows.','']
    (HERE/'FINDINGS.md').write_text('\n'.join(lines),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(11.5,8.5),constrained_layout=True)
    ax=axes[0,0]
    for arm,label,color in zip(ARMS,LABELS,COLORS):
        curves=[]
        for row in records:
            if row['arm']!=arm:continue
            points=read(output/row['trajectory_file'])['points']
            if [point['experiment_count'] for point in points]!=list(range(1,21)):
                raise ValueError('Complete twenty-experiment trajectory required.')
            curves.append([point['simple_regret'] for point in points])
        ax.step(range(1,21),np.mean(curves,axis=0),where='post',color=color,
            linestyle='--' if arm=='joint_null' else '-',label=label,linewidth=1.7)
    ax.set_title('Complete confirmed optimization trajectories');ax.set_xlabel('Synthesis/property experiment count')
    ax.set_ylabel('Confirmed simple regret');ax.set_xlim(1,20);ax.set_ylim(bottom=0);ax.grid(alpha=.2);ax.legend(fontsize=8)
    ax=axes[0,1]
    ax.bar(['Near','Far','Null'],[100*gain(v) for v in ['near','far','null']],color=[COLORS[1],COLORS[2],COLORS[3]])
    ax.set_title('Matched initial global information');ax.set_ylabel('Initial mean property variance reduction (%)');ax.grid(axis='y',alpha=.2)
    ax=axes[1,0]
    for pos,(comparator,label) in enumerate([('composition_ei','Near − composition'),('joint_far','Near − Far')]):
        row=contrast(comparator);lo,hi=row['approximate_simultaneous_interval']
        ax.hlines(pos,lo,hi,color=COLORS[1],linewidth=2);ax.plot(row['mean'],pos,'o',color=COLORS[1])
        ax.plot([lo,hi],[pos,pos],'|',color=COLORS[1],markersize=10)
    ax.axvline(0,color='black',linewidth=.8);ax.set_yticks([0,1],['Near − composition','Near − Far']);ax.set_ylim(-.6,1.6)
    ax.set_title('Primary count-20 comparisons');ax.set_xlabel('Terminal regret difference (negative favors Near)');ax.grid(axis='x',alpha=.2)
    ax=axes[1,1];positions=np.arange(len(ARMS));a=[means[arm]['mean_A_experiments'] for arm in ARMS]
    ax.bar(positions,a,label='Region A',color='#2474b5');ax.bar(positions,20-np.array(a),bottom=a,label='Region B',color='#c3c3c3')
    ax.set_xticks(positions,['Composition','Near','Far','Null']);ax.set_ylim(0,20);ax.set_ylabel('Mean experiments (initialization included)')
    ax.set_title('Actual regional experiment allocation');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
    fig.suptitle('Where structural information applies: controlled full-episode comparison',fontsize=14)
    fig.savefig(HERE/'information_location.png',dpi=170);plt.close(fig)
    print(json.dumps({'episodes':len(records),'independent_libraries':config['library_count'],'conclusion':conclusion,'region_and_ceiling_diagnostics':ceiling}))


if __name__=='__main__':main()
