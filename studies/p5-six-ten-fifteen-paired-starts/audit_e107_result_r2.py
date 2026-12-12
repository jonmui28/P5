"""Apply only the independently versioned stricter transport check to sealed E107 science."""

from pathlib import Path

import audit_e107 as sealed
from e107_audit_math import digest, load_json, require
from e107_transport_audit_r2 import audit_transport


HERE=Path(__file__).resolve().parent
AMENDMENT='AUDIT_TRANSPORT_AMENDMENT.json'


def main():
    receipt=load_json(HERE/AMENDMENT)
    require(receipt['experiment_number']==107 and receipt['status']=='verified_transport_only'
            and receipt['original_auditor_release_sha256']==digest(HERE/'AUDITOR_RELEASE.json')
            and receipt['frozen_config_sha256']==sealed.CONFIG_SHA
            and receipt['single_job_id']=='190299','Original approved E107 scope and physical job')
    for filename,expected in receipt['files_sha256'].items():
        require(digest(HERE/filename)==expected,'Preserved original or exact amended verifier file '+filename)

    def checked(bundle):
        return {**audit_transport(bundle),'transport_amendment_sha256':digest(HERE/AMENDMENT),
                'independent_transport_revision_sha256':digest(HERE/'e107_transport_audit_r2.py')}

    sealed.audit_transport=checked
    sealed.result()
    print('E107 independent result PASS with strict reviewed transport check',flush=True)


if __name__=='__main__':
    main()
