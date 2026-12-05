"""Relink the verified AA zone with the two December 5 dev reward headers."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
import tempfile

import build_native as native


HEADERS = ["common/dungeon_contract.h", "common/last_lantern_catalog.h"]
OBJECT = "zone/CMakeFiles/zone.dir/dungeon_service.cpp.o"
ORIGINAL = "9d9c80709"
DEV = "c3160c5ada54defa6277bcb958469bbadf709690"
OUTPUT = native.STAGE / "current-dev"


def run_isolated(data):
    build = native.STAGE / "build"
    source = native.STAGE / "source"
    old = json.loads((native.STAGE / "native-build.json").read_bytes())
    for name, sha in old["targets"].items():
        if native.pin(build / "bin" / name) != sha:
            raise ValueError(f"Verified product changed: {name}")

    OUTPUT.mkdir(exist_ok=True)
    deps = subprocess.check_output(["ninja", "-t", "deps"], cwd=build, text=True)
    owner = None
    consumers = {name: set() for name in HEADERS}
    for line in deps.splitlines():
        if line and line[0] != " ":
            owner = line.partition(":")[0]
        for name in HEADERS:
            if line.strip() == str(source / name):
                consumers[name].add(owner)
    if any(objects != {OBJECT} for objects in consumers.values()):
        raise ValueError(f"Unexpected dependencies {consumers}")
    roots = []
    for name in HEADERS:
        actual = OUTPUT / name
        actual.parent.mkdir(exist_ok=True)
        if data["compiled_object"] and actual.read_text(encoding="utf-8") != data["headers"][name]:
            raise ValueError(f"Cached object header changed: {name}")
        actual.write_text(data["headers"][name], encoding="utf-8")
        roots.append({"type": "file", "name": str(source / name), "external-contents": str(actual)})
    overlay = OUTPUT / "headers.json"
    overlay.write_text(json.dumps({"version": 0, "use-external-names": False, "roots": roots}))
    [compile_row] = [row for row in json.loads((build / "compile_commands.json").read_bytes())
                     if row["file"] == str(source / "zone/dungeon_service.cpp")]
    command = shlex.split(compile_row["command"])
    target = command.index("-o") + 1
    if command[target] != OBJECT:
        raise ValueError("Unexpected source object")
    compiled_object = OUTPUT / "dungeon_service.cpp.o"
    command[target] = str(compiled_object)
    command[1:1] = ["-ivfsoverlay", str(overlay)]
    if data["compiled_object"]:
        if native.pin(compiled_object) != data["compiled_object"]:
            raise ValueError("The supplied previously compiled object digest differs")
    else:
        native.run_logged(command, "current-dev-contract", compile_row["directory"])

    last = subprocess.check_output(["ninja", "-t", "commands", "bin/zone"], cwd=build,
                                   text=True).splitlines()[-1]
    link = shlex.split(last)
    if link[:2] != [":", "&&"] or link[-2:] != ["&&", ":"] or link.count(OBJECT) != 1:
        raise ValueError("Unexpected original link command")
    link = link[2:-2]
    if link[link.index("-o") + 1] != "bin/zone":
        raise ValueError("Unexpected original output")
    link[link.index(OBJECT)] = str(compiled_object)
    zone = OUTPUT / "zone"
    link[link.index("-o") + 1] = str(zone)
    native.run_logged(link, "current-dev-link", build)
    libraries = subprocess.check_output(["ldd", "-r", str(zone)], text=True, stderr=subprocess.STDOUT)
    if "undefined symbol" in libraries or "not found" in libraries:
        raise RuntimeError("Unresolved combined zone dependency")
    startup = subprocess.run([zone], cwd=native.STAGE / "empty-game-directory",
                             capture_output=True, text=True, timeout=30)
    if startup.returncode != 1 or "Loading server configuration failed" not in startup.stdout + startup.stderr:
        raise RuntimeError("Combined zone startup check failed")
    result = dict(status="PASS", dev_predecessor=DEV, verified_integration=data["ref"],
                  headers={name: native.pin(OUTPUT / name) for name in HEADERS},
                  affected_object=OBJECT, object_sha256=native.pin(OUTPUT / "dungeon_service.cpp.o"),
                  original_targets=old["targets"], targets=dict(old["targets"], zone=native.pin(zone)),
                  dependency_check="Both headers are consumed only by dungeon_service.cpp.o",
                  zone_empty_directory_smoke="Missing configuration rejected")
    print(json.dumps(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("integration_ref")
    parser.add_argument("--compiled-object", help="Reuse a verified object from a completed compile of the same inputs")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    def git(*cmd):
        return subprocess.check_output(["git", *cmd], cwd=root, encoding="utf-8")
    ref = git("rev-parse", args.integration_ref).strip()
    git("merge-base", "--is-ancestor", DEV, ref)
    changed = set(git("diff", "--name-only", ORIGINAL, ref, "--", "server-mods/code").splitlines())
    if changed != {"server-mods/code/" + name for name in HEADERS}:
        raise ValueError(f"Unexpected native changes in the combined candidate: {changed}")
    payload = dict(ref=ref, compiled_object=args.compiled_object,
                   headers={h: git("show", f"{ref}:server-mods/code/{h}") for h in HEADERS})
    # The container has the same validated build helper under the name builder.
    script = Path(__file__).read_text(encoding="utf8").replace("import build_native as native",
                                                                "import builder as native")
    load_script = ("import json,sys;sys.path.insert(0," + repr(str(native.STAGE.as_posix())) +
                   ");d=json.load(sys.stdin);ns={'__name__':'verify'};exec(d['script'],ns);ns['run_isolated'](d)")
    output = subprocess.check_output(["docker", "exec", "-i", native.CONTAINER, "python3", "-c", load_script],
                                     input=json.dumps(dict(payload, script=script)).encode())
    report = json.loads(output)
    target = root / "artifacts/thj-aa-completion/server-current-dev"
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        saved = Path(tmp) / "zone"
        subprocess.run(["docker", "cp", native.CONTAINER + ":" + (OUTPUT / "zone").as_posix(), str(saved)],
                       check=True)
        if native.pin(saved) != report["targets"]["zone"]:
            raise ValueError("Combined export digest mismatch")
        saved.replace(target / "zone")
    report["host_zone"] = (target / "zone").relative_to(root).as_posix()
    report["shared_products"] = "world and shared_memory use the exports recorded in native-build.json"
    Path(__file__).with_name("current-dev-build.json").write_text(json.dumps(report, indent=2)+"\n",
                                                                   encoding="utf8")
    print("Verified current dev zone", report["targets"]["zone"])


if __name__ == "__main__":
    main()
