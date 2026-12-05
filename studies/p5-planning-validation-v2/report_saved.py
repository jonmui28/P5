"""Interpret independently audited saved outputs; no GP draws or fits."""
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
ARMS=['composition_ei','joint_near_ei','composition_rollout','joint_near_rollout']
LABELS=['Composition EI','Near structure + EI','Composition rollout','Near structure + rollout']

def read(path):return json.loads(Path(path).read_text())
def save(name,text):(HERE/name).write_text(text,encoding='utf-8')

def validation_report():
    final=read(HERE/'validation_final_audit.json');audit=read(HERE/'validation_audit.json')
    if not final['all_checks_pass']:raise ValueError('Completed validation artifact checks required.')
    if audit['status'] not in {'pass','not_passed'}:raise ValueError('Independent numerical audit required.')
    root=HERE/'validation_result/output';summary=read(root/'validation_summary.json')
    if audit['status']=='not_passed' and not audit.get('audit_integrity_verified'):
        raise ValueError('A numerical nonpass must still have a verified integrity audit.')
    passed=audit['status']=='pass'
    if passed and not audit['all_numerical_checks_pass']:raise ValueError('Contradictory numerical certificate.')
    lines=['# Revised planning numerical validation','',
        f"Locust job {final['job_id']} completed the reviewed numerical stage. "
        f"Independent outcome: **{'PASS' if passed else 'NOT PASSED'}**. "
        'This is numerical method validation, not a scientific optimization-efficacy result.','',
        f"Chosen production fidelity: {summary.get('chosen_fantasies')}; projected independent "
        f"scientific libraries: {summary.get('chosen_library_count')}. "
        f"Recorded stop reason: `{summary.get('stop_reason')}`.",'',
        'The procedure preserves the full twenty-experiment objective. It analytically integrates '
        'the last hypothetical receipt, while the actual twentieth synthesis/property experiment '
        'is still observed. Thirty-two independent antithetic pairs form each integration block. '
        'Development and held-out fields are separate, and fidelity selection precedes held-out access.','',
        'Each comparison uses independent broad/fine reference nomination and a separate paired '
        'validation stream. The allowed final-utility loss upper bound is0.01. Three predeclared '
        'sample looks use one-sided Student-t Bonferroni adjustment across comparisons and looks. '
        'Only complete registered pair/block prefixes can certify a pass.','',
        '| Set | Model / observed count | Fidelity | First certified fantasies, or final look | Mean reference loss | Adjusted upper | Certified |',
        '|---|---|---:|---:|---:|---:|---|']
    for group in ['development','heldout']:
        for item in summary.get(group,[]):
            state=read(root/item['path']);certifications=state.get('certifications',{})
            if not state.get('looks'):continue
            last=state['looks'][-1]
            for fidelity,interval in last['comparisons'].items():
                certified=certifications.get(str(fidelity),certifications.get(fidelity))
                value=certified or interval
                lines.append(f"| {group} | {state['model']} / {state['observed_count']} | {fidelity} | "
                    f"{value['fantasies']} | {value['mean_reference_minus_production']:.6f} | "
                    f"{value['upper']:.6f} | {'yes' if certified else 'no'} |")
    lines.extend(['',f"Completed held-out contexts: {len(summary.get('heldout',[]))} of8. "
        'All failed and unrun contexts remain in the record; no alternate fidelity is tested '
        'after the held-out selection seal.','',
        'The reference is itself finite and approximate. Passing these registered contexts '
        'does not prove exhaustive action optimality, uniform accuracy over every possible '
        'history, or a full-episode policy-error bound. No measured-XRD or physical-material '
        'transfer claim follows.','',
        'Evidence: validation_audit.json, validation_final_audit.json, frozen_validation/, '
        'validation_result/output/validation_summary.json and its complete block, pair-loss, '
        'development commitments, any selection seal actually produced, and retained audited-branch records.',''])
    if summary.get('chosen_fantasies') is None:
        lines.extend(['No selection seal was created because the workflow stopped during development; held-out contexts remained unopened.',''])
    save('VALIDATION_FINDINGS.md','\n'.join(lines))
    return summary,audit,final

def science_report(validation,validation_audit,validation_final):
    final=read(HERE/'science_final_audit.json');audit=read(HERE/'science_audit.json')
    if not final['all_checks_pass'] or audit['status']!='pass':raise ValueError('Both independent scientific audits required.')
    root=HERE/'science_result/output';records=read(root/'records.json');summary=read(root/'summary.json')
    primary=read(root/'primary_contrasts.json');config=read(HERE/'frozen_science/science_config.json')
    if len(records)!=config['expected_episodes']:raise ValueError('Incomplete registered cohort.')
    supported=primary['both_registered_worthwhile_effects_supported']
    conclusion=('Both registered comparisons support the specified worthwhile combined policy-and-information gain.' if supported else
        'The registered comparisons do not establish the specified worthwhile combined policy-and-information gain.')
    arm_table=[];optimum_regions={};initial_optima={};curves={arm:[] for arm in ARMS}
    for arm,label in zip(ARMS,LABELS):
        rows=[row for row in records if row['arm']==arm]
        mean=summary['arms'][arm]['mean_terminal_confirmed_simple_regret']
        hits=sum(row['terminal_confirmed_simple_regret']==0. for row in rows)
        arm_table.append(f'| {label} | {mean:.6f} | {hits}/{len(rows)} |')
        for row in rows:
            trajectory=read(root/row['trajectory_file'])
            curves[arm].append([item['confirmed_simple_regret'] for item in trajectory])
            seed=row['library_seed']
            if seed not in optimum_regions:
                with np.load(root/row['evaluator_field_file'],allow_pickle=False) as archive:target=archive['y']
                optimum_regions[seed]='A' if int(np.argmax(target))<351 else 'B'
                history=read(root/row['history_file'])
                initial_optima[seed]=max(event['observed_y'] for event in history['events'][:6])==float(target.max())
    lines=['# Full-horizon planning and structural information: final findings','',
        f"Locust validation job {validation_final['job_id']} was followed by scientific job {final['job_id']}. "
        f"The scientific study completed {len(records)} full episodes over {config['library_count']} independent "
        f"generated libraries and702candidates, using {config['stage_binding']['chosen_fantasies']} production fantasies. "
        'Each episode used exactly twenty synthesis/property experiments, including six initialization experiments.','',
        '**'+conclusion+'**','',
        '| Policy | Mean terminal confirmed simple regret | Finite-pool optima found |',
        '|---|---:|---:|',*arm_table,'',
        'The two primary differences below favor structured rollout when negative. '
        'The registered worthwhile threshold isÃ¢Ë†â€™0.05 native GP-property units. Both adjusted '
        'upper endpoints must be strictly belowÃ¢Ë†â€™0.05 for the combined claim. Whole-library '
        'paired bootstrap intervals use20000shared resamples and Bonferroni percentile '
        'limits0.0125/0.9875, with approximate simultaneous95%coverage.','',
        '| Primary difference | Mean | Approximate simultaneous interval | Worthwhile gain supported |',
        '|---|---:|---|---|']
    for key,row in primary['contrasts'].items():
        lower,upper=row['approximate_simultaneous_interval']
        lines.append(f"| {key} | {row['mean']:.6f} | [{lower:.6f}, {upper:.6f}] | "
            f"{'yes' if row['registered_worthwhile_effect_supported'] else 'no'} |")
    lines.extend(['',
        f"The actual optimum lies in A in {sum(region=='A' for region in optimum_regions.values())} libraries "
        f"and in B in {sum(region=='B' for region in optimum_regions.values())}. All were retained. "
        f"{sum(initial_optima.values())}/{len(initial_optima)} unique initial contexts already contained the optimum. "
        'Arms and repeated hypothetical futures are not independent scientific samples.','',
        '![Complete experiment-count trajectories and primary terminal comparisons](planning_results.png)','',
        'Curves show complete episodes as secondary context, without choosing an earlier favorable endpoint. '
        'The four-arm means and policy-by-information interaction are descriptive; the two primaries '
        'do not uniquely establish an EI-specific mechanism or superiority over every baseline.','',
        'All arms share the exact realized target and correct known property prior. Structural information '
        'is observed only after selecting the counted material. The synthetic law, regional mean gap, '
        'noiseless scalar structure, fixed initialization and known hyperparameters limit inference. '
        'This study does not identify universal dataset-only sufficient conditions or validate raw-spectrum '
        'representation learning or measured-material transfer. A negative approximate rollout result '
        'does not bound the value of an optimal information-using policy.','',
        'The preceding failed planning preflight is preserved separately. Revised numerical validation '
        'and its finite-context limitations are in VALIDATION_FINDINGS.md. No economics, isolated-step '
        'performance endpoint, outcome-selected worlds or automatic further job is introduced.','',
        'Evidence: frozen_validation/, frozen_science/, validation_audit.json, science_audit.json, '
        'both final artifact/scheduler audits and the complete science_result/output/ histories, '
        'source-field innovations, moment tables and retained hypothetical audit blocks.',''])
    save('FINDINGS.md','\n'.join(lines))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
    colors=['#343434','#30836b','#9c6b36','#2474b5']
    for arm,label,color in zip(ARMS,LABELS,colors):
        axes[0].plot(np.arange(1,21),np.mean(curves[arm],axis=0),label=label,color=color,lw=2)
    axes[0].set(xlabel='Synthesis/property experiment count',ylabel='Mean confirmed simple regret',xlim=(1,20),title='Complete optimization episodes')
    axes[0].legend(fontsize=8);axes[0].grid(alpha=.2)
    axes[1].axvline(0,color='black',lw=1);axes[1].axvline(-.05,color='#aa3333',ls='--',label='Worthwhile threshold Ã¢Ë†â€™0.05')
    names=[]
    for index,(key,row) in enumerate(primary['contrasts'].items()):
        lo,hi=row['approximate_simultaneous_interval'];mean=row['mean']
        axes[1].hlines(index,lo,hi,color='#2474b5',lw=2);axes[1].plot(mean,index,'o',color='#2474b5')
        names.append('Near rollout Ã¢Ë†â€™ '+('composition rollout' if key.endswith('composition_rollout') else 'Near EI'))
    axes[1].set(yticks=list(range(len(names))),yticklabels=names,xlabel='Terminal regret difference',title='Registered count20 comparisons')
    axes[1].legend(fontsize=8);axes[1].grid(alpha=.2);fig.savefig(HERE/'planning_results.png',dpi=170);plt.close(fig)
    public={'status':'science_complete','validation_job_id':validation_final['job_id'],'science_job_id':final['job_id'],
        'episodes':len(records),'libraries':config['library_count'],'fantasies':config['stage_binding']['chosen_fantasies'],
        'conclusion':conclusion,'worthwhile_combined_claim_supported':supported,'arms':summary['arms'],'primary_contrasts':primary['contrasts']}
    save('public_summary.json',json.dumps(public,indent=2)+'\n');print(json.dumps(public))

def main():
    summary,audit,final=validation_report()
    if (HERE/'science_final_audit.json').exists():return science_report(summary,audit,final)
    if audit['status']=='pass':
        print(json.dumps({'status':'validation_pass_science_pending','validation_job_id':final['job_id']}));return
    text=('# Revised planning study stopped after numerical validation\n\n'
        'The revised Locust numerical stage completed but did not pass its fixed numerical gate. '
        'No scientific optimizer comparison was launched. See VALIDATION_FINDINGS.md for the '
        'complete registered state/fidelity outcomes, independent verification and stopping reason. '
        'This is not evidence that structure or planning cannot improve optimization. No threshold '
        'relaxation, replacement states, extra cohort or automatic further job follows.\n')
    near=read(HERE/'validation_result/output/development-near-6/state_result.json')
    final_near=near['looks'][-1]['comparisons']
    text+='\nThe composition-only development case certified all three production fidelities. '
    text+='The structure-aware development case certified only 1024 fantasies; 64 and 256 failed. '
    text+='Local and Locust resource eligibility intersected at 64 and 256, so no fidelity met both accuracy and resource requirements. '
    text+='No held-out cases were opened, no fidelity was selected, and zero scientific optimization episodes ran.\n\n'
    text+='| Production fantasies | Near final mean reference loss | Adjusted upper bound | Local resource eligible |\n|---:|---:|---:|---|\n'
    for f,row in final_near.items():
        text+=f"| {f} | {row['mean_reference_minus_production']:.6f} | {row['upper']:.6f} | {'yes' if int(f) in summary['local_resource_feasible_fidelities_at32'] else 'no'} |\n"
    text+='\nThe numerical tolerance is 0.01 native property units. The positive mean losses at 64 and 256 remain about 0.03 even after 262144 validation fantasies; this is more than a wide-uncertainty issue in this context. The reference is finite and approximate. These are hypothetical full-remaining-horizon utility checks, not an isolated additional-measurement optimization endpoint. The 1024 setting passed this development case only; its held-out accuracy and full-episode benefit remain untested.\n'
    save('FINDINGS.md',text)
    public={'status':'validation_not_passed','validation_job_id':final['job_id'],'science_job_id':None,
        'episodes':0,'libraries':0,
        'conclusion':'No planning fidelity met both registered numerical accuracy and resource requirements; no scientific comparison was launched.',
        'stop_reason':summary['stop_reason'],'scientific_jobs_started':0,
        'heldout_contexts_opened':0,'near_final_validation':final_near}
    save('public_summary.json',json.dumps(public,indent=2)+'\n');print(json.dumps(public))

if __name__=='__main__':main()
