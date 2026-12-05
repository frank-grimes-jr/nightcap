"""Stage a feature diff on the retained shipping sources and build test artifacts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile


BASE_REF = "1884c76948b94e20c3f24e57b54743d50f694449"
CONTAINER = "nightcap-qa-build-20261127"
STAGE = Path("/tmp/thj-aa-completion-20261205")
SHIPPING = Path("/tmp/item-attunement-all-final-20261204")
PRISTINE = Path("/tmp/nightcap-raid-augments-shipping-20261112-v3/source")
RECEIPT_SHA = "fe4593aa1cfd0598c1c6ef28896914469c7693bee41c513a956440747cf19150"
TARGETS = ("zone", "world", "shared_memory")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run_logged(command, label, cwd=None):
    logfile = STAGE / (label + ".log")
    with logfile.open("wb") as log:
        result = subprocess.run(command, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f"{label} failed.\n" + logfile.read_text(errors="replace")[-13000:])


def source_inputs(root):
    def git(args):
        return subprocess.check_output(["git", *args], cwd=root)
    code = "server-mods/code/"
    paths = (git(["diff", "--name-only", "-z", "--no-renames", BASE_REF, "--", code]) +
             git(["ls-files", "-z", "--others", "--exclude-standard", "--", code]))
    source = {}
    for name in sorted(set(paths.decode().split("\0")) - {""}):
        if not name.startswith(code) or not (root / name).is_file():
            raise ValueError(f"Unexpected deletion or source path: {name}")
        key = name[len(code):]
        tracked = git(["ls-tree", BASE_REF, name])
        before = git(["show", BASE_REF + ":" + name]).decode().replace("\r\n", "\n") if tracked else None
        after = (root / name).read_text(encoding="utf-8")
        source[key] = {"base": before, "after": after}
    return source


def stage(inputs, refresh=False):
    receipt = SHIPPING / "native-build.json.gz"
    assert pin(receipt) == RECEIPT_SHA
    shipping = json.loads(gzip.decompress(receipt.read_bytes()))
    layer = SHIPPING / "after/vfs.json"
    assert pin(layer) == shipping["vfs_sha256"] and pin(SHIPPING / "after/zone") == shipping["zone"]
    overlay = {Path(r["name"]): Path(r["external-contents"]) for r in json.loads(layer.read_bytes())["roots"]}
    # The shipping link also retains a generated GM unity source. CMake rebuilds
    # its unity partitions below; verify every component still participates.
    unity = PRISTINE.parent / "build/zone/CMakeFiles/gm_commands_zone.dir/Unity/unity_1_cxx.cxx"
    units = re.findall(r'^#include "([^"]+)"', overlay.pop(unity).read_text(), re.MULTILINE)
    assert units and all(Path(p).is_relative_to(PRISTINE) for p in units)
    # The shipping bag-sort build also linked its own GM command implementation.
    # Its source is in the verified VFS but its CMake entry postdates PRISTINE.
    bag_sort = PRISTINE / "zone/gm_commands/sort_bags.cpp"
    assert bag_sort in overlay and overlay[bag_sort].is_file()
    units.append(str(bag_sort))
    (STAGE / "gm-sources.json").write_text(json.dumps([str(Path(p).relative_to(PRISTINE)) for p in units]))
    assert all(path.is_relative_to(PRISTINE) for path in overlay), "Unknown virtual source root"
    source = STAGE / "source"
    ready = STAGE / "baseline-materialized"
    if not ready.exists():
        for name, sha in shipping["link_inputs"].items():
            assert pin(Path(name)) == sha, name
        shutil.copytree(PRISTINE, source, symlinks=False, dirs_exist_ok=True)
        for virtual, actual in overlay.items():
            dst = source / virtual.relative_to(PRISTINE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(actual, dst)
        ready.write_text(RECEIPT_SHA)
    assert ready.read_text() == RECEIPT_SHA
    command_source = source / "zone/gm_commands/sort_bags.cpp"
    if pin(command_source) != pin(overlay[bag_sort]):
        raise RuntimeError("Retained bag-sort source drift")
    cmake_file = source / "zone/CMakeLists.txt"
    cmake_source = cmake_file.read_text()
    if "gm_commands/sort_bags.cpp" not in cmake_source:
        declaration = "add_library(gm_commands_zone STATIC ${gm_command_sources})"
        if cmake_source.count(declaration) != 1:
            raise RuntimeError("Unexpected retained GM command target")
        cmake_file.write_text(cmake_source.replace(
            declaration, declaration + "\ntarget_sources(gm_commands_zone PRIVATE gm_commands/sort_bags.cpp)"
        ))
    manifest_path = STAGE / "input-manifest.json"
    previous = json.loads(manifest_path.read_bytes()) if manifest_path.exists() else {}
    merge_dir = STAGE / "merge"
    merge_dir.mkdir(exist_ok=True)
    reviewed = {}
    conflicts = []
    for name in sorted(inputs.keys() | previous.keys()):
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(name)
        dest = source / relative
        virtual = PRISTINE / relative
        retained = overlay.get(virtual, virtual)
        if name not in inputs:
            if retained.is_file():
                shutil.copyfile(retained, dest)
            else:
                dest.unlink(missing_ok=True)
            continue
        base = inputs[name]["base"]
        after = inputs[name]["after"]
        before = retained.read_text(encoding="utf8") if retained.exists() else None
        if before == base:
            result = after
        else:
            if before is None or base is None:
                raise ValueError(f"Native file presence differs from the reviewed source: {name}")
            for role, value in (("retained", before), ("base", base), ("after", after)):
                (merge_dir / role).write_text(value)
            merged = subprocess.run(["git", "merge-file", "-p", "retained", "base", "after"],
                                    cwd=merge_dir, capture_output=True)
            if merged.returncode:
                conflict = merge_dir / (name + ".conflict")
                conflict.parent.mkdir(parents=True, exist_ok=True)
                conflict.write_bytes(merged.stdout)
                conflicts.append(name)
                continue
            result = merged.stdout.decode()
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.is_file() or dest.read_bytes() != result.encode():
            temporary = dest.with_name(dest.name + ".staging")
            temporary.write_bytes(result.encode())
            temporary.replace(dest)
        reviewed[name] = {
            "retained_sha256": digest(before.encode()) if before is not None else None,
            "feature_sha256": digest(after.encode()), "compiled_source_sha256": pin(dest),
        }
    if conflicts:
        raise ValueError(f"Unresolved retained sources in {merge_dir}: {', '.join(conflicts)}")
    if refresh:
        # A file could have changed while an earlier compiler was reading headers.
        # At a quiescent feature freeze, invalidate every dependent object.
        for name in reviewed:
            (source / name).touch()
    manifest_path.write_text(json.dumps(reviewed, indent=2, sort_keys=True) + "\n")
    print(f"Staged {len(reviewed)} source changes on shipping zone {shipping['zone']}", flush=True)


def compile_all(jobs):
    build = STAGE / "build"
    command = ["cmake", "-G", "Ninja", "-S", str(STAGE / "source"), "-B", str(build),
               "-DCMAKE_CXX_COMPILER=/usr/bin/clang++", "-DCMAKE_BUILD_TYPE=RelWithDebInfo",
               "-DCMAKE_TOOLCHAIN_FILE=/home/eqemu/code/submodules/vcpkg/scripts/buildsystems/vcpkg.cmake",
               "-DVCPKG_INSTALLED_DIR=/home/eqemu/code/build/vcpkg_installed", "-DVCPKG_MANIFEST_MODE=OFF",
               "-DEQEMU_BUILD_TESTS=OFF", "-DEQEMU_BUILD_LOGIN=ON", "-DEQEMU_BUILD_CLIENT_FILES=ON",
               "-DEQEMU_BUILD_SERVER=ON", "-DEQEMU_BUILD_LUA=ON", "-DEQEMU_BUILD_PERL=ON",
               "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON"]
    run_logged(command, "configure")
    gm_required = json.loads((STAGE / "gm-sources.json").read_text())
    gm_sources = "\n".join(p.read_text() for p in (build / "zone/CMakeFiles/gm_commands_zone.dir/Unity").glob("*.cxx"))
    assert all(str(STAGE / "source" / name) in gm_sources for name in gm_required), "GM unity source omitted"
    print("Configured isolated native build. Progress in " + str(STAGE / "compile.log"), flush=True)
    run_logged(["cmake", "--build", str(build), "--parallel", str(jobs), "--target", *TARGETS], "compile")
    products = {}
    for target in TARGETS:
        executable = build / "bin" / target
        deps = subprocess.check_output(["ldd", "-r", str(executable)], text=True, stderr=subprocess.STDOUT)
        if "not found" in deps or "undefined symbol" in deps:
            raise RuntimeError(f"Unresolved dependencies in {target}")
        products[target] = pin(executable)
    smoke_dir = STAGE / "empty-game-directory"
    smoke_dir.mkdir(exist_ok=True)
    smoke = subprocess.run([build / "bin/zone"], cwd=smoke_dir, text=True, capture_output=True, timeout=30)
    if smoke.returncode != 1 or "Loading server configuration failed" not in smoke.stdout + smoke.stderr:
        raise RuntimeError("Zone did not reach its expected empty-directory configuration check")
    report = {"status": "PASS", "base_ref": BASE_REF, "shipping_receipt": RECEIPT_SHA, "targets": products,
              "artifact_container": CONTAINER, "artifact_paths": {name: str(build / "bin" / name) for name in TARGETS},
              "input_manifest": json.loads((STAGE / "input-manifest.json").read_text()),
              "compile_commands": len(json.loads((build / "compile_commands.json").read_text())),
              "zone_empty_directory_smoke": "Missing configuration rejected", "runtime": "isolated build only"}
    (STAGE / "native-build.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(products), flush=True)


def syntax_changes():
    """Use the configured compiler to check changed translation units before linking."""
    build = STAGE / "build"
    source = STAGE / "source"
    inputs = json.loads((STAGE / "input-manifest.json").read_text())
    commands = json.loads((build / "compile_commands.json").read_text())
    failures = []
    for row in commands:
        path = Path(row["file"])
        if not path.is_relative_to(source):
            continue
        name = str(path.relative_to(source))
        if name not in inputs:
            continue
        command = shlex.split(row["command"])
        if "-include-pch" in command:
            pos = command.index("-include-pch")
            del command[pos - 1:pos + 3]
        output = command.index("-o")
        del command[output:output + 2]
        command[command.index("-c")] = "-fsyntax-only"
        label = "syntax-" + name.replace("/", "-")
        try:
            run_logged(command, label, row["directory"])
        except RuntimeError:
            logfile = STAGE / (label + ".log")
            errors = [line for line in logfile.read_text(errors="replace").splitlines() if "error:" in line]
            failures.append(name)
            print(name, *errors[:10], sep="\n", flush=True)
        else:
            print(name + " passed", flush=True)
    if failures:
        raise RuntimeError("Compilation errors in " + ", ".join(failures))


def export_binaries(root, report):
    output = root / "artifacts/thj-aa-completion/server"
    output.mkdir(parents=True, exist_ok=True)
    exported = {}
    with tempfile.TemporaryDirectory(dir=output) as scratch:
        for name in TARGETS:
            dest = output / name
            expected = report["targets"][name]
            if not dest.is_file() or pin(dest) != expected:
                temporary = Path(scratch) / name
                remote = CONTAINER + ":" + report["artifact_paths"][name]
                subprocess.run(["docker", "cp", remote, str(temporary)], check=True)
                if pin(temporary) != expected:
                    raise RuntimeError("Exported binary differs from build receipt: " + name)
                temporary.replace(dest)
            exported[name] = dest.relative_to(root).as_posix()
    return exported


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("stage", "build", "receipt", "syntax"))
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--refresh", action="store_true", help="Invalidate built objects for all staged inputs at a source freeze.")
    args = parser.parse_args()
    if not 1 <= args.jobs <= 16:
        raise ValueError("Choose between 1 and 16 build jobs.")
    root = Path(__file__).resolve().parents[3]
    if args.phase == "receipt":
        contents = subprocess.check_output(["docker", "exec", CONTAINER, "cat", (STAGE / "native-build.json").as_posix()])
        report = json.loads(contents)
        expected = {name: digest(source["after"].encode()) for name, source in source_inputs(root).items()}
        actual = {name: row["feature_sha256"] for name, row in report["input_manifest"].items()}
        if report["status"] != "PASS" or report["base_ref"] != BASE_REF or actual != expected:
            raise RuntimeError("Native build does not match the current checkout. Stage and build again.")
        report["verified_checkout_ref"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip()
        report["verified_host_artifacts"] = export_binaries(root, report)
        Path(__file__).with_name("native-build.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
        return
    if args.phase == "stage":
        payload = json.dumps({"script": Path(__file__).read_text(encoding="utf8"), "sources": source_inputs(root)})
        bootstrap = (
            "import json,sys;from pathlib import Path;"
            f"s=Path({STAGE.as_posix()!r});s.mkdir(exist_ok=True);"
            "data=json.load(sys.stdin);p=s/'builder.py';p.write_text(data['script']);"
            "ns={'__name__':'builder'};exec(compile(data['script'],str(p),'exec'),ns);"
            f"ns['stage'](data['sources'],refresh={args.refresh!r})"
        )
        subprocess.run(["docker", "exec", "-i", CONTAINER, "python3", "-c", bootstrap],
                       input=payload.encode("utf8"), check=True)
    else:
        action = f"compile_all({args.jobs})" if args.phase == "build" else "syntax_changes()"
        runner = f"import sys;sys.path.insert(0,{STAGE.as_posix()!r});import builder;builder.{action}"
        subprocess.run(["docker", "exec", CONTAINER, "python3", "-c", runner], check=True)


if __name__ == "__main__":
    main()
