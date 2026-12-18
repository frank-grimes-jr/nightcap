"""Exercise the actual command and emit its SQL for the disposable storage test."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT/'server-mods/code'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=CODE/'zone/gm_commands/sell_all.cpp')
    parser.add_argument('--policy', type=Path, default=CODE/'common/item_trade_policy.h')
    parser.add_argument('--sale-sql', type=Path)
    parser.add_argument('--fmt', type=Path, default=Path(os.environ.get('FMT_INCLUDE',
                        'E:/EQ_Local_Dev/akk-stack/code/build/vcpkg_installed/x64-linux/include')))
    args = parser.parse_args()
    native = '\n'.join(line for line in args.source.read_text().splitlines() if not line.startswith('#include'))
    harness = Path(__file__).with_name('sale_satchel_fixture.cpp').read_text()
    harness = harness.replace('// COMMAND_BODY', native).replace('"common/item_trade_policy.h"',
                  '"'+args.policy.resolve().as_posix()+'"')
    with tempfile.TemporaryDirectory(prefix='nightcap-sell-all-') as directory:
        cpp = Path(directory)/'test.cpp'
        binary = Path(directory)/('test.exe' if os.name=='nt' else 'test')
        cpp.write_text(harness)
        if os.name == 'nt' and not os.environ.get('CXX'):
            build = Path(directory)/'build.cmd'
            build.write_text('@echo off\ncall "C:/BuildTools/VC/Auxiliary/Build/vcvars32.bat" >nul || exit /b 1\n'
                             f'cl /nologo /EHsc /utf-8 /std:c++17 /I"{CODE}" /I"{args.fmt}" test.cpp /Fe:test.exe\n')
            subprocess.run(['cmd','/d','/c',str(build)],cwd=directory,check=True)
        else:
            subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-I',str(CODE),'-I',str(args.fmt),
                            str(cpp),'-o',str(binary)],check=True)
        subprocess.run([str(binary)],check=True)
        if args.sale_sql:
            args.sale_sql.write_text(subprocess.check_output([str(binary),'--sql'],text=True))
            args.sale_sql.with_suffix('.full.sql').write_text(subprocess.check_output([str(binary),'--sql','--full'],text=True))


if __name__ == '__main__':
    main()
