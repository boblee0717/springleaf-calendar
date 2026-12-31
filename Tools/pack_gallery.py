"""Build an art-only release from the 2560 x 1440 landscape layers.
Requires the djpeg and cjpeg tools from libjpeg-turbo. No EXIF is copied.
"""
from pathlib import Path
import json,sys,subprocess,concurrent.futures,tempfile,re
base=Path(sys.argv[1]).resolve()
root=Path(sys.argv[2]).resolve()
dst=root/'art'
dst.mkdir(parents=True,exist_ok=True)
inputs={}
for folder in [base,base/'jay']:
    for row in json.loads((folder/'pages.json').read_text()):
        name=row['art']
        assert re.fullmatch('[a-zA-Z0-9_-]+',name)
        src=folder/'art'/(name+'.jpg')
        assert name not in inputs or inputs[name]==src
        inputs[name]=src

def pack(src):
    ppm=subprocess.check_output(['djpeg',str(src)])
    assert ppm.split(None,3)[:3]==[b'P6',b'2560',b'1440']
    blob=subprocess.check_output(['cjpeg','-quality','83','-optimize'],input=ppm)
    assert blob.startswith(b'\xff\xd8') and blob.endswith(b'\xff\xd9')
    (dst/src.name).write_bytes(blob)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(pack,inputs.values()))
assert len(list(dst.glob('*.jpg')))==len(inputs)
print('Verified',len(inputs),'wallpaper backgrounds')
