"""One explicitly small mathematical end-to-end serialization fixture, not resource sizing."""
from pathlib import Path
import os
from threadpoolctl import threadpool_limits
import numpy as np
import worker
import generator as gen
import joint_gp as gp


def main():
    root=Path(__file__).resolve().parent
    bank=gp.build_priors(gp.ternary_grid()[np.linspace(0,350,30,dtype=int)])
    output=root/'test_artifacts/small_mathematical_fixture'
    records,summary=worker.run_study(output,1,purpose='mathematical_fixture',library_seed_base=gen.TOY_LIBRARY_BASE+4,master_seed=gen.TOY_MASTER_SEED,bank=bank)
    assert len(records)==4 and all(row['experiments_used']==20 for row in records)
    aliases=__import__('json').loads((output/'forecast_aliases.json').read_text())
    assert len(aliases['aliases'])==1
    for record in records:assert worker.resolve_forecast(output,record).is_file()
    worker.write_json(root/'test_artifacts/small_fixture_integrity.json',{'all_integrity_checks_pass':True,
        'purpose':'N30 mathematical/serialization only; no native gate, development/science world or timing/resource inference',
        'library_count':1,'episodes':4,'experiment_count_per_episode':20,'exact_null_alias_count':1,
        'implementation_sha256':worker.source_pins()})
    print('Small N30 four-arm saved-packet/alias integrity fixture PASS; no native study evaluated.')

if __name__=='__main__':
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
    with threadpool_limits(limits=1):main()
