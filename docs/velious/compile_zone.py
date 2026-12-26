"""Compile common routing and zone units using the retained private Linux toolchain.

Run from the gameplay checkout. No game/database connection, installation or restart.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / "server-mods/code"
CONTAINER = "nightcap-qa-build-20261127"
UNITS = ["nightcap_progression", "task_client_state", "client_mods", "client_packet",
         "client_process", "dungeon_service", "zone_hunt", "zoning", "zone", "spawn2", "zone_save_state",
         "spawngroup", "world_content_service"]
DRIVER = r"""
import json, shlex, shutil, subprocess, sys, tarfile
from pathlib import Path
root = Path(sys.argv[1])
base = Path('/tmp/nc-release-1216')
src = root / 'source'
shutil.copytree(base / 'source', src, symlinks=True, ignore=shutil.ignore_patterns('.git','build','vcpkg'))
with tarfile.open(root / 'overlay.tar') as files:
    for entry in files:
        path = src / entry.name
        if not path.resolve().is_relative_to(src) or not entry.isfile():
            raise ValueError(entry.name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            path.unlink()
        path.write_bytes(files.extractfile(entry).read())
commands = json.loads((base / 'build/compile_commands.json').read_text())
failed = []
for name in sys.argv[2:]:
    module = "common" if name == "world_content_service" else "zone"
    pch = root / (module + "-pch.hxx")
    built = root / (module + ".pch")
    target = ("common/content/" if module == "common" else "zone/") + name + ".cpp"
    command = next(i['command'] for i in commands if i['file'].endswith('/' + target))
    args = shlex.split(command.replace(str(base / 'source'), str(src)))
    args = args[:args.index('-Winvalid-pch')]
    if not built.exists():
        generated = base / "build" / module / "CMakeFiles" / (module + ".dir") / "cmake_pch.hxx"
        pch.write_text(generated.read_text().replace(str(base / 'source'), str(src)))
        subprocess.run([*args, '-O0', '-w', '-x', 'c++-header', str(pch), '-o', str(built)], check=True)
    args.extend(['-O0', '-w', '-include-pch', str(built), '-c', str(src / target), '-o', str(root / (name + '.o'))])
    proc = subprocess.run(args, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (root / (name + '.log')).write_bytes(proc.stdout)
    print(name, proc.returncode, flush=True)
    if proc.returncode:
        failed.append(name)
        print(proc.stdout.decode(errors='replace')[-1800:], flush=True)
sys.exit(bool(failed))
"""


def main():
    docker = ["docker", "exec", CONTAINER]
    folder = subprocess.check_output([*docker, "mktemp", "-d", "/tmp/velious-XXXXXX"], text=True).strip()
    print(folder, flush=True)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "overlay.tar"
        manifest = {}
        with tarfile.open(path, "w") as archive:
            for source in sorted(CODE.rglob("*")):
                if source.is_file() and source.suffix in {".h", ".hpp", ".cpp", ".inc", ".inl"}:
                    name = source.relative_to(CODE).as_posix()
                    archive.add(source, arcname=name)
                    manifest[name] = hashlib.sha256(source.read_bytes()).hexdigest()
        print("overlay", len(manifest), hashlib.sha256(json.dumps(manifest).encode()).hexdigest(), flush=True)
        subprocess.run(["docker", "cp", str(path), CONTAINER + ":" + folder + "/overlay.tar"], check=True)
        subprocess.run([*docker, "python3", "-c", DRIVER, folder, *UNITS], check=True)
        for name, digest in manifest.items():
            if hashlib.sha256((CODE / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Source changed during compilation: {name}")


if __name__ == "__main__":
    main()
