"""Factory entry point for P5's local Phase 1 structure replay."""
import json
from pathlib import Path
import sys


def main():
    request_path, response_path = map(Path, sys.argv[1:])
    request = json.loads(request_path.read_text(encoding="utf-8"))
    if request["measurement_id"].split(":", 1)[0] == "p5-phase1-structure-v1":
        from experiments.p5_phase1_structure import measure

        measure(request_path, response_path)
        return
    raise NotImplementedError(f"No measurement implemented for {request['measurement_id']}.")


if __name__ == "__main__":
    main()
