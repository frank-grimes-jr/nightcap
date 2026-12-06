"""Reproduce each retained zone, then rebuild its two reward-contract headers.

Run from this checkout with --target production or --target local. Only the
existing QA builder's new task directory receives native output. Runtime
containers, retained sources, PCHs, objects and deployment files are read-only.
"""
import argparse
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import shlex
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = (HERE / "../../../..").resolve()
CONTAINER = "nightcap-qa-build-20261127"
STAGE = Path("/tmp/nightcap-item-stat-rounding-scope-20261206-v2")
HEADERS = ("dungeon_contract.h", "last_lantern_catalog.h")
EXPECTED = {
    "production": "e2fb73af4ffc887ec678a91a417c1ce3d4c6026180c97840a0f69e74517b9f14",
    "local": "f323b1d66ed621a9ba6fe26a184a1d794dfea678892e4efcea6fe7e244a9d811",
}
FIRST_STAGE = Path("/tmp/nightcap-item-stat-rounding-scope-20261206")
FIRST_REQUEST = {
    "build.py": "5ec746e5e8c91061aa472943d53b985db3282e28016343eda382b9be7f5d8b98",
    "prepare.py": "1c55e86afb26eb049ba6368149d5eaec53efb36b9d348b0a15906b1995518626",
    "item_layout.cpp": "b64f8a51185c716a4dd54398b6d71f49978ce41643cc78049167c1a29dc5f08c",
    "headers/dungeon_contract.h": "2f06ddcc5253f3de0df703604ec693948e14836fc11a76b9b269a69dac402bda",
    "headers/last_lantern_catalog.h": "5d3bf21296db6614578f09947f818f092a537da7d3687376ac78f17880483056",
}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def check_inputs(inputs):
    for path, expected in inputs.items():
        if sha(path) != expected:
            raise RuntimeError("Retained input drift: " + str(path))


def recipe(build, target):
    output = subprocess.check_output(["ninja", "-t", "commands", target], cwd=build, text=True)
    args = shlex.split(output.splitlines()[-1])
    return args[2:-2] if args[:2] == [":", "&&"] else args


def link_input(token):
    return token.endswith((".o", ".a")) or ".so" in Path(token).name


def production_inputs():
    retained = Path("/tmp/thj-aa-completion-20261205")
    rounded = Path("/tmp/nightcap-stat-rounding-aa-20261205")
    twin = Path("/tmp/berserker-twin-grip-20261205")
    build = retained / "build"
    old = read(rounded / "build.json")
    proof = read(twin / "compiler-check/receipt.json")
    check_inputs(old["link_inputs"])
    predecessor = "54b97db728d6a38b47424d429ecef431286a5c510f2f4c8414240b174510bbe9"
    if proof["zone"] != predecessor:
        raise RuntimeError("Twin Grip receipt changed")
    sources = {str(twin / "source" / name): value["compiled"]
               for name, value in proof["source_inputs"].items()}
    check_inputs(sources)
    link = read(rounded / "baseline-inputs.json")["commands"]["link"]
    replacement = {key: str(twin / "compiler-check" / Path(key).name)
                   for key in proof["objects"]}
    replacement["zone/CMakeFiles/zone.dir/dungeon_service.cpp.o"] = str(rounded / "after/dungeon_service.o")
    check_inputs({replacement[key]: digest for key, digest in proof["objects"].items()})
    link = [replacement.get(token, str((build / token).resolve())) if link_input(token) else token
            for token in link]
    inputs = {token: sha(token) for token in link if link_input(token)}
    old_paths = {str(Path(path).resolve()) for path in old["link_inputs"]}
    replaced_paths = {str((build / key).resolve()) for key in proof["objects"]
                      if not key.endswith("dungeon_service.cpp.o")}
    expected_paths = (old_paths - replaced_paths) | set(replacement.values())
    if set(inputs) != expected_paths or len(inputs) != 144:
        raise RuntimeError("Twin Grip link input mapping changed")
    predecessor_link = link.copy()
    direct = Path("/tmp/twin-grip-native-20261206")
    if sha(direct / "link.json") != "6036f9d44677fc0d4846662e4a861737d266256687f6a1d776500d6baa242ee5":
        raise RuntimeError("Direct equipment baseline manifest changed")
    if sha(direct / "v3/candidate.json") != "d5fe992da079ce0a7d233973c06896bdd3df61fcaeeeaf704bfa68a8b667d4fd":
        raise RuntimeError("Direct equipment candidate receipt changed")
    direct_base = read(direct / "link.json")
    check_inputs({path: direct_base["pins"][key] for key, path in direct_base["inputs"].items()})
    if set(direct_base["inputs"].values()) != set(inputs):
        raise RuntimeError("Direct equipment predecessor inputs differ")
    current = read(direct / "v3/candidate.json")
    if current["zone"] != EXPECTED["production"] or current["baseline"] != predecessor:
        raise RuntimeError("Direct equipment release identity changed")
    replacements = {}
    for key, digest in current["changes"].items():
        candidates = [path for path in direct.glob("v*/" + Path(key).name) if sha(path) == digest]
        if len(candidates) != 1:
            raise RuntimeError("Expected one verified direct equipment object: " + key)
        replacements[direct_base["inputs"][key]] = str(candidates[0])
    link = [replacements.get(token, token) for token in link]
    inputs = {token: sha(token) for token in link if link_input(token)}
    sources.update({str(direct / "v3/source" / name): row["compiled"] for name, row in current["sources"].items()})
    check_inputs(sources)
    flags = read(rounded / "baseline-inputs.json")["commands"]["compile"]
    return dict(build=build, source=retained / "source", flags=flags[:flags.index("-MD")],
                link=link, inputs=inputs, strip=False, before_vfs=rounded / "after/vfs.json",
                original_object=rounded / "after/dungeon_service.o",
                zone=direct / "v3/zone", extra_sources=sources,
                receipts=[rounded / "build.json", rounded / "baseline-inputs.json",
                          twin / "compiler-check/receipt.json", twin / "candidate-inputs.json",
                          direct / "link.json", direct / "v3/candidate.json"],
                predecessor=predecessor, predecessor_link=predecessor_link)


def local_inputs():
    retained = Path("/tmp/nightcap-raid-augments-shipping-20261112-v3")
    rounded = Path("/tmp/nightcap-balance-classic-20261204/rounding-20261205/native/local")
    report = read(rounded / "build.json")
    inputs = report["link_inputs"]
    check_inputs(inputs)
    build = retained / "build"
    units = {Path(path).name.removesuffix(".o").removesuffix(".cpp"): path
             for path in inputs if path.endswith(".o")}
    aliases = Path("/tmp/bag-sort-native-20261130/stage/effective-inputs.json")
    if sha(aliases) != "03eb39faad92a00e7411f920d5ddbee0f7d3ad8f21e818f8d6a8bb0a30ad5bd8":
        raise RuntimeError("Local retained library aliases changed")
    libraries = read(aliases)["libraries"]
    link = recipe(build, "bin/zone")
    for index, token in enumerate(link):
        if token.endswith(".cpp.o"):
            link[index] = units[Path(token).name.removesuffix(".cpp.o")]
        elif link_input(token):
            link[index] = libraries[Path(token).name]
    if {token for token in link if link_input(token)} != set(inputs) or len(inputs) != 144:
        raise RuntimeError("Local retained link input mapping changed")
    flags = recipe(build, "zone/CMakeFiles/zone.dir/dungeon_service.cpp.o")
    flags = flags[:flags.index("-MD")]
    flags[flags.index("-include-pch") + 2] = "/tmp/heroic-shield-ac-20261203-local/candidate/zone.pch"
    return dict(build=build, source=retained / "source", flags=flags, link=link,
                inputs=inputs, strip=True, before_vfs=rounded / "after/vfs.json",
                original_object=rounded / "after/dungeon_service.o", zone=rounded / "after/zone",
                extra_sources={}, receipts=[rounded / "build.json", aliases])


def run(command, cwd, log):
    with log.open("wb") as stream:
        result = subprocess.run(list(map(str, command)), cwd=cwd, stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(str(log) + "\n" + log.read_text(errors="replace")[-4500:])


def effective(path, overlay):
    mapping = {row["name"]: row["external-contents"] for row in overlay["roots"]}
    return Path(mapping.get(str(path), path))


def native_build(payload):
    target = payload["target"]
    config = production_inputs() if target == "production" else local_inputs()
    if sha(config["zone"]) != EXPECTED[target]:
        raise RuntimeError("Retained zone identity changed")
    folder = STAGE / target
    folder.mkdir(parents=True, exist_ok=True)
    request = {"target": target, "files": payload["sha256"],
               "verified_baseline": payload.get("verified_baseline", False)}
    pin = folder / "request.json"
    if pin.exists():
        if read(pin) != request:
            raise RuntimeError("New output directory required for changed build inputs")
    else:
        write(pin, request)
    for name, contents in payload["files"].items():
        data = base64.b64decode(contents)
        if hashlib.sha256(data).hexdigest() != payload["sha256"][name]:
            raise RuntimeError("Transfer checksum mismatch: " + name)
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    before = folder / "before"
    after = folder / "after"
    before.mkdir(exist_ok=True)
    after.mkdir(exist_ok=True)
    overlay = read(config["before_vfs"])
    sources = dict(config["extra_sources"])
    sources.update({row["external-contents"]: sha(row["external-contents"]) for row in overlay["roots"]})
    source_file = config["source"] / "zone/dungeon_service.cpp"
    for path in [effective(source_file, overlay), config["source"] / "common/item_data.h",
                 Path(config["flags"][config["flags"].index("-include-pch") + 2]),
                 config["before_vfs"], *config["receipts"]]:
        sources[str(path)] = sha(path)
    for header in HEADERS:
        source_header = effective(config["source"] / "common" / header, overlay)
        (before / header).write_bytes(source_header.read_bytes())
    specification = importlib.util.spec_from_file_location("contract_fixture", folder / "prepare.py")
    generator = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(generator)
    generator.prepare(before, folder / "headers", folder)
    output_overlay = json.loads(json.dumps(overlay))
    for header in HEADERS:
        name = str(config["source"] / "common" / header)
        matches = [row for row in output_overlay["roots"] if row["name"] == name]
        if len(matches) != 1:
            raise RuntimeError("Expected one retained header overlay: " + header)
        matches[0]["external-contents"] = str(folder / "headers" / header)
    vfs = after / "vfs.json"
    # This retained Clang/YAML parser rejects final bare scalars in pretty JSON.
    # Preserve the working retained VFS serialization, independently smoke-tested.
    vfs.write_text(json.dumps(output_overlay))

    def compile_unit(destination, layer):
        run(config["flags"] + ["-ivfsoverlay", str(layer), "-o", str(destination), "-c", str(source_file)],
            config["build"], destination.with_suffix(".log"))

    def relink(destination, replacement, link=None):
        command = [str(replacement) if token == str(config["original_object"]) else token for token in (link or config["link"])]
        binary = destination.with_name("zone.unstripped") if config["strip"] else destination
        command[command.index("-o") + 1] = str(binary)
        run(command, config["build"], destination.parent / "link.log")
        if config["strip"]:
            run(["objcopy", "--strip-debug", binary, destination], config["build"], destination.parent / "strip.log")

    if "predecessor" in config:
        historical = folder / "historical"
        historical.mkdir(exist_ok=True)
        relink(historical / "zone", config["original_object"], config["predecessor_link"])
        if sha(historical / "zone") != config["predecessor"]:
            raise RuntimeError("Historical Twin Grip predecessor reproduction failed")
    continuation = None
    if payload.get("verified_baseline"):
        previous = FIRST_STAGE / target
        if read(previous / "request.json") != {"target": target, "files": FIRST_REQUEST}:
            raise RuntimeError("Original baseline request fingerprint changed")
        prior_inputs = {str(previous / name): digest for name, digest in FIRST_REQUEST.items()}
        check_inputs(prior_inputs)
        if sha(previous / "before/zone") != EXPECTED[target]:
            raise RuntimeError("Previous freshly compiled baseline zone changed")
        if sha(previous / "before/dungeon_service.o") != sha(config["original_object"]):
            raise RuntimeError("Previous baseline object differs from the retained original")
        for header in HEADERS:
            if sha(previous / "before" / header) != sha(before / header):
                raise RuntimeError("Original baseline header mapping changed")
        evidence = folder / "baseline-evidence"
        evidence.mkdir(exist_ok=True)
        for name in ("request.json", "build.py", "before/dungeon_service.log", "before/link.log"):
            source = previous / name
            destination = evidence / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            prior_inputs[str(source)] = sha(source)
        for name in ("before/zone", "before/dungeon_service.o"):
            prior_inputs[str(previous / name)] = sha(previous / name)
        sources.update(prior_inputs)
        shutil.copyfile(previous / "before/dungeon_service.o", before / "dungeon_service.o")
        continuation = dict(status="PASS", original_directory=str(previous), inputs=prior_inputs,
                            object_equals_retained_original=True,
                            scope="Reuse only the authenticated byte-identical baseline object; fresh relink, helper tests and candidate compilation")
        write(folder / "baseline-continuation.json", continuation)
    else:
        compile_unit(before / "dungeon_service.o", config["before_vfs"])
    relink(before / "zone", before / "dungeon_service.o")
    if sha(before / "zone") != EXPECTED[target]:
        raise RuntimeError("Unchanged dungeon_service failed exact baseline reproduction")
    print(target + " baseline reproduced " + EXPECTED[target], flush=True)
    flags = config["flags"].copy()
    for option in ("-include-pch", "-include"):
        index = flags.index(option)
        if flags[index - 1] != "-Xclang":
            raise RuntimeError("Unexpected PCH compiler flags")
        del flags[index - 1:index + 3]
    flags += ["-O0", "-g0", "-UNDEBUG", "-I" + str(config["source"])]
    for arm, layer in [(before, config["before_vfs"]), (after, vfs)]:
        for name in ("contract_test", "cache_validator", "item_layout"):
            run(flags + ["-ivfsoverlay", str(layer), "-DAFTER=" + str(int(arm == after)),
                         str(folder / (name + ".cpp")), "-o", str(arm / name)],
                config["build"], arm / (name + "-compile.log"))
        run([arm / "contract_test"], folder, arm / "contract-test.log")
    before_layout = json.loads(subprocess.check_output([before / "item_layout"]))
    layout = json.loads(subprocess.check_output([after / "item_layout"]))
    if layout != before_layout or layout["size"] != 1332 or layout["ID"] != 440:
        raise RuntimeError("Native ItemData layout changed")
    write(folder / "item-layout.json", layout)
    print(target + " native contracts and item layout passed", flush=True)
    compile_unit(after / "dungeon_service.o", vfs)
    relink(after / "zone", after / "dungeon_service.o")
    dependencies = subprocess.check_output(["ldd", "-r", str(after / "zone")], text=True, stderr=subprocess.STDOUT)
    (after / "ldd.log").write_text(dependencies)
    if "not found" in dependencies or "undefined symbol" in dependencies:
        raise RuntimeError("Candidate dynamic dependencies failed")
    empty = folder / "empty-game-directory"
    empty.mkdir(exist_ok=True)
    smoke = subprocess.run([after / "zone"], cwd=empty, text=True, capture_output=True, timeout=45)
    text = smoke.stdout + smoke.stderr
    (after / "startup.log").write_text(text)
    if smoke.returncode != 1 or "Loading server configuration failed" not in text or "Connecting to MySQL" in text:
        raise RuntimeError("Missing-config startup boundary failed")
    check_inputs(config["inputs"])
    check_inputs(sources)
    candidate = {path: digest for path, digest in config["inputs"].items() if path != str(config["original_object"])}
    if len(candidate) != 143:
        raise RuntimeError("Expected exactly one replaced native link input")
    candidate[str(after / "dungeon_service.o")] = sha(after / "dungeon_service.o")
    report = dict(status="PASS", target=target, baseline=EXPECTED[target], candidate=sha(after / "zone"),
                  retained_inputs=143, baseline_link_inputs=config["inputs"], candidate_link_inputs=candidate,
                  source_inputs=sources, request=request, tests=read(folder / "test-scope.json"),
                  headers={name: sha(folder / "headers" / name) for name in HEADERS},
                  prior_headers={name: sha(before / name) for name in HEADERS},
                  compile_flags=config["flags"], link_recipe=config["link"],
                  cache_validator=sha(after / "cache_validator"), item_layout=layout,
                  item_data_header=sha(config["source"] / "common/item_data.h"),
                  fixture_sources={name: sha(folder / name) for name in ("contract_test.cpp", "cache_validator.cpp", "item_layout.cpp")},
                  vfs_sha256=sha(vfs), compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                  exact_baseline_reproduced=True, retained_inputs_unchanged=True,
                  dependencies="PASS", missing_config_smoke="PASS before database connection",
                  scope="Isolated QA build only; candidate cache/data pairing and player acceptance remain separate")
    if "predecessor" in config:
        report["historical_predecessor_reproduced"] = config["predecessor"]
    if continuation:
        report["verified_baseline_continuation"] = continuation
    write(folder / "build.json", report)
    print(target + " candidate " + report["candidate"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=EXPECTED, required=True)
    parser.add_argument("--verified-baseline", action="store_true",
                        help="Verify and reuse only the pinned first-stage baseline object; recompile all candidate outputs")
    args = parser.parse_args()
    paths = {"build.py": HERE / "build.py", "prepare.py": HERE / "prepare.py",
             "item_layout.cpp": HERE / "item_layout.cpp"}
    paths.update({"headers/" + name: ROOT / "server-mods/code/common" / name for name in HEADERS})
    pins = {name: sha(path) for name, path in paths.items()}
    payload = dict(target=args.target, sha256=pins, verified_baseline=args.verified_baseline,
                   files={name: base64.b64encode(path.read_bytes()).decode() for name, path in paths.items()})
    loader = ("import base64,json,sys;d=json.load(sys.stdin);"
              "ns={'__name__':'native_builder','__file__':'/tmp/nightcap-item-stat-rounding-scope-20261206/build.py'};"
              "exec(compile(base64.b64decode(d['files']['build.py']),ns['__file__'],'exec'),ns);ns['native_build'](d)")
    subprocess.run(["docker", "exec", "-i", CONTAINER, "python3", "-B", "-c", loader],
                   input=json.dumps(payload).encode(), check=True)
    for name, path in paths.items():
        if sha(path) != pins[name]:
            raise RuntimeError("Checkout build input changed during compilation: " + name)
    artifact = ROOT / "artifacts/item-stat-rounding-scope-20261206/native" / args.target
    artifact.mkdir(parents=True, exist_ok=True)
    remote = (STAGE / args.target).as_posix()
    subprocess.run(["docker", "cp", CONTAINER + ":" + remote + "/.", str(artifact)], check=True)
    report = read(artifact / "build.json")
    if sha(artifact / "after/zone") != report["candidate"] or sha(artifact / "after/cache_validator") != report["cache_validator"]:
        raise RuntimeError("Exported artifact mismatch")
    compact = {key: value for key, value in report.items()
               if key not in {"baseline_link_inputs", "candidate_link_inputs", "source_inputs", "compile_flags", "link_recipe"}}
    compact["full_receipt_sha256"] = sha(artifact / "build.json")
    compact["artifact_directory"] = str(artifact)
    write(HERE / ("build-" + args.target + ".json"), compact)
    print(json.dumps(compact, indent=2))


if __name__ == "__main__":
    main()
