"""An OS welcome screen or blank framebuffer is not a GUI test."""
from PIL import Image, ImageChops, ImageStat
from pathlib import Path
import os
out=Path(os.environ['GITHUB_WORKSPACE'])/'evidence'
frames={}
for name in ('first','theme','saver'):
    im=Image.open(out/(name+'.png')).convert('RGB')
    assert im.width>=600 and im.height>=400
    thumb=im.resize((120,90))
    pixels=list(thumb.getdata())
    warm=sum(r>130 and r-b>20 for r,g,b in pixels)
    print(name,im.size,warm,'warm pixels')
    assert warm>800, 'Expected illustration not visible'
    frames[name]=thumb
for a,b in [('first','theme'),('theme','saver')]:
    delta=sum(ImageStat.Stat(ImageChops.difference(frames[a],frames[b])).mean)
    print(a,b,'difference',delta)
    assert delta>15, 'Two captures are nearly identical'
print('PASS three different rendered frames on the guest screen')
