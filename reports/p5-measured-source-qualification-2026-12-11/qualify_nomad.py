"""Join public Sm-Fe-V site metadata to HDF5 acquisition positions.

The receipt contains source hashes, matched site identifiers, and assay
completeness. Property values and diffraction intensities are never written.
"""
import ast
from hashlib import file_digest, sha256
import json
import math
from pathlib import Path
from zipfile import ZipFile

import yaml


HERE = Path(__file__).resolve().parent
PRIVATE = HERE / 'private'
UPLOAD = 'CwW9Gn7iT5qVsfh9t0o0bA'
MODALITIES = ('XRD', 'MOKE', 'EDX')
EXAMPLE_NAMES = ('NOMAD_HDF5_XRD_EXAMPLE.json', 'NOMAD_HDF5_XRD_MEASUREMENT.json',
                 'NOMAD_HDF5_XRD_RESULTS.json', 'NOMAD_HDF5_XRD_1D.json')


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def point(value):
    if len(value) != 2 or not all(finite(item) for item in value):
        raise ValueError('Expected one valid source-native wafer position.')
    return tuple(value)


def site_metadata(archive, index, modalities):
    exact = set.intersection(*modalities.values())
    result = []
    names = {f'{UPLOAD}/{record["mainfile"]}' for record in index}
    with ZipFile(archive) as bundle:
        entries = bundle.infolist()
        if (len(entries) != 230 or set(bundle.namelist()) != names | {'manifest.json'}
                or sum(entry.file_size for entry in entries) > 2_000_000 or bundle.testzip() is not None):
            raise ValueError('The filtered source inventory differs from the exact 229 public site records.')
        for entry in sorted(index, key=lambda row: row['mainfile']):
            name = entry['mainfile']
            raw = bundle.read(f'{UPLOAD}/{name}')
            data = yaml.safe_load(raw)['data']
            position = point([data['xpos'], data['ypos']])
            filename_position = point(ast.literal_eval('(' + name.removeprefix('SmFeV_3378-NEEL_')
                                                       .removesuffix('.archive.yaml').replace('_', ',') + ')'))
            if position != filename_position:
                raise ValueError('Metadata coordinates disagree with the site identifier.')
            composition = data.get('elemental_composition', [])
            components = {item['element']: item['atomic_fraction'] for item in composition}
            comp_ok = (len(composition) == 3 and set(components) == {'Sm', 'Fe', 'V'}
                       and all(finite(value) and value >= 0 for value in components.values())
                       and abs(sum(components.values()) - 1) < 1e-5)
            result.append({'entry_id': entry['entry_id'], 'mainfile': name, 'position_mm': position,
                           'sha256': sha256(raw).hexdigest(), 'finite_coercivity': finite(data.get('CoercivityHcExternal')),
                           'valid_composition': comp_ok, 'has_hdf5_modalities': position in exact})
    if len({row['position_mm'] for row in result}) != 229:
        raise ValueError('Metadata site coordinates are nonunique.')
    return result


def main():
    index_path = PRIVATE / 'nomad_entry_index.json'
    index = read(index_path)['data']
    if len(index) != 229 or {row['upload_id'] for row in index} != {UPLOAD}:
        raise ValueError('Unexpected Nomad index or upload identity.')
    paths = {name: HERE / f'NOMAD_HDF5_{name}_KEYS.json' for name in MODALITIES}
    modalities = {name: {point(ast.literal_eval(value)) for value in read(path)['inventory'] if value.startswith('(')}
                  for name, path in paths.items()}
    archive = PRIVATE / 'nomad_filtered_sites.zip'
    rows = site_metadata(archive, index, modalities)
    in_all = [row for row in rows if row['has_hdf5_modalities']]
    ready = [row for row in in_all if row['finite_coercivity'] and row['valid_composition']]
    receipt = {'dataset_doi': '10.17172/nomad.8wfe-0shj', 'dataset': 'SmFeV_3378', 'upload_id': UPLOAD,
               'physical_annealed_deposition_count': 1, 'index_sha256': digest(index_path),
               'site_metadata_zip_sha256': digest(archive), 'site_metadata_zip_bytes': archive.stat().st_size,
               'hdf5_coordinate_index_sha256': {name: digest(path) for name, path in paths.items()},
               'hdf5_example_sha256': {name: digest(HERE / name) for name in EXAMPLE_NAMES},
               'hdf5_coordinate_counts': {name: len(value) for name, value in modalities.items()},
               'nomad_index_site_count': len(rows), 'three_way_hdf5_site_count': len(in_all),
               'joint_complete_coercivity_and_composition_count': len(ready),
               'three_way_missing_finite_coercivity_count': sum(not row['finite_coercivity'] for row in in_all),
               'three_way_missing_valid_composition_count': sum(not row['valid_composition'] for row in in_all),
               'all_spectrum_values_validated': False, 'optimization_started': False,
               'scope': 'Target-blind eligibility. Matches exact archived nominal wafer coordinates and verifies a measured XRD array schema at an exemplar. Full spectrum array verification before a future replay remains open.',
               'site_receipts': rows}
    with (HERE / 'SMFEV_COMPLETE_SITE_JOIN.json').open('x', encoding='utf-8') as output:
        json.dump(receipt, output, indent=2, allow_nan=False)
        output.write('\n')
    print(json.dumps({key: receipt[key] for key in ('nomad_index_site_count', 'hdf5_coordinate_counts',
                       'three_way_hdf5_site_count', 'joint_complete_coercivity_and_composition_count',
                       'three_way_missing_finite_coercivity_count', 'three_way_missing_valid_composition_count')}))


if __name__ == '__main__':
    main()
