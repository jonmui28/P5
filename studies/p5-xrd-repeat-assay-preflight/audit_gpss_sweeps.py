"""Audit raw sweep boundaries in the previously pinned GPSS 400 C campaign."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha1
from io import StringIO
import json
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen


PIN = Path("studies/p5-gpss-long-horizon-xrd-replay/GPSS_SOURCE_VERIFICATION.json")


def get_bytes(url):
    for delay in (1, 2, None):
        try:
            with urlopen(url, timeout=12) as response:
                return response.read(2_000_000)
        except (URLError, TimeoutError):
            if delay is None:
                raise
            sleep(delay)


def inspect_sweep(url, record):
    body = get_bytes(url + quote(record["folder"]) + "/eis_data.csv")
    actual = sha1(f"blob {len(body)}\0".encode("ascii") + body).hexdigest()
    if actual != record["eis_blob_sha1"]:
        raise ValueError(f"Unpinned GPSS record {record['sample_id']}")
    measurements = list(csv.DictReader(StringIO(body.decode("utf-8-sig"))))
    frequencies = [float(row["Frequency [Hz]"]) for row in measurements]
    return {"sample_id": record["sample_id"], "records": len(frequencies),
            "process_counts": dict(Counter(row["Process"] for row in measurements)),
            "frequency_repeats": len(frequencies) - len(set(frequencies)),
            "frequency_increases": sum(a < b for a, b in zip(frequencies, frequencies[1:]))}


def audit(project):
    pin = json.loads((project / PIN).read_bytes())
    source = "https://raw.githubusercontent.com/CederGroupHub/alab_gpss_public/" + pin["commit_sha1"] + "/"
    rows = [row for row in pin["records"] if row["temperature"] == 400]
    if len(rows) != 167:
        raise ValueError("The fixed-400 C GPSS roster has changed")
    with ThreadPoolExecutor(max_workers=8) as workers:
        sweeps = list(workers.map(lambda row: inspect_sweep(source, row), rows))
    typical = [row for row in sweeps if row["records"] == 60 and len(row["process_counts"]) == 1 and
               row["frequency_repeats"] == 0 and row["frequency_increases"] == 0]
    return {"source_commit": pin["commit_sha1"], "temperature_celsius": 400,
            "matched_eis_files": len(sweeps), "single_monotone_60_point_sweep": len(typical),
            "other_file_shapes": [row for row in sweeps if row not in typical],
            "audited_fields": ["Process", "Frequency [Hz]"],
            "purpose": "Detect explicitly archived independent same-specimen impedance sweeps; no conductivity fitted."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.project), indent=2))
