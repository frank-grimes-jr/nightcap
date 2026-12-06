"""Export completed native evidence and prepare the paired operator's metadata."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import successor_build as build


def copy(remote, destination):
    subprocess.run(["docker", "cp", build.CONTAINER + ":" + remote, str(destination)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=build.EXPECTED, required=True)
    args = parser.parse_args()
    target = args.target
    root = build.ROOT
    successor_binding = root / 'docs/releases/berserker-twin-grip/dual-wield/native-binding.json'
    if build.sha(successor_binding) != '029b7d23b5107bb75fa528f1eee9b5e0ca63ed799d6a7c4066c505c450123573':
        raise RuntimeError('Reviewed successor native binding changed')
    binding = build.read(successor_binding)
    if build.sha(root / 'server-mods/code/zone/attack.cpp') != binding['checkout_source']:
        raise RuntimeError('Checkout combat source differs from the deployed successor')
    output = root / build.ARTIFACT
    output.mkdir(parents=True, exist_ok=True)
    copy((build.STAGE / target).as_posix() + "/.", output)
    report = build.read(output / "build.json")
    if report["status"] != "PASS" or report["baseline"] != build.EXPECTED[target]:
        raise RuntimeError("Native baseline or build status mismatch")
    attack = '/tmp/twin-grip-dual-wield-yt9xfbqr/attack.cpp.o'
    if report['candidate_link_inputs'].get(attack) != binding['object_sha256']:
        raise RuntimeError('Deployed successor combat object was not preserved')
    if build.sha(output / "before/zone") != report["baseline"]:
        raise RuntimeError("Exported unchanged zone differs from the reproduced baseline")
    if report["candidate"] == report["baseline"]:
        raise RuntimeError("Corrected native headers did not change the candidate zone")
    for name, path in [("candidate", output / "after/zone"), ("cache_validator", output / "after/cache_validator")]:
        if build.sha(path) != report[name]:
            raise RuntimeError("Exported native artifact mismatch: " + name)
    for name, pin in report["request"]["files"].items():
        if build.sha(output / name) != pin:
            raise RuntimeError("Executed source snapshot mismatch: " + name)
    for name, pin in report["headers"].items():
        if build.sha(root / "server-mods/code/common" / name) != pin:
            raise RuntimeError("Corrected source header changed after compilation: " + name)
    source_capture = (
        "artifacts/item-stat-rounding-scope-20261206/production-current-v3/capture.json"
        if target == "production" else "artifacts/stat-rounding-scope-20261206/local-current-v1/capture.json"
    )
    capture_path = root / source_capture
    capture = build.read(capture_path)
    for phase in ("before", "after"):
        if capture[phase]["binaries"]["zone"] != report["baseline"]:
            raise RuntimeError("Captured runtime differs from the compiled baseline")
    loader = capture["before"]["binaries"]["shared_memory"]
    old_native = "/tmp/nightcap-stat-rounding-aa-20261205" if target == "production" else "/tmp/nightcap-balance-classic-20261204/rounding-20261205/native"
    copy(old_native + "/runtime-contract.json", output / "before-runtime-contract.json")
    copy(old_native + "/lantern-after.json", output / "lantern-before.json")
    if build.sha(output / "before-runtime-contract.json") != "ec3f6bd66931010ffd042b94a131976880846c873ab51c2e0c76e06bced63bd4":
        raise RuntimeError("Former runtime contract differs from the retained native release")
    if build.sha(output / "lantern-before.json") != "ea9a6b8f0745c51d566f0ff953d280dc14e684aec07207ad4afc398a76a1eb73":
        raise RuntimeError("Former Lantern catalog differs from the retained native release")
    (output / "runtime-contract.json").write_bytes((root / "docs/dungeons/runtime-contract.json").read_bytes())
    if build.sha(output / "runtime-contract.json") != "509162d5489442d21e64abec250692da9b456eb1af518e6451468934d0fed315":
        raise RuntimeError("Current runtime contract differs from the frozen corrected release")
    sys.path.insert(0, str(root / "tools"))
    import last_lantern_content
    from item_stat_contracts import rounded_contract_item
    generated = last_lantern_content.native_catalog().encode()
    if generated.replace(b"\r\n", b"\n") != (output / "headers/last_lantern_catalog.h").read_bytes().replace(b"\r\n", b"\n"):
        raise RuntimeError("Current Lantern projection differs from the compiled header")
    authored_path = root / "docs/items/stat-rounding-20261205/balance/native/lantern-before.json"
    if build.sha(authored_path) != "9387ed5e4dd3915d8919e679de5a74f6f869ec91ef50c638fc553aae689530dc":
        raise RuntimeError("Original authored Lantern catalog changed")
    authored = build.read(authored_path)
    if authored["items"] != last_lantern_content.compile_items():
        raise RuntimeError("Original Lantern items differ from the current generator")
    authored["items"] = [rounded_contract_item(item) for item in authored["items"]]
    build.write(output / "lantern-after.json", authored)
    layout = build.read(output / "item-layout.json")
    if layout != report["item_layout"]:
        raise RuntimeError("Exported item layout differs from the compiled native receipt")
    if len(layout["fields"]) != 24 or layout["size"] != 1332 or layout["ID"] != 440:
        raise RuntimeError("Unexpected compiled item layout")
    for field in layout["fields"].values():
        if not field["signed"] or field["size"] not in (1, 4):
            raise RuntimeError("Unexpected signed item field representation")
        field["format"] = {1: "b", 4: "i"}[field["size"]]
    build.write(output / "item-layout-operator.json", layout)
    proof = dict(status="PASS", layout_sha256=build.sha(output / "item-layout-operator.json"),
                 raw_layout_sha256=build.sha(output / "item-layout.json"),
                 layout_probe_sha256=build.sha(output / "after/item_layout"),
                 source_sha256=build.sha(output / "item_layout.cpp"), header_sha256=report["item_data_header"],
                 shared_memory_sha256=loader, paired_zone_sha256=report["baseline"],
                 candidate_zone_sha256=report["candidate"], runtime_capture_sha256=build.sha(capture_path),
                 full_native_receipt_sha256=build.sha(output / "build.json"),
                 exporter_sha256=build.sha(Path(__file__)),
                 successor_binding_sha256=build.sha(successor_binding),
                 scope="Format b/i derived from the compiled signed field widths; raw offsets and sizes retained")
    build.write(output / "item-layout-receipt.json", proof)
    compact = {key: value for key, value in report.items()
               if key not in {"baseline_link_inputs", "candidate_link_inputs", "source_inputs", "compile_flags", "link_recipe"}}
    compact.update(baseline={"zone": report["baseline"]}, binaries={"zone": report["candidate"]},
                   runtime_contract_sha256=build.sha(output / "runtime-contract.json"),
                   before_runtime_contract_sha256=build.sha(output / "before-runtime-contract.json"),
                   last_lantern_catalog_sha256=build.sha(output / "lantern-after.json"),
                   before_last_lantern_catalog_sha256=build.sha(output / "lantern-before.json"),
                   cache_validator_sha256=report["cache_validator"], shared_memory_sha256=loader,
                   item_data_header_sha256=report["item_data_header"],
                   item_layout_sha256=proof["layout_sha256"], layout_receipt_sha256=build.sha(output / "item-layout-receipt.json"),
                   full_receipt_sha256=build.sha(output / "build.json"), artifact_directory=str(output),
                   exporter_sha256=build.sha(Path(__file__)))
    compact['successor_binding_sha256'] = build.sha(successor_binding)
    build.write(output / "operator-build.json", compact)
    build.write(build.HERE / ("build-" + target + "-successor.json"), compact)
    print(json.dumps({key: compact[key] for key in ("status", "target", "baseline", "binaries", "tests", "artifact_directory")}, indent=2))


if __name__ == "__main__":
    main()
