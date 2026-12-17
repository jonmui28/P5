"""Stage exact compact MXY_DB archive members without opening scientific values."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import subprocess
from zipfile import ZipFile
import zlib


DOWNLOAD = "https://ndownloader.figshare.com/files/37819227"
SOURCE_DOI = "10.6084/m9.figshare.21308157.v1"
ZIP_BYTES = 4277625594
PUBLISHER_MD5 = "ca640d5ed0935439248b1db427570616"
TAIL_SHA256 = "2fcd58e8576e49a6a56e851568916a9486d23cf82866562e40278adf2e107ec5"
MEMBERS = {
    "structural_index.sealed.csv": ("MXY_DB/datasets/VASP_structural_relaxations/info.csv", 0x55F9FABC),
    "1T_relaxed.sealed.db": ("MXY_DB/datasets/ASE_databases/1T_relaxed.db", 0x9C8EFDA0),
    "2H_relaxed.sealed.db": ("MXY_DB/datasets/ASE_databases/2H_relaxed.db", 0xD3CBDF8A),
    "publisher_db_gen.py.txt": ("MXY_DB/scripts/db_gen.py", 0xA883E079),
}


def get_range(start, end):
    result = subprocess.check_output(["curl.exe", "-fsSL", "--max-time", "45", "--retry", "2", "--range",
                                      f"{start}-{end}", "--write-out", "%{http_code}", DOWNLOAD])
    if result[-3:] != b"206" or len(result[:-3]) != end - start + 1:
        raise ValueError("publisher range response does not match the requested bytes")
    return result[:-3]


def read_member(tail, entry):
    header_offset = ZIP_BYTES - len(tail) + entry.header_offset
    header = struct.unpack("<IHHHHHIIIHH", get_range(header_offset, header_offset + 29))
    if header[0] != 0x04034B50 or header[3] != 8 or header[2] & 1:
        raise ValueError("unexpected local ZIP member header")
    start = header_offset + 30 + header[-2] + header[-1]
    value = zlib.decompress(get_range(start, start + entry.compress_size - 1), -15)
    if len(value) != entry.file_size or zlib.crc32(value) != entry.CRC:
        raise ValueError("exact ZIP member CRC/size verification failed")
    return value


def save_immutable(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"immutable sealed source file differs: {path.name}")
    else:
        with path.open("xb") as output:
            output.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    args = parser.parse_args()
    tail = (args.base / "mxy_zip_tail.opaque").read_bytes()
    if len(tail) != 524288 or hashlib.sha256(tail).hexdigest() != TAIL_SHA256:
        raise ValueError("publisher central-directory metadata does not match its pin")
    rows = {}
    with ZipFile(io.BytesIO(tail)) as index:
        for local, (path, crc) in MEMBERS.items():
            entry = index.getinfo(path)
            if entry.CRC != crc:
                raise ValueError("publisher ZIP member does not match the frozen CRC pin")
            contents = read_member(tail, entry)
            save_immutable(args.base / local, contents)
            rows[local] = {"publisher_member": path, "archive_member_crc32": f"{crc:08x}",
                           "bytes": len(contents), "sha256": hashlib.sha256(contents).hexdigest()}
    receipt = {"release": SOURCE_DOI, "download": DOWNLOAD, "zip_bytes": ZIP_BYTES,
               "publisher_declared_zip_md5": PUBLISHER_MD5, "verified_zip_tail_sha256": TAIL_SHA256,
               "members": rows, "geometry_values_decoded": False, "energy_values_decoded": False}
    body = (json.dumps(receipt, indent=2) + "\n").encode()
    save_immutable(args.base / "sealed_source_receipt.json", body)
    print(f"Verified {len(rows)} publisher member CRCs and sealed their exact bytes.")


if __name__ == "__main__":
    main()
