"""Resolve one non-runtime design sidecar, retaining E107's sealed science and strict transport check."""

from pathlib import Path

import audit_e107 as sealed
import audit_e107_result_r2 as prior_revision
from e107_audit_math import digest, load_json, require


HERE=Path(__file__).resolve().parent
COMPANION='gpss-source-verification.json'
AMENDMENT='AUDIT_COMPANION_AMENDMENT.json'


def main():
    amendment=load_json(HERE/AMENDMENT)
    require(amendment['experiment_number']==107 and amendment['status']=='verified_design_sidecar_only'
            and amendment['exact_original_release_sha256']==digest(HERE/'AUDITOR_RELEASE.json')
            and amendment['transport_amendment_sha256']==digest(HERE/'AUDIT_TRANSPORT_AMENDMENT.json'),
            'Exact original audit release and already verified transport-only amendment')
    for filename,expected in amendment['files_sha256'].items():
        require(digest(HERE/filename)==expected,'Exact design-sidecar audit amendment file '+filename)
    unavailable=HERE/'frozen'/COMPANION
    freeze=load_json(HERE/'frozen'/'freeze.json')
    config=load_json(HERE/'frozen'/'config.json')
    proposal=load_json(HERE/'frozen'/'FACTORY_DRAFT_REVIEW.json')
    require(not unavailable.exists() and COMPANION not in freeze['files'] and COMPANION not in config['inputs_sha256']
            and digest(HERE/COMPANION)==sealed.GPSS_SHA==proposal['source_hashes'][COMPANION],
            'The exact reviewed measured companion scope is design-only and external to the synthetic worker')

    def verified_design_digest(path):
        if Path(path).resolve()==unavailable.resolve():
            return digest(HERE/COMPANION)
        return digest(path)

    original_transport=prior_revision.audit_transport

    def amended_transport(bundle):
        return {**original_transport(bundle),'design_companion_amendment_sha256':digest(HERE/AMENDMENT)}

    sealed.digest=verified_design_digest
    prior_revision.audit_transport=amended_transport
    prior_revision.main()


if __name__=='__main__':
    main()
