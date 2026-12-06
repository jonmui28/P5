"""Publish a saved-evidence summary; never generate fields or rerun optimization."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

P5 = Path(__file__).resolve().parents[2]
REPORT = P5 / 'reports/P5-results-summary-2026-12-06.md'
FIGURES = P5 / 'reports/figures'
STEM = 'p5-planning-validation-summary-2026-12-06'


def main():
    archive_path = P5 / 'artifacts/p5-planning-validation-v2-part-01.zip'
    archive_sha = sha256(archive_path.read_bytes()).hexdigest()
    index = json.loads((P5 / 'artifacts/manifest.json').read_text(encoding='utf-8'))
    entry = next(x for x in index['archives'] if x['path'] == archive_path.relative_to(P5).as_posix())
    assert entry['sha256'] == archive_sha and entry['bytes'] == archive_path.stat().st_size
    sources = {}
    with ZipFile(archive_path) as archive:
        manifest = json.loads(archive.read('DELIVERY_MANIFEST.json'))

        def read(name):
            raw = archive.read(name)
            assert sha256(raw).hexdigest() == manifest['files'][name]['sha256']
            sources[name] = {'sha256': sha256(raw).hexdigest(), 'bytes': len(raw)}
            return json.loads(raw)

        near = read('validation_result/output/development-near-6/state_result.json')
        profile = read('validation_resource_profile.json')['local_production_profile']
        target = read('validation_result/output/resource_profile/production_profile.json')
        summary = read('validation_result/output/validation_summary.json')
        audit = read('validation_audit.json')
    assert audit['audit_integrity_verified'] and audit['status'] == 'not_passed'
    assert not summary['heldout'] and summary['chosen_fantasies'] is None
    assert near['looks'][-1]['fantasies'] == 262144
    fidelities = [64, 256, 1024]
    rows = [near['looks'][-1]['comparisons'][str(f)] for f in fidelities]
    data = {'figure': STEM + '.png', 'archive_sha256': archive_sha, 'sources': sources,
            'scope': 'Saved Near development context only; not scientific optimizer efficacy',
            'validation_fantasies': 262144, 'numerical_tolerance': 0.01,
            'local_projection_ceiling_seconds': 2000, 'library_count_for_projections': 32,
            'fidelities': fidelities, 'final_validation': rows,
            'first_certificates': near['certifications'],
            'local_projection_seconds': [profile['by_fidelity'][str(f)]['projected_science_seconds']['32'] for f in fidelities],
            'local_projection_is_lower_bound': [profile['by_fidelity'][str(f)]['projection_is_lower_bound'] for f in fidelities],
            'locust_projection_seconds': [target['by_fidelity'][str(f)]['projected_science_seconds']['32'] if str(f) in target['by_fidelity'] else None for f in fidelities]}
    FIGURES.mkdir(exist_ok=True)
    (FIGURES / (STEM + '.json')).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')

    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                         'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 6.5))
    fig.subplots_adjust(left=.12, right=.98, bottom=.30, top=.80, wspace=.60)
    fig.suptitle('Why the revised planning workflow stopped', fontsize=19, fontweight='bold', y=.98)
    fig.text(.5, .895, 'Numerical accuracy and resource eligibility had to pass at the same fidelity', ha='center', color='#454b54', fontsize=12)
    ax = axes[0]
    for i, row in enumerate(rows):
        color = '#b34d40' if i < 2 else '#42745c'
        mean, upper = row['mean_reference_minus_production'], row['upper']
        ax.hlines(i, mean, upper, color=color, lw=2.8)
        ax.plot(mean, i, 'o', color=color, ms=8)
        ax.plot(upper, i, '|', color=color, ms=18, mew=2.2)
        ax.text(upper + .0013, i, f'{upper:.4f}', va='center', color=color, fontsize=10)
    ax.axvline(.01, color='#53575d', ls='--', lw=1.5)
    ax.axvline(0, color='#aeb4bc', lw=.8)
    ax.set(yticks=range(3), yticklabels=['64 futures', '256 futures', '1,024 futures'],
           ylim=(2.6, -.65), xlim=(-.006, .044),
           xlabel='Reference − production expected utility\n(native GP-property units)',
           title='Near development accuracy')
    ax.text(.0107, -.43, 'Tolerance 0.01', fontsize=10, color='#454b54')
    ax.grid(axis='x', color='#e9edf1'); ax.set_axisbelow(True)
    ax.legend(handles=[Line2D([0], [0], marker='o', color='#454b54', label='Mean → adjusted upper bound')],
              loc='lower right', fontsize=9, frameon=False)

    ax = axes[1]; ypos = np.arange(3)
    local_minutes = np.array(data['local_projection_seconds']) / 60
    ax.barh(ypos - .17, local_minutes, height=.30, color='#696c91', label='Local projection')
    for i, seconds in enumerate(data['locust_projection_seconds']):
        if seconds is not None:
            ax.barh(i + .17, seconds / 60, height=.30, color='#3c80a8', label='Locust projection' if i == 0 else None)
        else:
            ax.text(.5, i + .17, 'Not timed on Locust', va='center', fontsize=10, color='#68707a')
        prefix = '≥ ' if data['local_projection_is_lower_bound'][i] else ''
        ax.text(local_minutes[i] - .35, i - .17, prefix + f'{local_minutes[i]:.1f}', ha='right', va='center', fontsize=10, color='white')
    ax.axvline(2000 / 60, color='#b34d40', ls='--', lw=1.5)
    ax.text(2000 / 60 + .4, -.47, '33.3-min ceiling', fontsize=10, color='#a54239')
    ax.set(yticks=ypos, yticklabels=['64 futures', '256 futures', '1,024 futures'],
           ylim=(2.6, -.65), xlim=(0, 49), xlabel='Projected comparison time (minutes)',
           title='Four arms × 32 libraries')
    ax.grid(axis='x', color='#e9edf1'); ax.set_axisbelow(True)
    ax.legend(loc='lower right', fontsize=9, frameon=False)
    fig.text(.12, .10, 'Accuracy uses the final registered validation prefix; the 1,024-future certificate was first earned earlier.\n'
             'The 1,024 local timing is a lower bound from completed arms. Its Locust runtime and held-out accuracy remain untested.',
             fontsize=10, color='#4c535c', linespacing=1.6)
    fig.savefig(FIGURES / (STEM + '.png'), dpi=180, facecolor='white')
    plt.close(fig)



if __name__ == '__main__':
    main()
