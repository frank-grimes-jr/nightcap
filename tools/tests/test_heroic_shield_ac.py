"""Compile actual source functions against explicit, isolated native dependencies.

Run directly; --baseline-zone adds differential checks against retained shipping
sources. No database, runtime, network or repository mutations are performed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def extract(text, signature):
    start = text.index(signature)
    opening = text.index("{", start)
    depth = 1
    end = opening + 1
    while depth:
        depth += (text[end] == "{") - (text[end] == "}")
        end += 1
    return text[start:end]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-zone", type=Path)
    parser.add_argument("--compiler")
    parser.add_argument("--emit-source", type=Path, help="Write generated source for an isolated native builder; does not claim tests ran")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    zone = root / "server-mods/code/zone"
    functions = {
        "attack.cpp": ["int Mob::ACSum(bool skip_caps)"],
        "tune.cpp": ["int64 Mob::TuneACSum(bool skip_caps, int ac_override, int add_ac)"],
        "bonuses.cpp": ["int Mob::CalcRecommendedLevelBonus(",
                        "bool Mob::CanApplyItemBonuses(", "int Mob::GetShieldACBonus()",
                        "void Mob::SetHeroicStrBonuses("],
    }
    chunks = []
    hashes = {}
    for filename, signatures in functions.items():
        raw = (zone / filename).read_bytes()
        hashes[filename] = hashlib.sha256(raw).hexdigest()
        chunks.extend(extract(raw.decode().replace("\r\n", "\n"), s) for s in signatures)
    header = (zone / "mob.h").read_text()
    hashes["mob.h"] = hashlib.sha256((zone / "mob.h").read_bytes()).hexdigest()
    display = extract(header, "inline int GetDisplayAC()")
    template = Path(__file__).with_name("heroic_shield_ac_fixture.cpp").read_text()
    template = (root / "server-mods/code/common/type7_drops.h").read_text().replace("#pragma once", "") + template
    template = template.replace("// DISPLAY_FUNCTION", display)
    if args.baseline_zone:
        for filename in ("attack.cpp", "tune.cpp"):
            hashes["baseline/" + filename] = hashlib.sha256((args.baseline_zone / filename).read_bytes()).hexdigest()
        chunks.append(extract((args.baseline_zone / "attack.cpp").read_text(),
                              functions["attack.cpp"][0]).replace("Mob::ACSum", "Mob::LegacyACSum"))
        chunks.append(extract((args.baseline_zone / "tune.cpp").read_text(),
                              functions["tune.cpp"][0]).replace("Mob::TuneACSum", "Mob::LegacyTuneACSum"))
        template = "#define HAVE_BASELINE 1\n" + template
    source = template.replace("// EXTRACTED_FUNCTIONS", "\n\n".join(chunks))
    if args.emit_source:
        args.emit_source.write_text(source, encoding="utf-8", newline="\n")
        print(json.dumps({"source_sha256": hashes, "baseline": str(args.baseline_zone), "generated_only": True}, indent=2))
        return
    compiler = args.compiler or shutil.which("clang++") or shutil.which("g++")
    if not compiler:
        raise SystemExit("No C++ compiler found; provide --compiler. No test was run.")
    with tempfile.TemporaryDirectory(prefix="heroic-shield-ac-") as temp:
        source_path = Path(temp) / "fixture.cpp"
        binary = Path(temp) / "fixture.exe"
        source_path.write_text(source, encoding="utf-8", newline="\n")
        subprocess.run([compiler, "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror",
                        str(source_path), "-o", str(binary)], check=True)
        subprocess.run([str(binary)], check=True)
    print(json.dumps({"source_sha256": hashes, "baseline": str(args.baseline_zone)}, indent=2))


if __name__ == "__main__":
    main()
