"""Read only physical IDs from passive pickle records; never load target arrays."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from inert_pickle_metadata import parse, function_name, Symbol

HERE=Path(__file__).resolve().parent


def main():
    archive=HERE/'private/NMF_illdiff.zip'
    with ZipFile(archive) as source:
        raw=source.read('NMF_illdiff/base_plates&samples.pck')
    root,_=parse(raw)
    assert function_name(root)==('pandas.core.frame','DataFrame')
    manager=root.state['_data']
    assert function_name(manager)==('pandas.core.internals.managers','BlockManager')
    axes,blocks,item_indices,extra=manager.state
    def string_index(node):
        assert function_name(node)==('pandas.core.indexes.base','_new_Index')
        array=node.args[1]['data']
        assert function_name(array)==('numpy.core.multiarray','_reconstruct')
        result=array.state[4]
        assert isinstance(result,list) and all(isinstance(x,str) for x in result)
        return result
    pairs=[]
    for block,index in zip(blocks,item_indices):
        names=string_index(index)
        if 'ps' not in names:continue
        assert function_name(block)==('numpy.core.multiarray','_reconstruct')
        version,shape,dtype,fortran,flat=block.state
        assert dtype.args[0]=='O8' and shape==(2,335) and isinstance(flat,list)
        column=names.index('ps')
        pairs=list(flat[column::shape[0]]) if fortran else list(flat[column*shape[1]:(column+1)*shape[1]])
    assert len(pairs)==335 and len(set(pairs))==335
    assert all(isinstance(p,tuple) and len(p)==2 and all(isinstance(v,int) for v in p) for p in pairs)
    instance=HERE/'private/Bi-Cu-V307_inst_Q300.txt'
    fields={line.split('=',1)[0]:line.split('=',1)[1] for line in instance.read_text().splitlines() if '=' in line and not line.startswith('//')}
    xrd=set(zip(map(int,fields['plate_id'].split(',')),map(int,fields['sample_no'].split(','))))
    assert len(xrd)==307 and {plate for plate,sample in xrd}=={2783}
    print(json.dumps({'status':'physical_metadata_recovered_join_rejected','measured_metadata_rows':335,'unique_measured_physical_pairs':335,
        'measured_plate_counts':{str(p):sum(a==p for a,b in pairs) for p in sorted({a for a,b in pairs})},
        'XRD_plate_counts':{'2783':307},'exact_physical_ID_intersection':len(set(pairs)&xrd),
        'pickle_globals_dispatched':0,'target_float_blocks_decoded':0,'source_archive_sha256':sha256(archive.read_bytes()).hexdigest(),
        'metadata_pickle_sha256':sha256(raw).hexdigest(),'XRD_instance_sha256':sha256(instance.read_bytes()).hexdigest(),
        'parser_sha256':sha256((HERE/'inert_pickle_metadata.py').read_bytes()).hexdigest(),
        'recovery_script_sha256':sha256(Path(__file__).read_bytes()).hexdigest()}))


if __name__=='__main__':main()
