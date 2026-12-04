"""Execute RoF2's original list loop boundary, tab indexing and class predicate.

Only the example rank lookup and UI list storage are replaced. Assemble the
verified bytes into a disposable x86 test executable. Never launch or modify EQ.
"""
import hashlib
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
CLIENT = Path('E:/EQ_Local_Dev/Client_RoF2_Dev/everquest_rof2/eqgame.exe')
SERVER = Path('E:/EQ_Local_Dev/akk-stack/code')


def listing_assembly(raw):
    if hashlib.sha256(raw).hexdigest() != '2a8702ad9f722704f01355c0750be7d6f164a8b9c9128ba0cf286ea32b405b0e':
        raise ValueError('Unexpected RoF2 executable')
    pe = struct.unpack_from('<I', raw, 0x3c)[0]
    sections = struct.unpack_from('<H', raw, pe + 6)[0]
    optional_size = struct.unpack_from('<H', raw, pe + 20)[0]
    for i in range(sections):
        offset = pe + 24 + optional_size + i * 40
        if raw[offset:offset + 8].rstrip(b'\0') == b'.text':
            _, text_rva, size, file_offset = struct.unpack_from('<IIII', raw, offset + 8)
            break
    else:
        raise ValueError('Missing PE text section')

    def instructions(rva, hex_bytes):
        expected = bytes.fromhex(hex_bytes)
        pos = rva - text_rva
        actual = raw[file_offset + pos:file_offset + pos + len(expected)]
        if pos < 0 or pos + len(expected) > size or actual != expected:
            raise ValueError(f'Unexpected instructions at RVA {rva:x}')
        return 'db ' + ','.join(f'0{value:02X}h' for value in actual)

    # The original JL returns to scan_head. Preserve its exact displacement
    # while substituting a single known rank for the client's hash table.
    return f"""
.386
.model flat,C
.code
NativeEnumerates PROC
    mov edx,[esp+4]
    sub esp,18h
    xor ecx,ecx
    mov dword ptr [esp+14h],0
scan_head:
    {instructions(0x208B50, '8b 44 24 14')}
    cmp eax,edx
    jne lookup_done
    inc ecx
lookup_done:
    jmp near ptr scan_tail
    db (0186h - ($ - scan_head)) dup (0CCh)
scan_tail:
    {instructions(0x208CD6, '8b442414 40 89442414 3d4fc30000 0f8c66feffff')}
    mov eax,ecx
    add esp,18h
    ret
NativeEnumerates ENDP
NativeTabWordOffset PROC
    mov edx,[esp+4]
    push esi
    push ebx
    mov ebx,edx
    {instructions(0x208B6E, '8b4348')}
    {instructions(0x208C80, '48 83f804 7201 cc 8d34c500000000 2bf0')}
    mov eax,esi
    pop ebx
    pop esi
    ret
NativeTabWordOffset ENDP
NativeClassAllowed PROC
    mov ecx,[esp+4]
    push dword ptr [esp+8]
    call class_gate
    movzx eax,al
    ret
class_gate:
    {instructions(0x0A1F50, '8bc1 8b4c2404 8d51ff 83fa0f 7715 8b4068 ba01000000 d3e2 23c2 f7d8 1bc0 f7d8 c20400 32c0 c20400')}
NativeClassAllowed ENDP
END
"""


class ItemAttunementList(unittest.TestCase):
    def test_installed_rank_is_listed_in_general(self):
        assembly = listing_assembly(CLIENT.read_bytes())
        window = ET.parse(CLIENT.parent / 'uifiles/default/EQUI_AAWindow.xml')
        lists = {node.get('item'): node.findtext('ScreenID') for node in window.findall('Listbox')}
        self.assertEqual(lists['AAW_GeneralList'], 'List1')
        self.assertEqual(lists['AAW_ClassList'], 'List3')
        source = ROOT / 'eq-client-dll/tests/aa-item-attunement-list-native.cpp'
        with tempfile.TemporaryDirectory(prefix='nightcap-aa-list-') as name:
            stage = Path(name)
            (stage / 'list.asm').write_text(assembly, encoding='ascii')
            (stage / 'build.cmd').write_text(
                '@echo off\ncall "C:/BuildTools/VC/Auxiliary/Build/vcvars32.bat" >nul || exit /b 1\n'
                'ml /nologo /c /coff list.asm || exit /b 1\n'
                f'cl /nologo /EHsc /W4 /std:c++17 /I"{SERVER}" "{source}" list.obj /Fe:list.exe\n'
                'exit /b %errorlevel%\n', encoding='ascii')
            for command in (['cmd', '/d', '/c', 'build.cmd'], [str(stage / 'list.exe')]):
                result = subprocess.run(command, cwd=stage, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            print(result.stdout.strip())


if __name__ == '__main__':
    unittest.main()
