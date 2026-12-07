"""E66 independently audited SAVED reporting; no GP imports, draws, fits or bootstrap."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

SOURCE_DIR = Path(__file__).resolve().parent
HERE = SOURCE_DIR.parent if SOURCE_DIR.name == 'reporting_source' else SOURCE_DIR
ARMS = ('property_only_ei', 'shared_pattern_ei', 'independent_source_null_ei', 'known_pattern_oracle_ei')
LABELS = ('Property-only mixture EI', 'Shared-pattern mixture EI', 'Independent-source null EI', 'Known-pattern oracle EI')
PRIMARY = 'shared_pattern_ei-minus-property_only_ei'
STOPS = ('prior_gate_nonpass', 'resource_nonpass', 'development_power_nonpass')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def inside(root, relative):
    root = Path(root).resolve(); path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Evidence path escapes its audited artifact tree.')
    return path


def save(name, value):
    (HERE / name).write_text(value, encoding='utf-8')


def audited(stage):
    final = read(HERE / (stage + '_final_audit.json'))
    audit = read(HERE / (stage + '_audit.json'))
    if final.get('all_checks_pass') is not True or not final.get('job_id'):
        raise ValueError('Complete final source/artifact/scheduler receipt required.')
    if audit.get('status') != 'pass' and audit.get('audit_integrity_verified') is not True:
        raise ValueError('A valid prerequisite/resource/power stop still needs verified integrity.')
    return audit, final


def config_for(stage):
    frozen = HERE / ('frozen_' + stage) / (stage + '_config.json')
    return read(frozen if frozen.exists() else HERE / (stage + '_config.json'))


def declared_objects(config):
    settings = config['settings']; model = settings['model_specification']; policy = settings['policy_specification']
    if (not isinstance(model, dict) or not isinstance(policy, dict) or len(model) < 4
            or policy.get('arms') != list(ARMS) or policy.get('experiment_budget') != 20
            or policy.get('initial_experiments') != 6 or policy.get('candidate_set') != 351):
        raise ValueError('Complete registered model/policy objects required.')
    binding = config['stage_binding']; spec = inside(HERE, binding['scientific_spec_path'])
    spec_hash = digest(spec)
    if binding['scientific_spec_sha256'] != spec_hash or config['inputs_sha256'].get(binding['scientific_spec_path']) != spec_hash:
        raise ValueError('Scientific specification does not match the reviewed phase input.')
    return model, policy, spec_hash


def declared_match(saved, model, policy, spec_hash, *, require_spec=True):
    if saved.get('model_specification') != model or saved.get('policy_specification') != policy:
        raise ValueError('Saved complete model/policy differs from reviewed configuration.')
    if require_spec and saved.get('scientific_spec_sha256') != spec_hash:
        raise ValueError('Saved specification digest differs from the reviewed input.')


def preflight_outcome(summary):
    status = summary.get('preflight_status')
    if summary.get('completed') is not True or status not in (*STOPS, 'pass'):
        raise ValueError('Complete registered preflight outcome required.')
    n = summary.get('selected_library_count', summary.get('chosen_library_count'))
    passed = summary.get('all_preflight_checks_pass') is True
    admitted = summary.get('scientific_admission_pass') is True
    if status == 'pass' and (not passed or not admitted or n not in (128, 256)):
        raise ValueError('Pass needs complete admission and a registered128/256 cohort.')
    if status in STOPS and (passed or admitted or n is not None):
        raise ValueError('A stopped preflight cannot admit a scientific cohort.')
    return status, n


def bound_file(root, summary, field, hash_field):
    name = summary.get(field)
    if not name:
        return None
    path = inside(root, name)
    if not summary.get(hash_field) or digest(path) != summary[hash_field]:
        raise ValueError('Saved stage evidence differs from its commitment: ' + field)
    return read(path)


def scalar_table(value):
    if not value:
        return ['No artifact recorded for this unreached stage.']
    rows = ['| Saved quantity | Value |', '|---|---|']
    for key, item in value.items():
        if isinstance(item, (dict, list)) or key.endswith(('sha256', '_path', '_file')):
            continue
        if isinstance(item, float):
            item = format(item, '.10g')
        rows.append('| {} | {} |'.format(key, item))
    return rows


def preflight_data():
    audit, final = audited('preflight'); config = config_for('preflight')
    model, policy, spec_hash = declared_objects(config)
    root = HERE / 'preflight_result' / 'output'; summary = read(root / 'preflight_summary.json')
    declared_match(summary, model, policy, spec_hash)
    declared_match(audit, model, policy, spec_hash)
    status, n = preflight_outcome(summary)
    if status == 'pass' and audit.get('status') != 'pass':
        raise ValueError('Scientific admission requires an independent complete pass.')
    gate = bound_file(root, summary, 'prior_gate_file', 'prior_gate_sha256')
    resource = bound_file(root, summary, 'resource_proof_file', 'resource_proof_sha256')
    power = bound_file(root, summary, 'development_power_file', 'development_power_sha256')
    if (gate is None and status != 'resource_nonpass') or (status == 'pass' and (resource is None or power is None)):
        raise ValueError('Admitted stage requires all prerequisite/resource/power evidence.')
    return {'audit': audit, 'final': final, 'config': config, 'summary': summary, 'status': status,
        'n': n, 'model': model, 'policy': policy, 'spec_hash': spec_hash,
        'gate': gate, 'resource': resource, 'power': power}


def preflight_report(data, *, science_final=None):
    status = data['status']
    conclusions = {
        'prior_gate_nonpass': 'The fixed prior-only ambiguity/discriminability prerequisite was not certified. This does not by itself show that six property observations identify the pattern, nor that structure cannot help another setting.',
        'resource_nonpass': 'The registered workload did not meet resource/admission requirements. This is implementation feasibility evidence, not an optimizer-effectiveness result.',
        'development_power_nonpass': 'The variance-only planning rule did not admit a128/256 confirmatory cohort. The study stopped for its registered precision/resource limit; development means were not an efficacy gate.',
        'pass': ('The historical prerequisite, max256 resource and independentDEV64 variance-planning checkpoint passed; subsequent scientific job{} completed and is reported in FINDINGS.md.'.format(science_final['job_id'])
            if science_final else 'The prerequisite/resource/development checkpoint passed. Scientific confirmation is still pending; this checkpoint is not optimizer-effectiveness evidence.')}
    lines = ['# Experiment66: prerequisite and independent development checkpoint', '',
        'Locust job{}; audited recorded outcome: **{}**.'.format(data['final']['job_id'], status), '',
        conclusions[status], '', '## Prior-only prerequisite', '',
        'Recorded stop/admission reason: {}.'.format(data['summary'].get('stop_reason', 'not recorded')), '',
        'Registered rule: B>=0.60 and B−B²>=0.05. Error bounds and affinity reduction are engineering proxies, not conditional-MI estimates or a BO-benefit guarantee. Only an upper classification-error bound<=0.05 certifies near-identification; other failed admissions remain uncertified.', '',
        *scalar_table(data['gate']), '', '## Resource checkpoint', '', *scalar_table(data['resource']), '',
        'Resource fields are fabricated workload evidence, not confirmatory libraries or an efficacy screen. A full256-library workload covers the subsequently selected128/256 cohort; no second resource cohort is needed.', '',
        '## Independent development variance planning', '', *scalar_table(data['power']), '',
        'Exactly64 development libraries inform variance only. The fixed planning alternative isDelta=−0.10 versus worthwhile threshold−0.05. The80% power calculation uses a normal approximation with an inflated/bootstrap-SD proxy; skew/unbounded GP regret differences prevent a guaranteed conservative power claim. No mean/win-rate/subgroup criterion chooses N.', '',
        'Selected scientific N: **{}**. Science uses fresh independent field namespaces. No unresolved checkpoint permits a smaller unpowered cohort, changed lengthscale pair, retry or seed extension.'.format(data['n']), '',
        'Delivery guards:512MiB raw private scratch,256MiB aggregate ZIP,128MiB per part,64MiB logical groups,max9 parts; HOME384MiB,private scratch4GiB,RSS12GiB. These do not change scientific observations or metrics.', '']
    save('PREFLIGHT_FINDINGS.md', '\n'.join(lines))
    return conclusions[status]


def primary_outcome(primary):
    if (primary.get('confirmatory') is not True or primary.get('purpose') != 'scientific'
            or primary.get('bootstrap_seed') != 2026120713 or primary.get('bootstrap_replicates') != 20000
            or primary.get('quantile_method') != 'linear' or set(primary.get('contrasts', {})) != {PRIMARY}):
        raise ValueError('One registered held-out scientific contrast/bootstrap required.')
    row = primary['contrasts'][PRIMARY]; lo, hi = row['approximate_95_percent_interval']
    if not np.isfinite([row['mean'], lo, hi]).all() or lo > hi or row.get('registered_threshold') != -.05:
        raise ValueError('Invalid saved primary contrast/interval.')
    supported = bool(hi < -.05); excluded = bool(lo > -.05)
    if row.get('worthwhile_effect_supported') is not supported or row.get('worthwhile_effect_excluded') is not excluded:
        raise ValueError('Claim flags contradict the saved interval.')
    return row, supported, excluded


def conclusion(supported, excluded):
    if supported:
        return 'The registered worthwhile shared-pattern benefit is supported in this fixedEI/count20 synthetic mechanism.'
    if excluded:
        return 'The registered0.05 worthwhile shared-pattern gain is excluded by this interval in the specified setting; this is not universal structural uselessness.'
    return 'The registered worthwhile shared-pattern gain remains unresolved; it is neither established nor excluded.'


def science_report(data):
    audit, final = audited('science')
    if audit.get('status') != 'pass' or data['status'] != 'pass':
        raise ValueError('Science interpretation requires both complete independent passes.')
    config = config_for('science'); model, policy, spec_hash = declared_objects(config)
    if config.get('phase')!='science' or config.get('settings')!=data['config'].get('settings'):
        raise ValueError('Scientific phase/settings must match the reviewed independent planning stage.')
    declared_match(audit, model, policy, spec_hash)
    if spec_hash != data['spec_hash'] or model != data['model'] or policy != data['policy']:
        raise ValueError('Scientific mechanism/policy/spec changed after independent development.')
    root = HERE / 'science_result' / 'output'
    records = read(root/'records.json'); summary = read(root/'summary.json'); primary = read(root/'primary_contrasts.json')
    declared_match(summary, model, policy, spec_hash, require_spec=False)
    n = config['library_count']
    if n not in (128, 256) or n != data['n'] or len(records) != 4*n or config['expected_episodes'] != 4*n:
        raise ValueError('Science does not match its independently selected cohort.')
    if summary.get('purpose') != 'scientific' or summary.get('independent_source_null_trajectories_match_property_only') is not True:
        raise ValueError('A correctly factorized null must retain exact trajectory identity.')
    seeds = sorted({row['library_seed'] for row in records})
    if len(seeds) != n:
        raise ValueError('Whole libraries, not arms or receipts, are independent units.')
    row, supported, excluded = primary_outcome(primary)
    curves = {}; arm_rows = []; theta_by_seed = {}
    for arm, label in zip(ARMS, LABELS):
        selected = [r for r in records if r['arm'] == arm]
        if len(selected) != n or {r['library_seed'] for r in selected} != set(seeds):
            raise ValueError('Every library requires all four matched policy episodes.')
        values = [r['terminal_confirmed_simple_regret'] for r in selected]
        mean = summary['arms'][arm]['mean_terminal_regret']
        if not np.isclose(mean, np.mean(values), rtol=1e-12, atol=1e-12):
            raise ValueError('Saved absolute arm mean differs from committed records.')
        arm_rows.append('| {} | {:.6f} | {}/{} |'.format(label, mean, sum(v == 0. for v in values), n))
        curves[arm] = []
        for record in selected:
            trajectory = read(inside(root, record['trajectory_file']))
            curve = np.asarray([point['confirmed_simple_regret'] for point in trajectory], float)
            if len(curve) != 20 or not np.isfinite(curve).all() or not np.isclose(curve[-1], record['terminal_confirmed_simple_regret']):
                raise ValueError('Complete count1..20 trajectories required.')
            curves[arm].append(curve)
            theta = record['true_pattern_index_evaluator_only']
            if theta not in (0, 1) or theta_by_seed.setdefault(record['library_seed'], theta) != theta:
                raise ValueError('Matched property pattern differs across arms.')
    text = conclusion(supported, excluded); lo, hi = row['approximate_95_percent_interval']
    by_seed={(r['library_seed'],r['arm']):r for r in records}
    differences=[by_seed[(seed,'shared_pattern_ei')]['terminal_confirmed_simple_regret']-
        by_seed[(seed,'property_only_ei')]['terminal_confirmed_simple_regret'] for seed in seeds]
    paired_counts={'better':sum(value<0 for value in differences),'tied':sum(value==0 for value in differences),
        'worse':sum(value>0 for value in differences)}
    initial_optima=int(sum(curve[5]==0 for curve in curves['property_only_ei']))
    if data.get('continuation'):
        continuation_report(data, science_final=final)
    else:
        preflight_report(data, science_final=final)
    mechanism = summary['mechanism_diagnostics']
    mechanism_keys = ('property_pattern_entropy_at6', 'property_pattern_entropy_at20',
        'true_pattern_logscore_at6_evaluator_only', 'true_pattern_logscore_at20_evaluator_only')
    if set(mechanism) != set(ARMS) or any(not np.isfinite([mechanism[arm][key] for key in mechanism_keys]).all() for arm in ARMS):
        raise ValueError('Registered saved mechanism diagnostics required for every arm.')
    mechanism_table=['| Policy | Entropy at6 | Entropy at20 | True-pattern log score at6 | At20 |','|---|---:|---:|---:|---:|']
    for arm,label in zip(ARMS,LABELS):
        mechanism_table.append('| {} | {} | {} | {} | {} |'.format(label,*[
            format(mechanism[arm][key],'.7g') for key in mechanism_keys]))
    paths=None;descriptive_file=HERE/'science_saved_descriptives.json'
    if descriptive_file.exists():
        description=read(descriptive_file)
        if description.get('science_audit_sha256')!=digest(HERE/'science_audit.json') or description.get('new_field_draws')!=0 or description.get('new_fits')!=0:
            raise ValueError('Descriptive path evidence must bind the completed saved scientific audit.')
        paths=description['shared_vs_property_full_path_descriptive_counts']
        if (paths['ordered_full20_path_changed']+paths['ordered_full20_path_identical']!=n
                or paths['path_changed_terminal_tied']+paths['path_changed_terminal_better']+paths['path_changed_terminal_worse']!=paths['ordered_full20_path_changed']):
            raise ValueError('Saved descriptive path/terminal counts do not close.')
    path_text=('Shared source changed the ordered full20 candidate sequence in{}/{} libraries;{} sequences were identical. Of the changed sequences,{} still tied terminal regret,{} improved and{} worsened;{} ended with the same selected set in a different order. Thus the source affected actual choices, while most changed paths left the confirmed terminal best unchanged. These are descriptive counts only, not a new gate or subgroup analysis. Exact path identity applies to the independent-source null, not to shared source.'.format(
        paths['ordered_full20_path_changed'],n,paths['ordered_full20_path_identical'],paths['path_changed_terminal_tied'],
        paths['path_changed_terminal_better'],paths['path_changed_terminal_worse'],paths['same_selected_set_different_order']) if paths else '')
    lines = ['# Experiment66: shared-pattern learning', '', '**'+text+'**', '',
        'Science job{} completed{} full episodes across{} independent libraries, with the same351 candidates, one fixed six-point initial design and exactly20 synthesis/property experiments per arm. Supporting structure was received only after selecting the counted material.'.format(final['job_id'], len(records), n), '',
        '| Policy | Mean confirmed terminal regret | Finite-pool optima found |', '|---|---:|---:|', *arm_rows, '',
        'The primary contrast, shared-pattern minus property-only mixtureEI, is **{:+.6f}**, approximate95% interval **[{:+.6f},{:+.6f}]**. Support requires upper<−0.05; exclusion requires lower>−0.05; otherwise the worthwhile gain remains unresolved.'.format(row['mean'], lo, hi), '',
        ('The interval includes zero, leaving the sign of a smaller effect uncertain. Its lower endpoint is above−0.05, so the registered analysis excludes that predefined worthwhile mean reduction. This is not proof of exactly zero effect.' if excluded and lo<=0<=hi else ''), '',
        'The interval is the saved20000-resample paired whole-library percentile bootstrap. It is approximate, not an exact finite-sample guarantee. The independent development cohort selected N by variance only; it is not pooled into this contrast. Full count curves remain secondary. No earlier checkpoint, subgroup or oracle ordering rescues a primary nonpass.', '',
        '![Complete experiment-count curves and registered terminal contrast](shared_pattern_results.png)', '',
        '## Mechanism and controls', '',
        'The fixed model makes property and source independent conditional on theta. Shared source affects property inference only by updating the two regime weights. At fixed public indices under the unconditional prior, scalar property/source pairs are independent and all cross-covariances are zero; the dependence lives in spatial vectors and their shared correlation pattern. One isolated source scalar cannot identify theta. These fixed-index prior identities do not apply automatically after conditioning or adaptive selection. In the known-theta boundary, source is redundant; in the independent-theta null, source and property-regime posteriors factorize.', '',
        'The correctly factorized null retained exact property-only forecasts and complete selected trajectories. Known-pattern EI is an explicitly oracle reference, not a performance upper bound or operational competitor. All four absolute results remain visible regardless of their ordering.', '',
        'Actual hidden property regimes: ell0.12 in{} libraries,ell0.45 in{}. These are evaluator-only labels, never unknown-policy inputs; all initial high-confidence, adverse, tied and ceiling cases were retained.'.format(sum(v == 0 for v in theta_by_seed.values()),sum(v == 1 for v in theta_by_seed.values())), '',
        'Saved mechanism diagnostics (parameter entropy/true-label log score at initial6 and20) are explanatory, not alternative efficacy gates. Initial-six comparisons share locations; later adaptive histories can differ.', '',
        *mechanism_table, '',
        'At the shared initial-six design, source observations lowered mean pattern entropy from{:.7f} to{:.7f} and improved the evaluator-only true-pattern log score from{:.7f} to{:.7f}. By20, property-only entropy was already{:.6g}, versus{:.6g} with shared source. These descriptive changes are consistent with property labels catching up before the budget ends; they do not establish catch-up as the causal explanation for the regret result.'.format(
            mechanism['property_only_ei']['property_pattern_entropy_at6'],mechanism['shared_pattern_ei']['property_pattern_entropy_at6'],
            mechanism['property_only_ei']['true_pattern_logscore_at6_evaluator_only'],mechanism['shared_pattern_ei']['true_pattern_logscore_at6_evaluator_only'],
            mechanism['property_only_ei']['property_pattern_entropy_at20'],mechanism['shared_pattern_ei']['property_pattern_entropy_at20']), '',
        'Shared-pattern terminal outcomes were better/tied/worse in{}/{}/{} libraries against property-only. The optimum was already present in{}/{} unique initial library contexts; every such case and every terminal ceiling remained in the primary analysis. These are descriptive counts, not filtered efficacy comparisons.'.format(
            paired_counts['better'],paired_counts['tied'],paired_counts['worse'],initial_optima,n), '',
        path_text, '',
        '## Scope', '',
        'This is a correctly specified, noiseless, scalar-source Gaussian-mixture mechanism with two known candidate kernels and one unknown pattern index. It does not calibrate real spectra, measurement noise, representation learning or physical causation. Parameter learning is not itself an optimization success. The0.05 margin is an engineering criterion in native synthetic units, not a calibrated laboratory benefit. The result applies to fixedEI and20 experiments; it is not an information-theoretic ceiling or universal dataset criterion.', '',
        ('CONTINUATION_FINDINGS.md preserves the original prior/resource checkpoint with scientific_admission_pass=false, its archive projection nonpass, the separately approved operational continuation and independentDEV64 variance planning.' if data.get('continuation') else 'PREFLIGHT_FINDINGS.md preserves the prior-only engineering prerequisite, complete max256 fake resource workload and independentDEV64 variance planning.') + ' Fake/development effects were never a win-selection gate. Exact source/config/spec, independent audits, every receipt/commitment and complete histories/trajectories remain in the reviewed artifact bundle. No economics, isolated-step optimizer endpoint, new fitting, bootstrap resampling or field generation was introduced by this saved-only report.', '',
        'This closes the registered study; no automatic additional cohort, parameter pair, acquisition change or follow-on job is authorized.', '']
    save('FINDINGS.md', '\n'.join(lines)); plot_results(curves, row)
    public = {'experiment_number': 66, 'status': 'science_complete', 'preflight_job_id': data.get('original_preflight', data)['final']['job_id'],
        'science_job_id': final['job_id'], 'episodes': 4*n, 'libraries': n, 'expensive_experiments_per_episode': 20,
        'conclusion': text, 'arms': summary['arms'], 'primary_contrast': row,
        'worthwhile_effect_supported': supported, 'worthwhile_effect_excluded': excluded,
        'mechanism_diagnostics': mechanism, 'model_specification': model, 'policy_specification': policy,
        'shared_vs_property_descriptive_terminal_counts':paired_counts,'initial_optimum_libraries':initial_optima,
        'shared_vs_property_descriptive_path_counts':paths,
        'effect_sign_unresolved':bool(lo<=0<=hi),
        'scientific_spec_sha256': spec_hash, 'development_power_plan': data['power'],
        'true_pattern_counts_evaluator_only': {'0':sum(v == 0 for v in theta_by_seed.values()),'1':sum(v == 1 for v in theta_by_seed.values())},
        'figure':'shared_pattern_results.png','physical_transfer_or_universal_conditions_claim':False}
    if data.get('continuation'):
        public.update(development_job_id=data['final']['job_id'], original_preflight_status='resource_nonpass',
            original_scientific_admission_pass=False, continuation_operational_admission_pass=True,
            development_scientific_admission_pass=True, development_episodes=256,
            continuation_operational_settings=data['continuation_spec']['operational_settings'],
            original_combined_archive_projection_bytes=data['original_preflight']['resource']['projected_complete_preflight_zip_bytes'])
    save('public_summary.json', json.dumps(public, indent=2, allow_nan=False)+'\n')
    return public


def plot_results(curves, row):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,2,figsize=(12.4,4.7),layout='constrained')
    for arm,label,color,style in zip(ARMS,LABELS,('#333333','#27806c','#ad7044','#6779ac'),('-','-','--',':')):
        axes[0].plot(range(1,21),np.mean(curves[arm],axis=0),label=label,color=color,ls=style,lw=2)
    axes[0].set(xlabel='Synthesis/property experiment count',ylabel='Mean confirmed simple regret',xlim=(1,20),xticks=[1,5,10,15,20],title='Complete 20-experiment episodes')
    axes[0].grid(alpha=.2);axes[0].legend(fontsize=8)
    lo,hi=row['approximate_95_percent_interval'];axes[1].hlines(0,lo,hi,color='#27806c',lw=3);axes[1].plot(row['mean'],0,'o',color='#27806c')
    axes[1].axvline(-.05,color='#b24c43',ls='--',label='Worthwhile threshold−0.05');axes[1].axvline(0,color='#777777',lw=1)
    axes[1].set(yticks=[0],yticklabels=['Shared−property-only EI'],xlabel='Count 20 regret difference',title='One registered primary contrast\nSaved approximate 95% interval')
    axes[1].legend(fontsize=8);axes[1].grid(alpha=.2)
    fig.suptitle('E66: learn a shared unknown spatial pattern; oracle arm is not a performance bound',fontsize=11)
    fig.savefig(HERE/'shared_pattern_results.png',dpi=170);plt.close(fig)


def original_main():
    data=preflight_data()
    if data['status']=='pass' and not (HERE/'science_final_audit.json').exists():
        preflight_report(data)
        print(json.dumps({'experiment_number':66,'status':'preflight_pass_science_pending','final_public_summary_written':False}));return
    if data['status'] in STOPS:
        text=preflight_report(data)
        save('FINDINGS.md','# Experiment66: stopped at the registered prerequisite\n\n'+text+'\n\nSee PREFLIGHT_FINDINGS.md. No confirmatory scientific cohort ran. No replacement or retuning follows.\n')
        public={'experiment_number':66,'status':data['status'],'preflight_job_id':data['final']['job_id'],
            'science_job_id':None,'scientific_episodes':0,'conclusion':text,'selected_library_count':None}
        save('public_summary.json',json.dumps(public,indent=2,allow_nan=False)+'\n')
    else:public=science_report(data)
    print(json.dumps({'experiment_number':66,'status':public['status']}))


def config_bound(config, key):
    binding=config['stage_binding']; name=binding[key+'_path']; expected=binding[key+'_sha256']
    path=inside(HERE,name)
    if config['inputs_sha256'].get(name)!=expected or digest(path)!=expected:
        raise ValueError('Changed continuation input: '+key)
    return path.read_text(encoding='utf-8') if path.suffix.lower()=='.md' else read(path)


def development_outcome(summary):
    status=summary.get('development_status');n=summary.get('chosen_library_count')
    if (summary.get('completed') is not True or status not in ('pass','power_nonpass','resource_nonpass')
            or summary.get('development_fields_generated')!=64 or summary.get('scientific_fields_generated')!=0
            or summary.get('completed_episodes')!=256):
        raise ValueError('Complete registered DEV64 outcome required.')
    if status=='pass' and (summary.get('scientific_admission_pass') is not True or n not in (128,256)):
        raise ValueError('DEVpass requires the original variance-selected128/256 admission.')
    if status!='pass' and (summary.get('scientific_admission_pass') is not False or n is not None):
        raise ValueError('A stopped DEVstage cannot admit confirmation.')
    if summary.get('original_preflight_status')!='resource_nonpass' or summary.get('original_scientific_admission_pass') is not False:
        raise ValueError('Original false admission/nonpass must not be relabeled.')
    return status,n


def continuation_context():
    original=preflight_data()
    if (original['status']!='resource_nonpass' or original['summary'].get('scientific_admission_pass') is not False
            or original['summary'].get('development_fields_generated')!=0
            or original['summary'].get('scientific_fields_generated')!=0):
        raise ValueError('Only the exact unopened DEV/science archive-only continuation is permitted.')
    config=config_for('development');model,policy,spec_hash=declared_objects(config)
    if (config.get('schema_version')!='p5_e66_delivery_continuation_v1' or config.get('phase')!='development'
            or config.get('library_count')!=64 or config.get('expected_episodes')!=256
            or config.get('settings')!=original['config'].get('settings')):
        raise ValueError('Only unchanged-settings registered DEV64 may enter the continuation.')
    spec=config_bound(config,'continuation_spec');admission=config_bound(config,'continuation_admission')
    config_bound(config,'operational_amendment')
    original_summary=config_bound(config,'original_preflight_summary')
    original_audit=config_bound(config,'original_preflight_audit')
    original_resource=config_bound(config,'original_resource_proof')
    original_prior=config_bound(config,'original_prior_gate')
    config_bound(config,'original_preflight_config');config_bound(config,'original_preflight_manifest')
    if (original_summary!=original['summary'] or original_audit!=original['audit']
            or original_resource!=original['resource'] or original_prior!=original['gate']):
        raise ValueError('Original source/falseflag lineage differs from the saved completed stage.')
    pins=spec['original_implementation_sha256']
    if (spec.get('schema_version')!='p5_e66_delivery_continuation_spec_v1' or spec.get('scientific_spec_sha256')!=spec_hash
            or spec.get('development_libraries')!=64 or spec.get('scientific_cohorts')!=[128,256]
            or config['implementation_sha256']!=pins or pins!=original['config']['implementation_sha256']
            or model!=original['model'] or policy!=original['policy']
            or spec['model_specification']!=model or spec['policy_specification']!=policy):
        raise ValueError('The continuation must preserve complete scientific definitions.')
    op=spec['operational_settings']
    if (op.get('worker_seconds')!=2400 or op.get('slurm_minutes')!=45 or op.get('cpus')!=8
            or op.get('zip_aggregate_cap_bytes')!=384*1024**2 or op.get('raw_output_cap_bytes')!=512*1024**2
            or op.get('zip_part_cap_bytes')!=128*1024**2 or op.get('maximum_zip_parts')!=9
            or op.get('minimum_home_free_mib')!=512 or op.get('remaining_slurm_minutes_total')!=90):
        raise ValueError('Continuation operational caps differ from the prospective amendment.')
    old_checks=original_resource.get('resource_checks',{})
    if ([key for key,value in old_checks.items() if value is not True]!=['combined_empirical_ZIP_within256MiB']
            or original_prior.get('passed') is not True or original_resource.get('complete_maximum_resource_cohort') is not True
            or original_resource.get('completed_episodes')!=1024 or original_resource.get('library_count')!=256):
        raise ValueError('Only the independently verified archive-only failure may be bridged.')
    original_keys=('original_preflight_config','original_preflight_summary','original_preflight_manifest',
        'original_preflight_audit','original_prior_gate','original_resource_proof')
    old_inputs={key:config['stage_binding'][key+'_sha256'] for key in original_keys}
    if (admission.get('admitted') is not True or admission.get('all_checks_pass') is not True
            or admission.get('allowed_original_failed_check')!='combined_empirical_ZIP_within256MiB'
            or admission.get('implementation_sha256')!=pins or admission.get('scientific_spec_sha256')!=spec_hash
            or admission.get('model_specification')!=model or admission.get('policy_specification')!=policy
            or admission.get('operational_settings')!=op
            or admission.get('original_input_sha256')!=old_inputs
            or admission.get('operational_amendment_sha256')!=config['stage_binding']['operational_amendment_sha256']
            or admission.get('continuation_spec_sha256')!=config['stage_binding']['continuation_spec_sha256']):
        raise ValueError('A separate exact reviewed operationalTrue receipt is required; originalFalse remains.')
    return {'original_preflight':original,'config':config,'model':model,'policy':policy,'spec_hash':spec_hash,
        'continuation_spec':spec,'admission':admission,'continuation':True}


def preserve_v1_reports_before_final_update():
    public_path=HERE/'public_summary.json';finding_path=HERE/'FINDINGS.md'
    old_public=read(public_path) if public_path.exists() else {}
    old_finding=finding_path.read_text(encoding='utf-8') if finding_path.exists() else ''
    is_v1=(old_public.get('status') in STOPS and 'original_preflight_status' not in old_public)
    is_v1=is_v1 or old_finding.startswith('# Experiment66: stopped at the registered prerequisite')
    if not is_v1:
        return
    folder=HERE/'reporting_source'/'original_v1_reports';folder.mkdir(parents=True,exist_ok=True)
    for name in ('FINDINGS.md','PREFLIGHT_FINDINGS.md','public_summary.json'):
        source=HERE/name
        if source.exists():
            target=folder/name;value=source.read_bytes()
            if target.exists() and target.read_bytes()!=value:
                raise ValueError('Preserve differing original reports; do not overwrite their history.')
            if not target.exists():target.write_bytes(value)


def continuation_header(saved,data,config):
    declared_match(saved,data['model'],data['policy'],data['spec_hash'])
    expected={'implementation_sha256':data['continuation_spec']['original_implementation_sha256'],
        'operational_sha256':config['operational_sha256'],
        'continuation_spec_sha256':config['stage_binding']['continuation_spec_sha256'],
        'operational_amendment_sha256':config['stage_binding']['operational_amendment_sha256'],
        'continuation_admission_sha256':config['stage_binding']['continuation_admission_sha256'],
        'operational_settings':data['continuation_spec']['operational_settings']}
    if any(saved.get(key)!=value for key,value in expected.items()):
        raise ValueError('Continuation certificate/producer provenance differs from reviewed inputs.')


def continuation_development(data):
    audit,final=audited('development');config=data['config'];root=HERE/'development_result'/'output'
    summary=read(root/'development_summary.json')
    continuation_header(summary,data,config);continuation_header(audit,data,config)
    status,n=development_outcome(summary)
    plan=bound_file(root,summary,'development_power_plan_file','development_power_plan_sha256')
    if plan is None or plan.get('development_library_count')!=64:
        raise ValueError('Saved original64-library variance-only rule evidence required.')
    if status=='pass' and (audit.get('status')!='pass' or audit.get('scientific_admission_pass') is not True
            or audit.get('chosen_library_count')!=n or plan.get('passed') is not True or plan.get('selected_library_count')!=n):
        raise ValueError('Independent complete DEV variance admission required before science.')
    result=dict(data)
    result.update(audit=audit,final=final,summary=summary,status=status,n=n,power=plan,
        gate=data['original_preflight']['gate'],resource=data['original_preflight']['resource'])
    return result


def continuation_report(data,*,science_final=None):
    original=data['original_preflight'];status=data['status'];old=original['resource']
    text=('The independently audited DEV64 variance-only checkpoint passed; scientific job{} subsequently completed. See FINDINGS.md for the held-out scientific result.'.format(science_final['job_id'])
        if science_final else 'The registered development stage stopped without a confirmatory scientific cohort.')
    if status=='power_nonpass':
        text='DEV64 completed, but the unchanged variance-only planning rule did not admit128/256 confirmation. This is a registered precision stop, not an efficacy failure or universal information ceiling.'
    elif status=='resource_nonpass':
        text='DEV64 completed, but its new operational resource checks did not admit confirmation. This is a resource stop; the variance rule and scientific endpoints were not relaxed.'
    elif not science_final:
        text='DEV64 passed its independent variance-only admission. Scientific confirmation remains pending; no final public completion summary is written.'
    lines=['# E66 continuation lineage and development checkpoint','',text,'',
        '## Original valid nonpass remains unchanged','',
        'Original job{} returned resource_nonpass with all_preflight_checks_pass=false and scientific_admission_pass=false. Its prior-only gate and complete256-library/1024-episode resource workload were verified. No development or scientific field had been generated.'.format(original['final']['job_id']),'',
        'Original combined archive projection: **{:,}bytes**, above the original256MiB guard. The original flag remains false even though the separately recorded actual return fit. Resource/fake optimizer outcomes were not efficacy evidence or selection gates.'.format(old['projected_complete_preflight_zip_bytes']),'',
        '## New operational admission, not an old pass','',
        'A separately reviewed continuation_admission.json permits only the unopened DEV64 and conditional science using the unchanged source-six/model/policy/SPEC. It does not rewrite the original audit. The90+45+45-minute allocation partition preserves the original180-minute total; each new worker is capped2400seconds. Delivery is384MiB aggregate/128MiB per part/max9,512MiB raw and512MiB HOME floor. No resource cohort or old field is rerun.','',
        'Development job{} completed{} episodes. Chosen scientific N: **{}**. Its recorded status is **{}**.'.format(data['final']['job_id'],data['summary']['completed_episodes'],data['n'],status),'',
        *scalar_table(data['power']),'',
        'The original SD-only rule, development bootstrap0714,0.05 distance between planning alternative−0.10 and margin−0.05,128/256/STOP and approximate-power caveats are unchanged. No DEV mean, win rate, source-null effect, oracle ordering or curve checkpoint chooses N. Fresh science remains separate and is the only efficacy confirmation.','',
        'Original protocols/reports/false flags, both operational versions, source/config/spec/admission hashes, independent reviews and all actual outcomes remain preserved. '+('All four scientific arms and the single registered full20 contrast are reported in FINDINGS.md after completed confirmation.' if science_final else 'All four scientific arms and the single registered full20 contrast remain required for any future completed confirmation.'),'']
    save('CONTINUATION_FINDINGS.md','\n'.join(lines))
    return text


def continuation_main():
    if not (HERE/'development_config.json').exists() or not (HERE/'continuation_admission.json').exists():
        print(json.dumps({'experiment_number':66,'status':'continuation_review_pending','final_reports_written':False}));return
    data=continuation_context()
    if not (HERE/'development_final_audit.json').exists() or not (HERE/'development_audit.json').exists():
        print(json.dumps({'experiment_number':66,'status':'continuation_development_pending','final_reports_written':False}));return
    data=continuation_development(data)
    if data['status']=='pass' and (not (HERE/'science_final_audit.json').exists() or not (HERE/'science_audit.json').exists()):
        print(json.dumps({'experiment_number':66,'status':'continuation_science_pending','final_reports_written':False}));return
    preserve_v1_reports_before_final_update()
    if data['status']!='pass':
        text=continuation_report(data)
        save('FINDINGS.md','# Experiment66: audited continuation stop\n\n'+text+'\n\nThe original preflight remains resource_nonpass/admissionFalse; the separate operational admission did not establish method efficacy. See CONTINUATION_FINDINGS.md. No confirmatory cohort or automatic replacement follows.\n')
        public={'experiment_number':66,'status':'development_'+data['status'],'preflight_job_id':data['original_preflight']['final']['job_id'],
            'development_job_id':data['final']['job_id'],'science_job_id':None,'scientific_episodes':0,
            'development_episodes':256,
            'conclusion':text,'original_preflight_status':'resource_nonpass','original_scientific_admission_pass':False,
            'continuation_operational_admission_pass':True,'development_scientific_admission_pass':False,
            'original_combined_archive_projection_bytes':data['resource']['projected_complete_preflight_zip_bytes'],
            'development_power_plan':data['power']}
        save('public_summary.json',json.dumps(public,indent=2,allow_nan=False)+'\n')
    else:
        science_config=config_for('science')
        science_audit=read(HERE/'science_audit.json');continuation_header(science_audit,data,science_config)
        public=science_report(data)
    print(json.dumps({'experiment_number':66,'status':public['status']}))


def main():
    if (HERE/'CONTINUATION_SPEC.json').exists():
        continuation_main()
    else:
        original_main()


if __name__=='__main__':main()
