"""Pin the immutable public image collection, and bundle its first calendar month."""
import hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
gallery=Path(sys.argv[1]).resolve()
commit=subprocess.check_output(['git','-C',str(gallery),'rev-parse','HEAD'],text=True).strip()
assert re.fullmatch('[0-9a-f]{40}',commit)
assert not subprocess.check_output(['git','-C',str(gallery),'status','--porcelain','--','art'])
images=set()
starter=set()
for name in ('quotes','songs'):
    deck=json.loads((root/'Resources'/f'{name}.json').read_text())
    assert len(deck)==366 and deck[0]['date']=='2026-12-31' and deck[31]['date']=='2027-01-31'
    images.update(r['artwork'] for r in deck)
    starter.update(r['artwork'] for r in deck[:32])
assert len(images)==395 and len(starter)==48
manifest={'baseURL':f'https://raw.githubusercontent.com/boblee0717/springleaf-calendar/{commit}/art/', 'items':{}}
total=0
for name in sorted(images):
    assert re.fullmatch('[a-zA-Z0-9_-]+',name)
    f=gallery/'art'/f'{name}.jpg'
    data=f.read_bytes()
    assert 5000<len(data)<4*1024*1024 and data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
    manifest['items'][name]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
    if name in starter:
        total+=len(data)
        for folder in (root/'Resources/Art',root/'Windows/data/starter'):
            folder.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(f,folder/f.name)
for path in (root/'Resources/gallery.json',root/'Windows/data/gallery.json'):
    path.write_text(json.dumps(manifest,indent=2)+'\n')
print('Pinned',commit,'images',len(images),'bundled',len(starter),'bytes',total)
