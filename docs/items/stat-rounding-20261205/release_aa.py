"""Run the unchanged paired CLI with an AA-preserving Runtime subclass."""
import hashlib
import json
from pathlib import Path
import runpy


def main():
    assert __debug__
    stage = Path(__file__).resolve().parent
    manifest = json.loads((stage/'manifest.json').read_bytes())
    assert manifest['environment'] == 'production'
    for name, pin in manifest['files'].items():
        path = stage/name
        assert Path(name).name == name and path.is_file() and not path.is_symlink()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin, name
    import paired_runtime
    from aa_preserving_runtime import Runtime
    original = paired_runtime.Runtime
    paired_runtime.Runtime = Runtime
    try:
        runpy.run_path(str(stage/'release_core.py'), run_name='__main__')
    finally:
        paired_runtime.Runtime = original


if __name__ == '__main__': main()
