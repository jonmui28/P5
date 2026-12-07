"""Verify archives against GitHub tree entries bound to their commit response."""
from hashlib import sha1,sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
P5=Path('C:/Users/jonmu/Documents/Agentic-Research-Workspace/P5')

def main():
    tree_path=Path(sys.argv[1]);commit=sys.argv[2]
    tree=json.loads(tree_path.read_text(encoding='utf-8'))
    if (tree.get('truncated') or tree.get('commit_sha')!=commit
            or tree['sha']!=tree.get('commit_tree_sha')):
        raise ValueError('Archive entries from the exact commit-bound complete tree required.')
    entries={r['path']:r for r in tree['tree']}
    manifest=json.loads((P5/'artifacts/manifest.json').read_text())
    rows=[]
    for item in manifest['archives']:
        path=P5/item['path'];n=path.stat().st_size;blob=sha1(b'blob '+str(n).encode()+b'\0');content=sha256()
        with path.open('rb') as stream:
            for chunk in iter(lambda:stream.read(1024**2),b''):blob.update(chunk);content.update(chunk)
        remote=entries[item['path']]
        if (remote['type']!='blob' or remote['size']!=n or remote['sha']!=blob.hexdigest()
                or item['bytes']!=n or item['sha256']!=content.hexdigest()):raise ValueError('Archive differs: '+item['path'])
        rows.append({'path':item['path'],'git_blob_sha':blob.hexdigest(),'bytes':n,'sha256':content.hexdigest(),'verified':True})
    receipt={'verified':True,'repository':'https://github.com/jonmui28/P5','verified_commit':commit,
        'remote_tree_sha':tree['sha'],'archives':rows,'archive_count':len(rows),
        'total_archive_bytes':sum(r['bytes'] for r in rows),
        'verification_method':'GitHub REST tree blob SHA/size equals streamed local Git blob hash and SHA256 manifest for every archive.'}
    raw=json.dumps(receipt,indent=2)+'\n'
    (HERE/'checkpoint_backup_verification.json').write_text(raw,encoding='utf-8')
    (P5/'artifacts/github-backup-verification.json').write_text(raw,encoding='utf-8')
    if len(sys.argv)>3:
        phase=sys.argv[3]
        path=HERE/('delivery_receipt.json' if phase=='final' else 'checkpoint_'+phase+'_receipt.json')
        checkpoint=json.loads(path.read_text())
        checkpoint.update(remote_verification_pending=False,verified_remote_commit=commit,
            verified_git_blob_shas={Path(c['path']).name:entries['artifacts/'+Path(c['path']).name]['sha'] for c in checkpoint['components']})
        path.write_text(json.dumps(checkpoint,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'verified_commit':commit,'archive_count':len(rows),'total_archive_bytes':receipt['total_archive_bytes']}))

if __name__=='__main__':main()
