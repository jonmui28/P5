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
    if binding['scientific_spec_sha256'] != spec_hash or config['inputs_sha256'].get('SCIENTIFIC_SPEC.json') != spec_hash:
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
    preflight_report(data, science_final=final)
    mechanism = summary['mechanism_diagnostics']
    mechanism_keys = ('property_pattern_entropy_at6', 'property_pattern_entropy_at20',
        'true_pattern_logscore_at6_evaluator_only', 'true_pattern_logscore_at20_evaluator_only')
    if set(mechanism) != set(ARMS) or any(not np.isfinite([mechanism[arm][key] for key in mechanism_keys]).all() for arm in ARMS):
        raise ValueError('Registered saved mechanism diagnostics required for every arm.')
    lines = ['# Experiment66: shared-pattern learning', '', '**'+text+'**', '',
        'Science job{} completed{} full episodes across{} independent libraries, with the same351 candidates, fixed six starts and exactly20 synthesis/property experiments per arm. Supporting structure was received only after selecting the counted material.'.format(final['job_id'], len(records), n), '',
        '| Policy | Mean confirmed terminal regret | Finite-pool optima found |', '|---|---:|---:|', *arm_rows, '',
        'The primary contrast, shared-pattern minus property-only mixtureEI, is **{:+.6f}**, approximate95% interval **[{:+.6f},{:+.6f}]**. Support requires upper<−0.05; exclusion requires lower>−0.05; otherwise the worthwhile gain remains unresolved.'.format(row['mean'], lo, hi), '',
        'The interval is the saved20000-resample paired whole-library percentile bootstrap. It is approximate, not an exact finite-sample guarantee. The independent development cohort selected N by variance only; it is not pooled into this contrast. Full count curves remain secondary. No earlier checkpoint, subgroup or oracle ordering rescues a primary nonpass.', '',
        '![Complete experiment-count curves and registered terminal contrast](shared_pattern_results.png)', '',
        '## Mechanism and controls', '',
        'The fixed model makes property and source independent conditional on theta. Shared source affects property inference only by updating the two regime weights. At fixed public indices under the unconditional prior, scalar property/source pairs are independent and all cross-covariances are zero; the dependence lives in spatial vectors and their shared correlation pattern. One isolated source scalar cannot identify theta. These fixed-index prior identities do not apply automatically after conditioning or adaptive selection. In the known-theta boundary, source is redundant; in the independent-theta null, source and property-regime posteriors factorize.', '',
        'The correctly factorized null retained exact property-only forecasts and complete selected trajectories. Known-pattern EI is an explicitly oracle reference, not a performance upper bound or operational competitor. All four absolute results remain visible regardless of their ordering.', '',
        'Actual hidden property regimes: ell0.12 in{} libraries,ell0.45 in{}. These are evaluator-only labels, never unknown-policy inputs; all initial high-confidence, adverse, tied and ceiling cases were retained.'.format(sum(v == 0 for v in theta_by_seed.values()),sum(v == 1 for v in theta_by_seed.values())), '',
        'Saved mechanism diagnostics (parameter entropy/true-label log score at initial6 and20) are explanatory, not alternative efficacy gates. Initial-six comparisons share locations; later adaptive histories can differ.', '',
        '```json', json.dumps(mechanism, indent=2, allow_nan=False), '```', '',
        '## Scope', '',
        'This is a correctly specified, noiseless, scalar-source Gaussian-mixture mechanism with two known candidate kernels and one unknown pattern index. It does not calibrate real spectra, measurement noise, representation learning or physical causation. A benefit would support this shared-parameter condition; better inference without benefit would show its insufficiency under fixedEI and20 experiments. An inconclusive/adverse result is not an information-theoretic ceiling or universal dataset criterion.', '',
        'PREFLIGHT_FINDINGS.md preserves the prior-only engineering prerequisite, complete max256 fake resource workload and independentDEV64 variance planning. Fake/development effects were never a win-selection gate. Exact source/config/spec, independent audits, every receipt/commitment and complete histories/trajectories remain in the reviewed artifact bundle. No economics, isolated-step optimizer endpoint, new fitting, bootstrap resampling or field generation was introduced by this saved-only report.', '',
        'This closes the registered study; no automatic additional cohort, parameter pair, acquisition change or follow-on job is authorized.', '']
    save('FINDINGS.md', '\n'.join(lines)); plot_results(curves, row)
    public = {'experiment_number': 66, 'status': 'science_complete', 'preflight_job_id': data['final']['job_id'],
        'science_job_id': final['job_id'], 'episodes': 4*n, 'libraries': n, 'expensive_experiments_per_episode': 20,
        'conclusion': text, 'arms': summary['arms'], 'primary_contrast': row,
        'worthwhile_effect_supported': supported, 'worthwhile_effect_excluded': excluded,
        'mechanism_diagnostics': mechanism, 'model_specification': model, 'policy_specification': policy,
        'scientific_spec_sha256': spec_hash, 'development_power_plan': data['power'],
        'true_pattern_counts_evaluator_only': {'0':sum(v == 0 for v in theta_by_seed.values()),'1':sum(v == 1 for v in theta_by_seed.values())},
        'figure':'shared_pattern_results.png','physical_transfer_or_universal_conditions_claim':False}
    save('public_summary.json', json.dumps(public, indent=2, allow_nan=False)+'\n')
    return public


def plot_results(curves, row):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,2,figsize=(12.4,4.7),layout='constrained')
    for arm,label,color,style in zip(ARMS,LABELS,('#333333','#27806c','#ad7044','#6779ac'),('-','-','--',':')):
        axes[0].plot(range(1,21),np.mean(curves[arm],axis=0),label=label,color=color,ls=style,lw=2)
    axes[0].set(xlabel='Synthesis/property experiment count',ylabel='Mean confirmed simple regret',xlim=(1,20),title='Complete20-experiment episodes')
    axes[0].grid(alpha=.2);axes[0].legend(fontsize=8)
    lo,hi=row['approximate_95_percent_interval'];axes[1].hlines(0,lo,hi,color='#27806c',lw=3);axes[1].plot(row['mean'],0,'o',color='#27806c')
    axes[1].axvline(-.05,color='#b24c43',ls='--',label='Worthwhile threshold−0.05');axes[1].axvline(0,color='#777777',lw=1)
    axes[1].set(yticks=[0],yticklabels=['Shared−property-only EI'],xlabel='Count20 regret difference',title='One registered primary contrast\nSaved approximate95% interval')
    axes[1].legend(fontsize=8);axes[1].grid(alpha=.2)
    fig.suptitle('E66: learn a shared unknown spatial pattern; oracle arm is not a performance bound',fontsize=11)
    fig.savefig(HERE/'shared_pattern_results.png',dpi=170);plt.close(fig)


def main():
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


if __name__=='__main__':main()
