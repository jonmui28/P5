"""Generate the same verified-copy reclaim procedure for E66's completed preflight."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
source=(HERE/'reclaim_e65_duplicates.py').read_text(encoding='utf-8')
source=source.replace('E65','E66').replace("OLD=HERE.parent/'p5-candidate-selection-repair'",'OLD=HERE')
source=source.replace('science','preflight').replace('e65','e66')
source=source.replace("manifest=read(OLD/'DELIVERY_MANIFEST.json')","manifest=read(OLD/'checkpoint_preflight_manifest.json')")
source=source.replace("def main():\n", "def main():\n    checkpoint=read(HERE/'checkpoint_preflight_receipt.json')\n    if checkpoint['remote_verification_pending']:raise ValueError('GitHub checkpoint verification required.')\n    if digest(HERE/'checkpoint_preflight_manifest.json')!=checkpoint['manifest_sha256']:raise ValueError('Checkpoint manifest changed.')\n")
target=HERE/'reclaim_preflight_duplicates.py'
if target.exists():raise ValueError('Preserve existing helper.')
target.write_text(source,encoding='utf-8',newline='\n')
print('Prepared guarded preflight duplicate reclaim helper; no cleanup executed.')
