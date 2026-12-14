"""Extract whitelisted diffraction fields from the 37 charged E114 initial lots."""
import concurrent.futures
import hashlib
import json
import math
from pathlib import Path
import re
import time
from urllib.parse import quote
from urllib.request import Request, urlopen

import numpy as np


HERE = Path(__file__).parent
RELEASE = HERE.parents[1] / "p5-e114/release"
COMMIT = "1be61e7751553d6725d9bd1825dabf7ced186101"
REG_SHA = "81597823ad8076b4d68be4e27e2e570943f202f1851b88d6e491db9bce9f36e2"
PUBLIC_SHA = "e28b6d6a3e25cf5bf6443f0bdbb4ca5cd0c17c0f79ea722b1ad675832a17d0d0"
PATH_RE = re.compile(r"data/(\d{3})_[A-Za-z0-9.+_-]+/manual_refinement\.lst")
NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?"
PHASE = re.compile(r"(?im)^[ \t]*Local parameters and GOALs for phase[ \t]+([^\r\n]+)$")
REFLECTIONS = re.compile(r"(?im)^[ \t]*Bragg reflections for phase\b")
SAFE_LABEL = re.compile(r"[A-Za-z0-9_ .:+()/-]+")
FORMULA = re.compile(r"(?:[A-Z][a-z]?(?:\d+(?:\.\d+)?)?)+")
RELATIVE_SUM_ATOL = 1e-10
RAW_SCALE_MIN_TOTAL = 1e-12


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def raw_check(path, expected):
    data = path.read_bytes()
    check(sha256(data) == expected, f"Input hash mismatch for {path.name}")
    return data


def registration():
    config = json.loads(raw_check(RELEASE / "registration.json", REG_SHA).decode("utf-8-sig"))
    raw_check(RELEASE / "public.npz", PUBLIC_SHA)
    with np.load(RELEASE / "public.npz", allow_pickle=False) as src:
        public_ids = [int(i) for i in src["ids"]]
    check(config["site_ids"] == public_ids == list(range(352)), "Public index mismatch")
    groups = [start["sites"] for start in config["starts"]]
    check(len(groups) == 12 and all(len(g) == len(set(g)) == 12 for g in groups), "Wrong initialization layout")
    counts = {i: sum(i in g for g in groups) for i in set().union(*map(set, groups))}
    check(len(counts) == 37 and sum(counts.values()) == 144 and set(counts) <= set(public_ids), "Wrong counted lots")
    return counts


def extract_optional(match, converter):
    return converter(match.group(1)) if match else None


def normalize_formula(label, spacegroup):
    # Native ICSD labels concatenate the space-group number before "icsd".
    # Large integer runs in hand/generated names may encode suppressed decimal
    # points. Preserve the exact original label without resolving such formulas.
    suffix = re.search(r"(?i)(?:[_-]?icsd[_-]?\d+(?:none)?)$", label)
    candidate = label[:suffix.start()] if suffix else label
    if suffix:
        if spacegroup and candidate.endswith(str(spacegroup)):
            candidate = candidate[:-len(str(spacegroup))]
        else:
            return None, "native ICSD label suffix does not match the reported space group"
    candidate = candidate.strip("_-")
    if not FORMULA.fullmatch(candidate):
        return None, "native phase label gives a family or name without an unambiguous formula"
    if any(float(number) > 64 for number in re.findall(r"\d+(?:\.\d+)?", candidate)):
        return None, "large integer stoichiometry in source label may encode suppressed decimals"
    return candidate, None


def phases_from_listing(text):
    heads = list(PHASE.finditer(text))
    phases = []
    for idx, head in enumerate(heads):
        next_pos = heads[idx + 1].start() if idx + 1 < len(heads) else len(text)
        phase_block = text[head.end():next_pos]
        reflec = REFLECTIONS.search(phase_block)
        if reflec:
            phase_block = phase_block[:reflec.start()]
        label = head.group(1).strip()
        check(SAFE_LABEL.fullmatch(label), "Unexpected phase-label characters")
        find = lambda key, pattern: re.search(rf"(?im)^[ \t]*{key}[ \t]*=[ \t]*({pattern})", phase_block)
        spacegroup = extract_optional(find("SpacegroupNo", r"\d{1,3}[ \t]*(?=\r?$)"), int)
        hermann = extract_optional(find("HermannMauguin", r"[A-Za-z0-9 _/()\-]+"), str)
        rphase = extract_optional(find("Rphase", NUM + r"(?=[ \t]*%)"), float)
        scale_method = extract_optional(find("GEWICHT", r"[A-Za-z][A-Za-z0-9_]*"), str)
        mean = re.search(rf"(?i)\bMeanValue\(GEWICHT\)[ \t]*=[ \t]*({NUM})(?:[ \t]*\+[-/](?:-)?[ \t]*({NUM}))?", phase_block)
        direct = re.search(rf"(?im)^[ \t]*GEWICHT[ \t]*=[ \t]*({NUM})(?:[ \t]*\+[-/](?:-)?[ \t]*({NUM}))?", phase_block)
        scale = mean if mean else direct
        raw = float(scale.group(1)) if scale else None
        esd = float(scale.group(2)) if scale and scale.group(2) else None
        formula, formula_limitation = normalize_formula(label, spacegroup)
        phase = {
            "source_phase_label": label,
            "phase_heading_line": 1 + text.count("\n", 0, head.start()),
            "nominal_formula_text": formula,
            "formula_limitation": formula_limitation,
            "space_group_number": spacegroup,
            "hermann_mauguin": hermann.strip() if hermann else None,
            "rphase_percent": rphase,
            "orientation_scale_mode": scale_method,
            "weight_raw_kind": "MeanValue(GEWICHT)" if mean else ("GEWICHT" if direct else None),
            "weight_raw_value": raw,
            "weight_raw_esd": esd,
            "weight_line": 1 + text.count("\n", 0, head.end() + scale.start()) if scale else None,
            "relative_listed_phase_weight_fraction": None,
        }
        phases.append(phase)
    return phases


def parse(data):
    text = data.decode("utf-8-sig")
    phases = phases_from_listing(text)
    metric_lines = [line for line in text.splitlines() if re.match(r"^\s*Rp\s*=", line, re.I)]
    profile = {}
    if len(metric_lines) == 1:
        for name in ("Rp", "Rwp", "Rpb", "Rexp"):
            match = re.search(rf"\b{name}[ \t]*=[ \t]*({NUM})[ \t]*%", metric_lines[0], re.I)
            profile[name.lower() + "_percent"] = float(match.group(1)) if match else None
    raw = [p["weight_raw_value"] for p in phases]
    weights_present = bool(phases) and all(v is not None and math.isfinite(v) and v >= 0 for v in raw)
    total = sum(raw) if weights_present else None
    internal_standard = bool(re.search(r"(?im)^[ \t]*ISTD(?:Q)?[ \t]*=", text))
    if total is not None and total > RAW_SCALE_MIN_TOTAL and not internal_standard:
        for p in phases:
            p["relative_listed_phase_weight_fraction"] = p["weight_raw_value"] / total
        check(abs(sum(p["relative_listed_phase_weight_fraction"] for p in phases)-1) <= RELATIVE_SUM_ATOL, "Normalized weight sum")
    flags = []
    if not phases or any(p["space_group_number"] is None or not 1 <= p["space_group_number"] <= 230 for p in phases):
        flags.append("missing_or_invalid_phase_reference")
    if len({p["source_phase_label"] for p in phases}) != len(phases):
        flags.append("duplicate_phase_labels_preserved")
    if len({p["space_group_number"] for p in phases}) != len(phases):
        flags.append("repeated_space_group_not_merged")
    if any(p["nominal_formula_text"] is None for p in phases):
        flags.append("one_or_more_literal_formulas_unresolved")
    if not weights_present or total <= RAW_SCALE_MIN_TOTAL:
        flags.append("relative_weights_unavailable")
    elif internal_standard:
        flags.append("internal_standard_detected_no_relative_weights_computed")
    if not profile or profile.get("rwp_percent") is None:
        flags.append("missing_or_ambiguous_global_rwp")
    return {"global_profile":profile,"raw_scale_total":total,"internal_standard_marker":internal_standard,
            "phases":phases,"annotation_flags":flags}


def fetch(counted, entry):
    match = PATH_RE.fullmatch(entry["path"])
    lot = entry["lot_id"]
    check(match and int(match.group(1)) == lot and lot in counted, "Non-counted source path")
    check(0 < entry["bytes"] <= 32768 and re.fullmatch(r"[0-9a-f]{40}",entry["git_blob_sha1"]), "Untrusted source length or hash")
    url = "https://raw.githubusercontent.com/CederGroupHub/alab_gpss_public/" + COMMIT + "/" + quote(entry["path"],safe="/")
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent":"P5-E114-counted-source-audit"}), timeout=12) as source:
                data = source.read(entry["bytes"] + 1)
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(attempt+1)
    git_hash = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    check(len(data) == entry["bytes"] and git_hash == entry["git_blob_sha1"], f"Git blob SHA-1/length mismatch for lot {lot}")
    return {
        "lot_id":lot, "initialization_appearances":counted[lot],
        "upstream_path":entry["path"], "upstream_url":url, "git_blob_sha1": git_hash,
        "source_bytes":len(data), "source_sha256":sha256(data),
        **parse(data),
    }


def main():
    counted = registration()
    catalogue = json.loads((HERE/"counted_source_paths.json").read_text(encoding="utf-8-sig"))
    check(catalogue["commit"] == COMMIT, "Wrong GitHub commit")
    entries = catalogue["counted_file_entries"]
    check(len(entries) == 37 and set(counted) == {p["lot_id"] for p in entries}, "Manifest does not match the charged initialization")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        reports = list(executor.map(lambda item: fetch(counted,item), entries))
    reports.sort(key=lambda row: row["lot_id"])
    check(len(reports) == 37 and {p["lot_id"] for p in reports} == set(counted), "Output lot coverage")
    output = {
        "annotation_schema": "e114-counted-manual-bgmn-v1",
        "data_use": "Evaluation-only reference from the source authors' post-campaign diffraction reinspection. The report characterizes their fits to the same scans and is not an independent assay or a campaign training source.",
        "upstream_commit": COMMIT,
        "registration_sha256": REG_SHA,
        "public_index_sha256": PUBLIC_SHA,
        "lot_count": len(reports),
        "phase_count": sum(len(p["phases"]) for p in reports),
        "relative_weight_definition": "MeanValue(GEWICHT) or literal numeric GEWICHT divided by the sum over this listing's modelled phases when all weights are finite and nonnegative and no internal standard marker is present. Not an absolute mass balance, and does not quantify unknown or amorphous components. No uncertainty propagated from raw phase terms without full model covariance.",
        "weight_reference":"https://www.profex-xrd.org/wp-content/uploads/2022/04/Profex-BGMN-Part-3-UI-Reference-EN.pdf#page=47",
        "raw_scale_min_total": RAW_SCALE_MIN_TOTAL,
        "normalized_sum_absolute_tolerance": RELATIVE_SUM_ATOL,
        "manual_scope_and_limitations": "Authors note preferred-orientation spinel overfitting and missed low-intensity or overlapping phases. The native phase labels and residuals are preserved. No label is treated as true solely due to low residual, no threshold on residual drives admission, and no structural template coverage is declared by this parser.",
        "source_methods":"https://arxiv.org/html/2604.11957v1#S4.SS3",
        "raw_lookups":"Only the verified counted manual_refinement.lst files were fetched. All other fields were discarded and raw content was not written or emitted.",
        "lots":reports,
    }
    dest = HERE/"counted_manual_phase_annotations.json"
    dest.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n",encoding="utf8")
    print(json.dumps({
        "lot_count":output["lot_count"],"phase_count":output["phase_count"],
        "relative_weight_lots":sum(bool(p["phases"]) and all(row["relative_listed_phase_weight_fraction"] is not None for row in p["phases"]) for p in reports),
        "flag_counts":{flag:sum(flag in p["annotation_flags"] for p in reports) for flag in set().union(*(set(row["annotation_flags"]) for row in reports))},
        "annotation_sha256":sha256(dest.read_bytes()),
    },indent=2))


if __name__ == "__main__":
    main()
