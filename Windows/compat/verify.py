"""Match static imports and explicitly loaded application APIs against SP1.
This checks API availability, not startup or behavior on Windows 7.
"""
import os
from pathlib import Path
from collections import defaultdict
import re
import subprocess
import pefile

bits = os.environ['bits']
machine = {'32': 0x14c, '64': 0x8664}[bits]
arch = {'32': 'x86', '64': 'amd64'}[bits]
app = pefile.PE("SpringLeaf.exe")
assert app.FILE_HEADER.Machine == machine
static = {(d.dll.decode().lower(), s.name.decode()) for d in app.DIRECTORY_ENTRY_IMPORT for s in d.imports}
assert len(static) > 30
print("Static imports", len(static))
modules = {'user':'user32.dll', 'saverUser':'user32.dll', 'gdi':'gdi32.dll', 'shell':'shell32.dll',
           'kernel':'kernel32.dll', 'advapi':'advapi32.dll', 'saveDialog':'comdlg32.dll',
           'winDLL("ntdll.dll")':'ntdll.dll', 'syscall.NewLazyDLL("kernel32.dll")':'kernel32.dll'}
dynamic = set()
for name in ['main','account','platform','saver','update','scale_legacy']:
    src = (Path(os.environ['GITHUB_WORKSPACE']) / 'Windows' / (name+'_windows.go')).read_text()
    pairs = re.findall(r'(\w+|winDLL\("ntdll.dll"\)|syscall.NewLazyDLL\("kernel32.dll"\))\.NewProc\("([^"]+)"\)',src)
    assert pairs and len(pairs) == src.count('.NewProc('), name
    dynamic.update((modules[owner],symbol) for owner,symbol in pairs)
    if name == 'platform':
        assert 'user.NewProc("GetDpiForWindow"); proc.Find() == nil' in src
        assert 'gdi.NewProc("GetDeviceCaps")' in src
assert len(dynamic)>60
print("App dynamic lookups",len(dynamic))
dynamic.remove(('user32.dll','GetDpiForWindow'))
print('GetDpiForWindow is optional, checking its GetDeviceCaps fallback')
needs = defaultdict(set)
for dll, symbol in static | dynamic:
    needs[dll].add(symbol)
print("Modules required",sorted(needs))

found = {}
def examine(dll,path):
    try:
        pe=pefile.PE(str(path),fast_load=True)
    except pefile.PEFormatError:
        return
    if pe.FILE_HEADER.Machine != machine:
        return
    pe.parse_data_directories(directories=[0,2])
    if not hasattr(pe,'DIRECTORY_ENTRY_EXPORT'):
        print("No export directory",path)
        return
    version = None
    if hasattr(pe,'VS_FIXEDFILEINFO'):
        v=pe.VS_FIXEDFILEINFO[0]
        version=(v.FileVersionMS>>16,v.FileVersionMS&65535,v.FileVersionLS>>16,v.FileVersionLS&65535)
    exports={exp.name.decode() for exp in pe.DIRECTORY_ENTRY_EXPORT.symbols if exp.name}
    print('Candidate',path,version, 'machine',hex(pe.FILE_HEADER.Machine))
    # SP1 media can include original unserviced RTM DLLs. Require the
    # pinned installation image, CPU, and every requested export.
    if not version or version[:3] not in ((6,1,7600),(6,1,7601)) or not exports:
        return
    if dll not in found or len(exports)>len(found[dll]):
        print(dll, version, len(exports), 'exports', len(needs[dll]),'needed',path.name)
        found[dll]=exports
    pe.close()

for p in Path('base').rglob('*'):
    if p.name.lower() in needs:
        examine(p.name.lower(),p)

# Optional Windows shell features ship in separate component CABs.
for cab in sorted(Path('images/DS/Packages').rglob('*.cab')):
    missing={dll for dll in needs if needs[dll] - found.get(dll,set())}
    if not missing:
        break
    listing=subprocess.run(['cabextract','-q','-l',str(cab)],text=True,errors='replace',capture_output=True)
    for dll in missing:
        if dll not in listing.stdout.lower():
            continue
        target=Path('components') / cab.stem / dll
        target.mkdir(parents=True,exist_ok=True)
        print('Examining',cab.name,dll)
        subprocess.run(['cabextract','-q','-F','*'+dll,'-d',str(target),str(cab)],check=True)
        for p in target.rglob('*'):
            if p.is_file() and p.name.lower().endswith(dll):
                examine(dll,p)
missing={dll:sorted(symbols-found.get(dll,set())) for dll,symbols in needs.items() if symbols-found.get(dll,set())}
if missing:
    raise SystemExit("Not confirmed in SP1 image or packages: "+str(missing))
print("PASS:",arch,len(static),"static imports,",len(dynamic),"required application lookups,",
      len(static|dynamic),"unique symbols in",len(needs),"DLLs on WES7 SP1 media. No guest booted.")
