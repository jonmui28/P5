"""Read HDF5 structure through the public NOMAD offset/length API.

Only fixed-length responses are accepted. The default command inspects types,
names, and shapes, without reading property or diffraction array values.
"""
from collections import defaultdict
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import time

import h5py


URL = ('https://nomad-lab.eu/prod/v1/api/v1/uploads/CwW9Gn7iT5qVsfh9t0o0bA/'
       'raw/datasets/SmFeV_3378.hdf5')
SIZE = 1_471_049_206
BLOCK_BYTES = 65_536


class NomadFile(io.RawIOBase):
    def __init__(self, cache, maximum_blocks):
        super().__init__()
        self.position = 0
        self.cache = cache
        self.maximum_blocks = maximum_blocks
        self.used = set()
        cache.mkdir(exist_ok=True, parents=True)

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.position, io.SEEK_END: SIZE}[whence]
        if base + offset < 0:
            raise ValueError('Cannot seek before byte zero.')
        self.position = base + offset
        return self.position

    def fetch(self, index):
        offset = index * BLOCK_BYTES
        count = min(BLOCK_BYTES, SIZE - offset)
        path = self.cache / f'{index:05}.block'
        self.used.add(index)
        if len(self.used) > self.maximum_blocks:
            raise OSError('The bounded HDF5 metadata probe reached its block limit.')
        if not path.exists():
            url = f'{URL}?offset={offset}&length={count}&compress=false&ignore_mime_type=true'
            time.sleep(.75)
            segment = subprocess.run(['curl.exe', '-fsS', '--max-time', '18', '--max-filesize', str(count),
                                      '--retry', '3', '--retry-max-time', '20', '-H', 'Accept-Encoding: identity', url],
                                     check=True, capture_output=True).stdout
            if len(segment) != count:
                raise OSError(f'Expected {count} bounded bytes at offset {offset}, received {len(segment)}.')
            with path.open('xb') as stream:
                stream.write(segment)
        segment = path.read_bytes()
        if len(segment) != count:
            raise OSError(f'Unexpected cached length for block {index}.')
        return segment

    def readinto(self, buffer):
        count = min(len(buffer), max(0, SIZE - self.position))
        written = 0
        while written < count:
            index, offset = divmod(self.position, BLOCK_BYTES)
            current = self.fetch(index)
            consumed = min(count - written, len(current) - offset)
            buffer[written:written + consumed] = current[offset:offset + consumed]
            self.position += consumed
            written += consumed
        return written

    def receipt(self):
        return {'source': URL, 'file_bytes': SIZE, 'block_size': BLOCK_BYTES, 'retrieved_block_count': len(self.used),
                'block_sha256': {str(index): hashlib.sha256((self.cache / f'{index:05}.block').read_bytes()).hexdigest()
                                 for index in sorted(self.used)}}


def describe(group):
    return {name: ({'shape': list(obj.shape), 'dtype': str(obj.dtype)} if isinstance(obj, h5py.Dataset)
                   else {'group_children': len(obj)}) for name, obj in group.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--group', default='/')
    parser.add_argument('--child-inventory', action='store_true')
    parser.add_argument('--names-only', action='store_true')
    parser.add_argument('--maximum-blocks', type=int, default=128)
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    cache = Path(__file__).resolve().parent / 'private' / 'nomad_hdf5_blocks'
    with NomadFile(cache, args.maximum_blocks) as source, h5py.File(source, 'r', driver='fileobj') as data:
        group = data[args.group]
        if args.names_only:
            inventory = list(group.keys())
        elif args.child_inventory:
            common = defaultdict(list)
            for name, child in group.items():
                shape_map = describe(child) if isinstance(child, h5py.Group) else {'shape': list(child.shape)}
                common[json.dumps(shape_map, sort_keys=True)].append(name)
            inventory = [{'shape_map': json.loads(key), 'children': names} for key, names in common.items()]
        else:
            inventory = describe(group)
        receipt = {'group': args.group, 'array_values_read': False, 'inventory': inventory, **source.receipt()}
    if args.receipt:
        with args.receipt.open('x', encoding='utf-8') as output:
            json.dump(receipt, output, indent=2)
            output.write('\n')
    print(json.dumps({'group': args.group, 'inventory': inventory, 'retrieved_blocks': receipt['retrieved_block_count']}))


if __name__ == '__main__':
    main()
