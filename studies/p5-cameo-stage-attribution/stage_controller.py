"""Build the conditional E218 fork from the E215 release without changing its reference loop."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
FOLDER = "studies/p5-cameo-experimental-boundaries/"
DEFAULT = HERE.parents[2] / "Agentic-Research-Workspace/P5/artifacts/p5-experiment-0215-p5-cameo-experimental-boundaries.zip"
UPSTREAM = HERE.parent / "p5-cameo-upstream"
VERSION = "f4f1ef44a4f9dcb8fd8adba2edbcd91fd10feab3"


def digest(data):
    return sha256(data).hexdigest()


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unrecognized E215 anchor " + repr(old))
    return text.replace(old, new)


def paired_loop(raw):
    text = raw.decode("utf-8")
    text = replace_once(text, "cameo_author_loop(experiment, C, T, observe, budget, trace_enabled)",
                        "paired_loop(experiment, C, T, observe, budget, trace_enabled, prefix_count)")
    text = replace_once(text, "    [Ua, ~, ~, cluster_labels] = phase_diagram_model_AL_160718a(Xa, Ra, Sa, T, experiment);",
                        """    % E218. Only permute the acquired scans viewed by this fit.
    % Xa always stores the original measured rows in ascending paid-site order.
    donor_ids = measured_indices_just_experimental(:)';
    if numel(donor_ids) >= prefix_count
        [donor_ids, donor_rows] = local_donors(Ra, donor_ids);
        fit_scans = Xa(donor_rows,:);
    else
        fit_scans = Xa;
    end
    [Ua, ~, ~, cluster_labels] = phase_diagram_model_AL_160718a(fit_scans, Ra, Sa, T, experiment);""")
    text = replace_once(text, "    % ------------ SAMPLING -------------------",
                        """    % E218. Fix treatment timing to the matched intact stopping time.
    % The first property query is made from the already perturbed map.
    assert(numel(measured_indices_just_experimental) >= prefix_count || ~query_BO_bool, ...
        'E218:EarlySwitch','Unexpected switch before the fixed intact prefix.');
    query_BO_bool = numel(measured_indices_just_experimental) >= prefix_count;

    % ------------ SAMPLING -------------------""")
    return replace_once(text, "'phase_region', phase_region, 'property_score', BO_alpha_);",
                        "'phase_region', phase_region, 'property_score', BO_alpha_, 'donors', donor_ids);").encode()


def ei_continuation(raw):
    text = raw.decode("utf-8")
    body = text[text.index("function output = property_policy"):text.index("function output = pack_run")]
    body = replace_once(body, "property_policy(xy,measure,start,budget,mode)",
                        "ei_continuation(xy,measure,start,budget,mode,initial_count)")
    body = replace_once(body, "paid = start;", """assert(strcmp(mode,'ei'), 'E218:Acquisition','Only composition EI is eligible.');
scores = NaN(1,budget-initial_count);
paid = start;""")
    body = replace_once(body, "        next = measure(chosen);",
                        "        scores(numel(paid)+1-initial_count) = score(at);\n        next = measure(chosen);")
    body = replace_once(body, "output = describe(paid,value,failure);", """if ~isempty(failure)
    rethrow(failure)
end
output = describe(paid,value,failure);
output.selected_score = scores;""")
    return (body + text[text.index("function output = describe("):]).encode()


def stage(source, upstream):
    assert not (HERE / "registration.json").exists(), "Preserve frozen E218 registration."
    assert not list((HERE / "results").glob("panel-*.json"))
    if source.is_dir():
        root = source / FOLDER if (source / FOLDER).is_dir() else source
        read = lambda name: (root / name).read_bytes()
        archive = None
    else:
        archive = ZipFile(source)
        read = lambda name: archive.read(FOLDER + name)
    try:
        registered = json.loads(read("registration.json"))["file_sha256"]
        files = ("direct/cameo_offline.m", "direct/generated/cameo_author_loop.m",
                 "direct/generated/cameo_author_settings.m", "direct/generated/source_receipt.json",
                 "run_panel.m")
        raw = {name: read(name) for name in files}
        assert all(digest(data) == registered[name] for name, data in raw.items())
        receipt = json.loads(raw["direct/generated/source_receipt.json"])
        assert receipt["release"] == VERSION
        for name, sha in receipt["sources_sha256"].items():
            assert digest((upstream / name).read_bytes()) == sha, name
        intact = raw["direct/generated/cameo_author_loop.m"]
        prior = raw["run_panel.m"]
        branch_ei = read("bicuv-campaign/run_panel.m")
        assert ei_continuation(prior) == ei_continuation(branch_ei)
        outputs = {name: data for name, data in raw.items() if name.startswith("direct/")}
        outputs["paired_loop.m"] = paired_loop(intact)
        outputs["ei_continuation.m"] = ei_continuation(prior)
        for name, data in outputs.items():
            path = HERE / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                assert path.read_bytes() == data, name
            else:
                path.write_bytes(data)
        manifest = {
            "experiment": 218, "e215_commit": VERSION,
            "e215_inputs_sha256": {name: digest(data) for name, data in raw.items()},
            "staged_sha256": {name: digest(data) for name, data in outputs.items()},
            "upstream_sources_verified": len(receipt["sources_sha256"]),
            "same_ei_source_across_libraries": True,
            "intervention": "Local reassignment at first property decision onward, reference timetable held fixed.",
        }
        (HERE / "controller-receipt.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(manifest, indent=2))
    finally:
        if archive is not None:
            archive.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT)
    parser.add_argument("--upstream", type=Path, default=UPSTREAM)
    args = parser.parse_args()
    stage(args.source, args.upstream)
