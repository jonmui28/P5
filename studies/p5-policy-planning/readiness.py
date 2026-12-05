"""Read-only storage and SSH readiness; never reserves a scientific job."""
import json
from pathlib import Path
import sys

from research_factory.ssh_campaign import _ssh, read_target

HERE = Path(__file__).resolve().parent
PROFILE = Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5/programs/locust-worker.json')

def main():
    target = read_target(PROFILE)
    sys.path.insert(0, str(HERE.parent/'p5-spectral-replication'))
    from quota_preflight import read_quota
    report = read_quota(target,minimum_free_mib=384,allow_small_archive=True)
    (HERE/'readiness_quota.json').write_text(json.dumps(report,indent=2)+'\n')
    command = ('pwd; df -Pk . /tmp /scratch /localscratch /project 2>/dev/null; '
               'for p in /scratch /localscratch /project; do '
               'if test -d "$p"; then ls -ld "$p"; fi; done')
    storage = _ssh(target,command).decode()
    (HERE/'readiness_storage.txt').write_text(storage)
    print(json.dumps({'ssh_connected':True,'home_free_mib':report['free_mib'],
                     'generic_384mib_guard_passes':report['headroom_passes'],
                     'read_only_storage_observation':storage}))

if __name__ == '__main__':main()
