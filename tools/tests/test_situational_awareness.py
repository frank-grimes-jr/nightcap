"""Run the zone's tracking, map and target code with a controlled entity list."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest


class SituationalAwareness(unittest.TestCase):
    def test_native_map_and_tracking(self):
        fixture = Path(__file__).with_name("situational_awareness_fixture.cpp")
        compiler = shutil.which("g++") or shutil.which("clang++")
        if os.name == "nt" and Path("C:/BuildTools/VC/Auxiliary/Build/vcvars32.bat").is_file():
            from test_pet_equipment import compile_run
            compile_run(f'#include "{fixture.as_posix()}"\n')
            return
        self.assertIsNotNone(compiler, "A C++17 compiler is required for the native awareness test.")
        with tempfile.TemporaryDirectory() as tmp:
            executable = Path(tmp) / "awareness.exe"
            subprocess.run([compiler, "-std=c++17", "-Wall", "-Wextra", "-Werror",
                            str(fixture), "-o", str(executable)], check=True)
            subprocess.run([str(executable)], check=True)


if __name__ == "__main__":
    unittest.main()
