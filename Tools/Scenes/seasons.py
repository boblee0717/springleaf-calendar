"""Eighteen seasonal colour prints. All distances below in half-size view units."""
import math,random,json
from pathlib import Path
out=Path('build/art/seasons'); out.mkdir(exist_ok=True,parents=True)
U=random.uniform; C=random.choice; sin=math.sin; cos=math.cos
a=[]; index=[]; add=a.append
white="fffaf0"; snow="fffdf4"; ink="213547"; bark="563739"; gold="ffc74f"; red='cc4134'
def f(v):return str(round(v,2))
def col(c):return ('#'+c if c and c[0]!='@' else 'url(#'+c[1:]+')' if c else 'none')
def g(x,y,k=1,r=0):add(f'<g transform="translate({f(x)} {f(y)}) rotate({f(r)}) scale({f(k)})">')
def end():add('</g>')
def e(x,y,w,h,c,o=1,r=0):add(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(w)}" ry="{f(h)}" fill="{col(c)}" opacity="{f(o)}"'+(f' transform="rotate({f(r)} {f(x)} {f(y)})"' if r else '')+'/>')
def b(x,y,w,h,c,o=1,d=0):add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{col(c)}" opacity="{f(o)}" rx="{d}"/>')
def p(d,c,o=1,s=None,w=1):add(f'<path d="M{d}" fill="{col(c)}" opacity="{f(o)}" stroke="{col(s)}" stroke-width="{f(w)}"/>')
def l(d,c,w=1,o=1):p(d,None,o,c,w)
def line(x,y,X,Y,c,w=1,o=1):l(f'{f(x)} {f(y)}L{f(X)} {f(Y)}',c,w,o)
def grad(name,pal,rad=False):
    tag='radialGradient' if rad else 'linearGradient'; pal=pal.split()
    add(f'<{tag} id="{name}" '+('' if rad else 'x2="0" y2="100%"')+'>')
    for i,v in enumerate(pal):
        add(f'<stop offset="{i/(len(pal)-1)}" stop-color="#{v[:6]}" stop-opacity="{v[7:] or 1}"/>')
    add(f'</{tag}>')
def start(title,tags,pal,dark=False):
    random.seed(12512+len(index)); index.append(dict(title=title,tags=tags,tone="dark" if dark else "light"))
    a.clear();add('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linejoin="round" stroke-linecap="round"><g transform="scale(2)">')
    grad('sky',pal);grad('shine','fff7b8 ffbe5e:.46 f49451:0',True)
    grad('ice','ffffff fffdf5 c8e0ea 86a9c4');grad('mist','ffffff:0 fffdea:.65 fff8dd:0')
    grad('flame','fffdb7 ffaf31 e34420 aa3427',True)
    b(0,0,800,450,'@sky')
def save():
    # A tiny paper grain in repeat, with larger scattered flecks to break uniform fills.
    add('<defs><pattern id="tooth" width="69" height="73" patternUnits="userSpaceOnUse">')
    for i in range(510):e(U(0,69),U(0,73),U(.12,.72),U(.14,.56),C([ink,white]),U(.04,.155))
    add('</pattern></defs>');b(0,0,800,450,'@tooth')
    end();add('</svg>');(out/f'{len(index)-1:02}.svg').write_text('\n'.join(a))
    (out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
def gleam(x,y,w=24):e(x,y,w,w,'@shine')
def star(x,y,k,c=white):
    g(x,y,k);p('0 -10Q1 0 8 0Q0 1 0 10Q-1 0 -8 0Q0 -1 0 -10',c);end()
def flakes(n=220,night=False):
    for i in range(n):
        x=U(0,800); y=U(0,450); w=U(.35,2.6 if not night else 1.2)
        e(x,y,w,w,white,U(.18,.93)*(.38 if x<415 and y<277 else 1))
def moon(x,y,r):gleam(x,y,r*2.7);e(x,y,r,r,'fff6cf')
def streaks(y,n=200,h=450,c=white):
    for i in range(n):e(U(0,800),U(y,h),U(.7,21),U(.16,.88),c,U(.1,.63))
def ridge(y,h,c,k=0,amp=1):
    # Irregular foothills
    t=U(0,7)
    d='-5 455'
    for x in range(-5,810,4):
        v=y-h*max(0,(x-390)/410)+amp*(10*sin(x/69+t)+6*sin(x/23)+3*sin(x/8+t)+U(-2,2))
        d+=f'L{x} {f(v)}'
    p(d+'V455Z',c)
    if k:
        for i in range(125):
            x=U(0,800);v=y-h*max(0,(x-390)/410)+amp*(10*sin(x/69+t)+6*sin(x/23)+3*sin(x/8+t))
            pine(x,v+5,U(.4,1)*k,c,None)
def pine(x,y,h,c,cap='ecf5f8'):
    g(x,y,h/100)
    p('-1 0L0 -100L1.4 0Z',c)
    for j in range(9):
        yy=-92+j*10; w=(j+2)*U(1.35,2.25)
        for side in [-1,1]:
            X=w*side; Y=yy+U(2,10)
            d=f'0 {yy-14}Q{f(X*.3)} {yy-2} {f(X)} {f(Y)}l{f(-X*.32)} -1l1 3L0 {yy+4}'
            p(d,c)
            if cap:p(f'0 {yy-13}Q{f(X*.4)} {yy} {f(X)} {f(Y-1)}Q{f(X*.66)} {yy+6} 0 {yy-5}',cap,U(.6,1) if side<0 else U(.25,.65))
    end()
def winter(dark=False):
    if dark:ridge(315,113,'344564');ridge(332,77,'22374f',36)
    else:ridge(305,98,'bbd4dc');b(0,245,800,100,'@mist');ridge(335,75,'8dabbf',39)
def leaf(x,y,k,ang,c,kind=0):
    g(x,y,k,ang)
    if kind==0:
        p('0 2L-9 6L-7 3L-15 3L-12 1L-18 -5L-10 -4L-12 -8L-5 -4L-8 -15L-4 -12L0 -23L3 -11L8 -16L5 -4L13 -9L10 -4L18 -6L13 1L16 3L7 3L10 6Z',c)
        l('0 10V-18M-12 -3L0 2L11 -3','ffcd72',.66)
    else:
        p('0 6Q-4 -6 -14 -10Q-11 -21 -1 -19L0 -13L1 -20Q11 -20 14 -10Q5 -6 0 6',c)
        l('0 11V2M-8 -14L0 2L9 -14','fff6ab',.66)
    end()
def tree(x,y,k,palette,kind=0,r=0):
    g(x,y,k,r)
    p('-16 1Q2 -61 -10 -134L0 -194L7 -117Q4 -38 17 4',bark)
    l('-10 0Q-2 -67 -6 -126','bf7653',2)
    for j in range(23):
        angle=U(-1.4,1.4);w=U(32,121); X=sin(angle)*w; Y=-U(119,162)-w*cos(angle)
        yy=U(-55,-112)
        d=f'1 {f(yy)}Q{f(X*.19)} {f(Y+40)} {f(X)} {f(Y)}'
        l(d,bark,U(1.4,5.6))
        for u in range(4):
            x=X+U(-31,31); y=Y+U(-36,17)
            line(X*.83,Y+13,x,y,bark,1)
            e(x,y,U(12,25),U(9,19),C(palette),.89,U(-30,30))
            for v in range(31):e(x+U(-23,23),y+U(-19,13),U(1,6),U(1,4),C(palette),U(.54,1),U(-70,70))
            if j%2==0:leaf(x,y-12,.46,U(-180,180),C(palette[-3:]),kind)
    end()
maple='9a3034 b53321 d34620 ec6229 fa953d fbc34c'.split()
gingko='b37a18 d49a19 efb416 fccb21 ffe85d fff4b4'.split()

start('枫桥下的秋水','枫 溪流 秋天 桥 等待','f5e4d1 fff9df ffd599')
moon(490,132,47);ridge(304,135,'d6b698');ridge(326,132,'b77355')
grad('creek','e9ba8a 649f9a 2f5e64');b(0,321,800,140,'@creek');streaks(322,240)
p('0 315Q380 314 453 339Q268 336 126 450H0','7c6041')
p('0 347Q197 324 322 351Q154 370 144 450H0','d18a31')
p('800 274Q689 277 645 321T516 375Q699 391 749 450H800','67403c')
tree(730,312,1.26,maple,0,-10)
for i in range(230):
    x=U(0,233);y=U(327,430)
    if 0<x<210-(y-327)*.72:e(x,y,U(1,5),U(.8,2),C(gingko[:3]+maple),.74)
for i in range(3):
    c=['652d31','b63623','f2984f'][i]
    l(f'308 {345-i*5}Q482 {215-i*5} 692 {319-i*5}',c,[14,7,1.3][i])
l('310 312Q482 183 692 286','a32e1c',5)
for j in range(17):
    t=j/16;x=308+348*t+36*t*t;y=345-260*t+234*t*t
    line(x,y-4,x,y-38,'a32e1c',4);e(x,y-38,3,3,gold)
for j in range(76):
    x=C([U(0,206),U(532,800)]);y=U(371,450) if x<205 else U(318,416)
    e(x,y,20,8,'463938');e(x-2,y-3,15,6,C(['966841','c69454','6b6350']))
for j in range(87):leaf(U(440,810),U(30,434),U(.18,.75),U(-180,180),C(maple))
for j in range(37):leaf(U(0,700),U(388,465),U(.15,.85),U(-180,180),C(maple))
save()

start('银杏长椅','公园 银杏 晴天 思念 长椅','c6e3df fef9df ffe4a7')
ridge(314,12,'c2c495')
b(0,306,800,150,'f4cb7b')
for x in range(2,500,18):
    top=U(288,306)
    line(x,323,x,top,'767850',1.8)
    for i in range(19):
        e(x+U(-13,13),top+U(-7,6),U(2,9),U(2,7),C(['a8a859','b8ad5b','dbba59']),.88)

p('0 362Q437 293 824 321L810 426Q530 339 0 458','ffedc6')
for i in range(900):e(U(0,800),U(322,452),U(1,7),U(.4,2.3),C(gingko),.8,U(-19,19))
for x in [727,616,485]:e(x-145,369,168,5,'ac662b',.34,-9)
tree(732,359,1.34,gingko,1,-8)
g(570,352)
for x in [-66,66]:
    l(f'{x} 10l8 -22l-4 -45M{x+7} -15l16 26',ink,5)
    l(f'{x} -12q-14 -26 16 -17v16',ink,3)
for y in [-54,-43,-32,-17,-10]:
    b(-78,y,159,9 if y<-20 else 6,bark,1,1)
    b(-77,y,158,2,'f9b15b')
    for x in [-62,69]:e(x,y+3,1,1,'f5d070')
end()
b(476,187,5,160,ink);b(472,322,13,26,ink,1,4)
g(478,183);gleam(0,0,44);p('-9 12L-17 -20H17L9 12Z','fff7b3',1,ink,3);p('-22 -20L0 -36L22 -20',ink);l('0 -43V-33M-4 -20L-2 12M5 -20L3 12',ink,2);end()
for i in range(64):leaf(U(428,787),U(63,404),U(.19,.73),U(-180,180),C(gingko),1)
for i in range(29):leaf(U(0,790),U(400,468),U(.3,1.55),U(-180,180),C(gingko),1)
save()

start('柿熟霜降','老院子 柿子 瓦檐 秋 乡愁','d8d9ce fff6dd f3cb9e')
ridge(310,62,'a6a693')
p('0 356Q551 284 800 310V450H0','efe2ce');p('0 369Q555 288 800 320V341Q404 315 0 394','a69784')
for j in range(70):
    g(j*12,346-j*1.59+j**2*.012)
    p('0 12L10 -21L21 -23L13 12Z','4b5150')
    e(6,11,7,5,'303b42');e(6,10,5,3,'768078')
    line(0,9,10,-21,'8c928e',1);end()
for i in range(210):
    x=U(0,800);y=U(399-56*x/800,450);e(x,y,1,U(1,17),'8d6b56',.15)
p('832 -30Q721 115 502 174L490 178Q694 153 829 52',bark)
l('790 44Q696 158 683 208T530 279M612 147Q552 110 496 118M682 94L597 89L517 36',bark,6)
for x,y in [(493,178),(538,168),(550,119),(694,183),(677,216),(620,255),(570,272),(731,106),(603,90),(539,55),(771,87)]:
    g(x,y,U(.72,1.31),U(-20,20));l('0 -8L0 20',bark,2)
    if U(0,1)<.67:
        p('0 4Q-23 -33 -51 -20Q-42 11 0 4','a45227');l('0 4L-46 -17',gold,.8)
    e(0,25,22,20,'@flame');e(-7,16,5,2,'fffab9',.7,-30)
    p('0 4L10 2L6 6L17 11L2 9L-6 14L-5 8L-15 6Z','534231')
    end()
for x in [463,532,692]:
    g(x,326-x*.132+(x/12)**2*.012,1.28)
    p('0 0Q-7 -6 -3 -13Q-5 -24 1 -24Q6 -24 6 -19L12 -17L6 -16Q15 -7 0 0L-13 7Z',ink);e(0,-9,5,7,'85604d');e(2,-20,1,1,white);end()
save()

start('芦花渡','芦苇 孤舟 黄昏 江南 菊花台','ecd8c5 ffe7b4 f6b77e')
moon(543,208,56);ridge(303,97,'d69771');ridge(317,49,'af6355')
grad('riv','ffe8a4 e59d70 a85551');b(0,316,800,140,'@riv')
for i in range(140):e(U(500,590),U(316,450),U(1,48),.9,'ffefaa',.65)
streaks(317)
g(536,338);p('-102 -17Q-45 0 101 -13L80 1Q-16 9 -85 0',ink)
p('-34 -7Q-26 -65 -6 -65H51Q72 -65 69 -8Z','7e4338')
for x in range(-5,60,6):l(f'{x-27} -8Q{x-20} -63 {x} -64','f5bb68',2)
p('19 -8Q29 -65 45 -65Q66 -65 67 -8',ink);l('-113 -6L-46 -36',bark,3);gleam(37,-17,30);e(37,-17,5,7,gold);end()
for i in range(11):
    g(U(440,704),U(59,194),U(.38,.95),U(-25,25));l('-14 -6Q-4 -6 0 0Q3 -7 16 -6','633f41',2);end()
def grass(x,y,h,c,fluff=False):
    g(x,y,h/120,U(-35,31))
    l('0 0Q12 -70 -7 -122',c,1.3)
    p('0 -8Q5 -54 52 -105Q16 -52 0 -8M2 -28Q-7 -81 -42 -91Q-12 -70 2 -28',c)
    if fluff:
        for i in range(26):
            t=U(0,1);e(-5-t*14+U(-3,3),-112-t*34,1.7,U(4,14),C(['fee5a6','fff5d0','cb8a51']),.8,U(-48,-6))
    end()
for i in range(77):
    x=C([U(660,821),U(-10,202)]);grass(x,474,U(52,208 if x>600 else 108),C(['633339','984333','bb6950']),i%2)
save()

start('驶过秋山的慢车','火车 山谷 秋天 稻香 远方','c9e4e6 ffeacc f7dc84')
ridge(297,192,'a8b6b2',0,1.2);ridge(324,134,'748575',31);ridge(347,115,'475e4b',42)
for i in range(480):
    x=U(0,800);y=U(302,385)-max(0,x-390)*.29
    e(x,y,U(3,13),U(3,13),C(maple+gingko[:3]),.72)
for x in range(7,820,94):
    g(x,334-x*.087,1,-5)
    p('0 -1H95V150H84V60C84 9 14 9 14 60V150H0Z','715851')
    l('12 106V60C12 4 86 4 86 60V118','b79669',4);end()
g(0,334,1,-5);b(-5,-10,850,13,'473838');b(-5,-4,850,3,'ceaf7b')
for j in range(3):
    g(444+141*j,-16)
    for x in [21,31,106,116]:e(x,0,6,6,ink)
    b(0,-53,138,52,'ad3724',1,5);b(0,-44,138,30,'ffedbe');b(-1,-58,140,9,'474849',1,4)
    for i in range(7):
        b(i*18+8,-41,14,22,'304654',1,2);b(i*18+9,-40,11,8,'78a0aa');b(i*18+8,-31,13,1,'d6a479')
    b(4,-9,130,1,gold)
    if not j:
        gleam(3,-10,18);e(4,-11,3,3,white);b(24,-51,1,47,bark)
    end()
end()
ridge(394,-9,'c58634',0,1.7)
for i in range(700):
    x=U(0,810);y=U(387,452);e(x,y,7,4,C(gingko+maple),.7)
tree(117,478,.53,maple)
save()

start('丰收的小推车','南瓜 田间 乡间 秋收 稻香','f2e2c7 fff3c2 e1a94b')
ridge(318,89,'a59968');ridge(338,65,'808345')
for x in range(0,850,69):
    b(x,298,7,62,'7f603d');line(x,313,x+69,311,bark,3)
p('0 340Q460 389 800 295V450H0','d8aa52')
for i in range(170):grass(U(0,800),U(384,490),U(13,55),C(['9a652c','be8236','f9c256']))
e(568,385,180,13,'604531',.53)
def pumpkin(x,y,k):
    g(x,y,k,U(-22,22))
    p('0 0Q12 -30 -7 -39L-2 -48Q23 -33 7 -7','515130')
    for u in [-23,23,-14,14,0]:
        e(u,0,16,29-abs(u)*.21,'b44916')
        e(u,-3,14,25-abs(u)*.21,'ed761a');e(u-5,-10,6,13,'ffc451',.63)
    end()
g(617,339,1,-6)
l('-227 -69L-97 4H112',bark,10)
for x,y,k in [(-65,-73,1.2),(28,-84,1.35),(66,-62,.86),(-20,-118,.85),(-10,-61,1.22)]:pumpkin(x,y,k)
for y in range(3):
    b(-112+6*y,-64+21*y,224-12*y,19,'9c4626')
    b(-112+6*y,-64+21*y,224-12*y,3,'ed9140')
    for x in [-82,82]:e(x,-53+21*y,3,3,bark)
end()
for i in range(16):g(601,346,1,i*22.5);b(-2,-47,4,48,'613526');end()
for r,c,w in [(49,ink,7),(44,'b9622a',4),(10,bark,8)]:add(f'<circle cx="601" cy="346" r="{r}" fill="none" stroke="#{c}" stroke-width="{w}"/>')
pumpkin(689,378,.79);pumpkin(747,367,1.23);pumpkin(487,393,1.15)
for i in range(22):grass(U(714,820),452,U(45,250),'805129',True)
save()

start('橡树上的邻居','松鼠 松果 橡树 秋天 可爱','ede0ad fff4ce d3ad6a')
for i in range(81):e(U(0,800),U(324,470),U(6,34),U(6,38),C(['a18548','d37b3b',white]),.26)
p('170 462Q574 301 829 312V412Q560 363 330 467','5e4137')
for i in range(67):
    x=U(297,820); y=U(319,363)+(800-x)**2*.00048
    line(x,y,x-46,y+(800-x)*.05,C(['b47442','362c28','f9bc62']),U(1,5),.54)
g(593,334)
p('28 0C239 7 247 -282 120 -256C19 -236 104 -140 127 -183C75 -181 238 -99 28 -32','b44722')
for i in range(120):
    t=U(-1.82,1.48);x=118+U(55,82)*cos(t);y=-136+U(100,128)*sin(t)
    e(x,y,1.9,U(7,22),C(['bd4924','ef903c','a73622','f6b455']),.63,t*57)
p('-54 0C-124 -99 -17 -165 25 -137Q100 -101 74 -19Q68 8 -54 0','c55425')
p('-52 0Q-110 -67 -45 -124Q14 -94 -10 0','ffe5b8')
e(24,-43,49,45,'a7411e');e(-6,-5,50,9,'af411d')
p('-112 -113Q-104 -156 -66 -166L-64 -208Q-38 -189 -41 -166L-26 -214Q4 -181 -12 -153Q18 -100 -68 -97Z','bd4a1f')
p('-111 -113Q-76 -102 -54 -125Q-49 -84 -110 -105','ffdaa1')
e(-107,-116,7,4,ink);e(-69,-139,9,10,ink);e(-72,-142,3,3,white)
l('-36 -149L-26 -192','ffb065',4)
e(-91,-74,14,21,'ac7037');e(-91,-88,18,8,bark);l('-95 -90L-91 -98',bark,3)
l('-28 -97Q-37 -65 -81 -71','9a3018',15);l('-66 -82L-86 -79','e26726',8)
for i in range(95):
    x=U(-6,43);y=U(-104,-35);line(x,y,x+4,y+6,'ffbc66',1,.5)
end()
for i in range(40):leaf(U(670,815),U(-18,88),U(.51,1.94),U(-100,200),C(maple))
save()

start('一池红叶','水面 锦鲤 枫 倒影 秋','173947 205461 45877a',True)
def koi(x,y,k,r):
    g(x,y,k,r)
    p('0 63Q-2 95 -42 125Q-23 119 -17 102Q-20 140 -5 149Q8 119 0 63M-12 -25Q-64 -23 -52 12Q-23 3 -12 -25M24 -43Q68 -37 51 5Q39 -20 24 -43','fff8da',.73)
    p('0 93C-8 43 -36 24 -33 -42C-30 -125 56 -92 34 -21Q2 46 0 93','fff1cf')
    p('-29 -52Q-6 -112 26 -69Q42 -52 24 -42Q18 -59 1 -36Q-8 -48 -29 -52M-27 -7Q-24 -38 2 -23T29 -10Q3 4 0 31Q-31 18 -27 -7M-6 51Q5 28 6 39L0 82','f65527')
    for x in [-26,27]:e(x,-54,3,5,ink)
    for i in range(80):
        x=U(-19,20); y=U(-46,21)
        l(f'{f(x)} {f(y)}q4 5 8 0',white,.86,.57)
    end()
for i in range(80):e(U(0,800),U(302,460),U(8,47),U(2,8),'83bdaa',.22)
koi(566,208,1.24,26);koi(703,243,.84,182)
for x,y in [(460,294),(730,124),(263,395)]:
    for r in [22,39,48,71]:l(f'{x-r} {y}a{r} {r*.41} 0 1 0 {2*r} 1a{r} {r*.41} 0 1 0 -{2*r} -1',white,.72,.43)
for i in range(44):
    x=U(0,800);y=U(341,460) if x<628 else U(-36,465)
    leaf(x,y,U(.22,1.64),U(-150,150),C(maple[1:]))
save()

def bank(d,c='fff9ef',shade='abc6de'):
    p(d+'V455H0',shade)
    g(0,-5);p(d+'V455H0',c);end()
def window(x,y,w,h):
    b(x-3,y-3,w+6,h+6,ink);b(x,y,w,h,'ffb046')
    b(x+1,y+1,w*.46,h*.47,'ffeca0');b(x+w*.49,y,1.7,h,bark)
    b(x,y+h*.46,w,2,bark);b(x-4,y+h+2,w+8,4,snow,1,2);gleam(x+w/2,y+h*.5,w*.95)
def cabin(x,y,k):
    g(x,y,k)
    b(-98,-104,194,104,'654048')
    p('5 -88L51 -145L98 -87V0H5','864135')
    for y in range(-86,0,8):
        line(-96,y,94,y,'472f3b',2);line(5,y-2,94,y-2,'ca7448',1)
        e(5,y-3,4,4,'b66740')
    b(68,-159,15,62,'723945');b(64,-165,23,10,'c2d1e6',1,2)
    p('-119 -86L-66 -158H54L113 -84L99 -81L51 -132L15 -81Z',ink)
    p('-116 -94L-69 -162H52L10 -94Z','a4bcd6')
    for i in range(22):
        w=U(-109,4);line(w,-94,w+40,-151,'d1deeb',U(.2,1.9))
    l('-119 -94L-69 -162H52L111 -90','e9f5ff',8);l('9 -92L52 -162','fef9f2',7)
    for j in range(18):
        x=U(-117,9);p(f'{f(x)} -92l2 {f(U(4,19))}l2 -11Z','bee1ff')
    window(-75,-69,25,33);window(-33,-69,25,33);window(57,-64,26,28);window(43,-110,14,17)
    b(17,-67,28,67,'432f32');b(21,-63,20,61,'ad5032');window(22,-58,18,23);e(38,-28,2,2,gold)
    end()
start('林场的灯还亮着','猎户小屋 雪松 冬天 屋顶 温暖 回家','192542 393f69 e28f76',True)
flakes(188,True);moon(507,114,31);winter(True)
for x in [36,83,115,261,454,495,723,789]:pine(x,370,U(54,88) if x<420 else U(160,310),'182639','8da2c5')
bank('0 345Q245 316 463 360T825 318','97acc8')
p('665 167C712 114 590 154 629 105S581 59 538 54Q666 56 644 115Q700 135 676 167','ffd7bd',.28)
cabin(591,343,1.02)
bank('0 403C278 434 524 325 617 348Q735 330 810 347','b5c9dd')
p('620 343Q515 373 567 384Q650 416 249 453H387Q646 426 591 386Q552 377 631 343','e7e2de')
for i in range(13):
    x=i*32.3;y=395-41*(i/12)**2
    b(x,y-22,6,45,ink);e(x+3,y-24,6,3,snow)
    if i<12:line(x,y,x+32,y-5,ink,4)
pine(776,432,398,'141f35','c7dcef');flakes(380)
save()

start('平安夜的星光','圣诞树 星星 雪松 圣诞星 冬夜','0f2038 193355 29717a',True)
flakes(340,True)
ridge(342,62,'16334a',36)
bank('0 338Q267 318 813 360','91b4ca')
for x in [32,82,179,251,374,420,513,722,768]:
    cabin(x,U(342,365),U(.20,.34))
for x in [119,135,145,204,228,317,311,330,348,369,460,535,734,803]:
    pine(x,352,U(34,71),'213c57','c1dfef')

bank('0 354Q328 379 809 346','b7cbdd')
e(619,374,153,13,'6784a5')
pine(610,376,310,'0c3038','aed8df')
for j in range(6):
    w=16+8*j;y=131+j*36
    l(f'{610-w} {y}q{w} {w*.61} {w*2} 1',gold,1.2)
    for i in range(10+j*2):
        v=U(-1,1);x=610+w*v;yy=y+w*.31*(1-v*v)+U(-8,9)
        gleam(x,yy,U(6,18));e(x,yy,U(1,3),2.1,C([white,'ffbf27','e73425']))
    for i in range(4):e(U(610-w,610+w),y+U(-9,21),4,5,'@flame')
g(610,69);gleam(0,0,61);p('0 -23L6 -6L22 -6L9 5L14 21L0 11L-14 21L-9 5L-22 -6L-6 -6','ffe078');star(0,0,1);end()
for x,y,k,c in [(658,374,.82,'ca3241'),(633,387,.57,gold),(536,380,.74,'d45134')]:
    g(x,y,k);b(0,-41,47,41,c);b(-2,-48,51,11,c);b(19,-49,7,49,white)
    l('22 -47C-24 -70 18 -86 22 -47C27 -81 62 -63 22 -47',white,4);end()
for i in range(27):star(U(430,789),U(50,339),U(.2,.78))
flakes(267);save()

start('围巾借给雪人','雪人 围巾 冬天 可爱 童年','a7d0e1 fbf8ec d0e1f5')
winter();bank('0 320Q415 309 825 351')
for i in range(21):
    x=i*42;y=339+6*sin(x/242)
    line(x,y,x+42,y+2,'7390a1',4);b(x,y-23,7,48,'647e89',1,3);e(x+3,y-23,7,4,white)
bank('0 370Q451 389 825 328')
e(601,383,117,14,'accbd8')
l('587 281L505 242L484 209M504 241L470 237M664 282L728 231L756 198M728 230L762 227',bark,5)
e(619,298,86,94,'@ice');e(610,169,59,57,'@ice')
for x,y in [(563,166),(598,162),(566,195),(575,198),(584,198),(594,194),(602,190)]:e(x,y,4 if y<172 else 2.5,4 if y<172 else 2.5,ink)
p('578 172Q592 177 578 185L534 182','ed661f');l('542 181L576 176','ffb74d',2)
for y in range(267,340,30):
    e(584,y,7.5,7.5,ink);e(581,y-3,2,2,white)
g(612,146,1,10)
grad('hat','912748 df4a40 af1e32')
p('-58 0Q-49 -81 0 -73Q59 -73 58 0','@hat')
for x in range(-52,57,9):l(f'{x} -10Q{x} -39 {x/2} -65','f98566',1.8)
b(-64,-17,129,26,'a11f39',1,8)
for i in range(34):e(U(-12,13),U(-87,-73),6,7,'fef8e9')
end()
l('564 218Q610 240 665 207L701 253Q724 281 777 263','92263d',29);l('564 214Q610 238 665 202L701 248Q724 276 777 258',red,20)
for x in range(753,784,9):line(x,250,x+7,274,'fde797',4)
for x in range(0,861,32):grass(x,475,U(26,75),C(['9e7257','c69b78']))
flakes(346);save()

start('北方的末班站','车站 站台 雪夜 一路向北 等待','172942 2f3c5e 837182',True)
ridge(321,79,'202d44',32)
bank('0 318Q363 309 825 322','7594ad')
p('317 312L335 312L431 450H0V420','383b52')
for i in range(22):
    v=(i/22)**3
    line(316-383*v,315+140*v,334+108*v,315+140*v,'9b8590',.4+5*v)
for x in [-28,382]:
    line(325,314,x,453,'1e293e',4);line(326,313,x+4,453,'d4d8e3',1.6)
p('339 315L473 455H821V325','283247');p('339 315L482 452H811V333','c7bac1');p('339 315L505 455H559Z','daa355')
p('433 223L800 28V149L432 244',ink)
for i in range(8):
    t=(i/8)**2;x=444+t*381;y=224-94*t
    b(x,y,4+13*t,107+t*97,'132132');gleam(x+8,y,20+40*t);e(x+6,y,6+t*6,2+t*4,'ffed9c')
p('433 222L803 25V146L432 244','23394f');l('437 222L803 26','bccad7',6);l('436 242L801 146','587588',6)
b(662,92,21,270,'152237');l('668 103L601 103V131',ink,8)
e(601,173,48,48,'09192c');e(601,173,42,42,'fcecc4');gleam(601,173,74)
for j in range(12):
    g(601,173,1,j*30);b(-1,-39,2,6,ink);end()
l('589 152L601 173L631 163',ink,3);e(601,173,4,4,bark)
for x,y,k in [(730,382,1),(564,342,.57)]:
    g(x,y,k)
    for i in [3,52]:b(i,-6,8,8,ink,1,2)
    l('19 -56V-93H45V-56',ink,4);b(0,-62,64,56,'a14937',1,7)
    for i in [8,48]:b(i,-62,6,56,bark)
    b(24,-57,17,8,'e7b370',1,2);end()
for x in [318,336]:gleam(x,308,30);e(x,308,3,3,'fffabb')
flakes(323);save()

start('霜河双鹤','丹顶鹤 雾凇 雪山 古风 青花瓷','cbd2d7 fffbeb d8b9a2')
e(514,137,47,47,'dc6950')
p('0 342L209 313L438 296L587 231L627 242L780 114L841 126V419H0','a6afba')
p('460 293L587 231L627 242L780 114L843 118V169L746 216L766 164L716 210L704 198L632 256L586 245','fef9ed')
b(0,222,800,127,'@mist');ridge(347,45,'848790',19)
grad('pond','b0bfca eae6db c3ccce');b(0,350,800,104,'@pond');streaks(350,286)
def crane(x,y,k):
    g(x,y,k)
    for i in [-13,11]:
        l(f'{i} -5l-2 40l8 35',ink,2);e(i,73,20,1,ink,.46)
    p('50 -8Q-6 -47 -37 -10L-49 5Q-8 21 35 8L57 12','fffefa')
    p('0 -16Q41 -20 66 15L49 8L55 17L30 7L34 13Q-7 10 0 -16',ink)
    p('0 -19Q-39 -27 -47 -49Q-67 -99 -31 -113L-30 -107Q-61 -95 -30 -49L-15 -20',ink)
    p('-26 -110C-75 -94 -26 -48 -21 -36Q-63 -86 -48 -103Q-41 -115 -26 -110',snow)
    e(-30,-110,12,7,ink);e(-31,-115,9,3,red);e(-24,-110,1,1,white)
    p('-20 -112L11 -102L-22 -107','963e2c')
    for i in range(9):l(f'{-25+i*3} -12q15 10 38 11','d7d6d2',1.75)
    end()
crane(657,279,1.24);g(553,306);add('<g transform="scale(-1 1)">');crane(0,0,.83);end();end()
for i in range(59):
    x=C([U(690,811),U(-11,183)])
    grass(x,486,U(64,186 if x>600 else 110),'726051',i%4==0)
bank('0 408Q99 392 209 432Q655 470 801 380')
flakes(120);save()

start('两个人的冰湖','冰面 滑冰 冬天 星空 浪漫','131f3e 352f61 c0597a',True)
flakes(196,True)
for x,y,k in [(628,89,1),(569,112,.61),(454,157,.54),(712,49,.77)]:
    gleam(x,y,13);star(x,y,k)
l('770 48L434 221',white,1,.48);gleam(434,221,12)
ridge(308,12,'363351');ridge(338,40,'222846',30)
grad('lake','994a68 703957 25305b');b(0,326,800,138,'@lake')
for i in range(53):
    x=U(0,780);y=U(317,330);gleam(x,y,7);e(x,y,1.5,1.3,gold);e(x,335,U(.25,1),U(2,12),gold,.36)
streaks(330,115,450,'fac5a6')
for i in range(4):
    l(f'568 {367+i}C411 {303+i} 110 {408+i} 380 {407+i}S815 {394+i} 661 {366+i}','fbb4be',.6,.57)
def skater(x,y,k,c):
    g(x,y,k)
    e(-12,0,47,3,'1b1e3d')
    p('0 1L-5 -20L-23 -46L-6 -55L5 -28L6 -7L14 -1Z',ink)
    l('-13 -56L-41 -25L-69 -31',ink,9)
    l('-70 -37L-71 -25M0 1H13',white,2)
    p('-37 -39Q-22 -52 -15 -77Q-17 -95 -4 -98Q10 -99 9 -86L5 -69L13 -40Q-15 -32 -37 -39',c)
    l('-5 -87L19 -66L43 -77M-6 -84L-34 -75L-57 -86',c,9)
    e(0,-107,11,14,'f8be91');p('-11 -101Q-22 -127 -2 -123Q13 -123 11 -109L-4 -115L-6 -101',ink)
    p('-15 -111Q-14 -138 9 -118L13 -111',c)
    l('3 -94Q-15 -99 -29 -96T-70 -101',gold,5)
    e(45,-77,5,5,ink);e(-59,-87,5,5,ink);end()
skater(562,368,1.09,'f15c4b')
g(662,368);add('<g transform="scale(-1 1)">');skater(0,0,1.18,'679dbf');end();end()
for x in [562,658]:
    for i in range(31):e(x+U(-12,12),U(371,445),U(1,14),1,red if x==562 else '679dbf',.24)
for i in [773,809]:pine(i,419,U(155,276),'151f40','66798e')
flakes(150);save()

start('新雪里的狐狸','雪狐狸 森林 松林 冬天 脚印','c9dce4 f9f7ef d0dee2')
ridge(326,54,'ccd7da',29)
def birch(x,y,k,r):
    g(x,y,k,r);b(-12,-454,26,465,'b5c3c7');b(-13,-451,20,453,'fff9e9')
    for i in range(43):
        yy=U(-448,0)
        e(C([-9,8]),yy,U(2,7),U(.3,3),C(['3e4d56','7e8f9c']),.87)
    l('1 -200Q43 -232 61 -320M-3 -158Q-68 -203 -77 -276M-4 -300L-61 -361','788e9a',4)
    end()
for x in [788,710,510,624,758,565,474]:birch(x,333,U(.63,1.24),U(-4,5))
bank('0 337Q287 296 444 345Q726 284 845 331')
e(598,355,162,16,'a3c4d5',.58)
g(572,350)
p('29 -3Q170 19 178 -116Q167 -82 125 -79Q57 -74 57 -36','db5e23')
p('116 -24Q175 -51 178 -116Q165 -83 129 -80L140 -73L121 -68L139 -68','fff8e7',1,'d6ad81',.88)
p('-68 1L-52 -101L-10 -142Q26 -127 48 -64L54 2','c7581d')
p('-44 -119Q-61 -81 -28 -28L-20 -47L-12 -32L2 -61L6 -51L14 -108','fff8ea')
e(28,-37,36,38,'e97729')
p('-54 -52L-44 -5L-58 1H-32L-36 -49M-21 -48L-9 -6L-19 2H6L-9 -56','67342b')
p('-90 -117L-68 -142L-76 -193Q-51 -181 -44 -166L-17 -163L15 -200L9 -153L25 -119L-46 -80Z','f17a20')
p('-66 -150L-72 -184L-52 -166M-18 -156L8 -188L2 -153','66332f')
p('-89 -114Q-57 -142 -47 -103Q-17 -140 21 -118Q-13 -89 -46 -80','fff4d6')
for x in [-67,-29]:e(x,-127,4,6,ink)
e(-49,-102,7,5,ink)
for i in range(89):
    x=U(16,41);y=U(-64,-22)
    line(x,y,x+U(3,8),y+U(3,7),C(['fba757','d05b22']),1)
end()
bank('0 399Q211 324 482 358Q608 366 810 340','f3f9fa')
for i in range(9):
    x=486-i*38;y=367+i*7+(i%2)*9
    e(x,y,7,3,'adbfca')
    for j in [-4,0,4]:e(x+j+4,y-4,1.5,1.2,'8babbc')
birch(764,449,1.14,7)
flakes(328);save()

start('极光守望塔','灯塔 海岸 北极光 冬夜 搁浅','0e1e39 183354 429695',True)
grad('aurora','91ffcf:0 7cfccf:.16 64ffd2:.7')
for i in range(185):
    t=i/185;x=432+382*t;y=215-162*t+41*sin(t*10)
    p(f'{f(x)} {f(y)}l51 -206h6l-51 204Z','@aurora',.52)
flakes(388,True)
ridge(321,32,'1d4060')
grad('sea','518b97 244565 0a1c3c');b(0,323,800,130,'@sea')
streaks(323,366)
p('606 123L130 205L605 112','ffe694',.11)
g(615,298)
p('-46 0L-24 -149H25L43 0','dbdedd')
p('-38 -40L-32 -82H34L39 -40M-28 -114L-26 -138H27L30 -114','bd3f3b')
p('8 -149L26 -149L46 0H9','143152',.43)
b(-37,-155,76,11,ink);b(-24,-196,48,42,'fff5a2')
for i in range(-24,25,12):b(i,-198,3,45,ink)
p('-35 -196L-5 -219L0 -240L5 -219L36 -196',ink)
l('-35 -196L-7 -218','c1dbe5',4);gleam(0,-174,62)
for j in range(-36,39,9):b(j,-172,1,18,ink)
b(-36,-172,74,1,ink);b(-8,-35,17,35,ink,1,5);window(-7,-106,12,18)
end()
cabin(709,314,.43)
p('253 464L381 363L465 338L493 302L606 293L724 302L817 250V450','10283c')
p('290 428L381 357L465 336L493 299L606 288L723 296L817 247V287L766 307L728 302L712 313L608 302L533 327L544 308L476 347L420 354L375 384','ccdfdf')
for i in range(107):
    x=U(409,810);y=U(363,460);line(x,y,x+19,y-8,'37516c',U(1,6),.45)
save()

start('新年的第一封信','信箱 知更鸟 冬日 情书 圣诞','d0e1e2 ffedd6 ffb77e')
moon(520,142,54);ridge(316,75,'a5adb0',31)
for x in [74,221,396,792]:cabin(x,347,U(.22,.41))
bank('0 342Q508 313 801 370')
b(592,262,33,189,'764435');b(594,270,15,186,'ac7143')
for i in range(38):
    x=U(593,625);y=U(290,430)
    line(x,y,x+1,y+U(4,43),bark,.52)
b(464,281,277,18,bark,1,5)
grad('postal','ef7063 c53834 982638')
p('478 280V195Q480 146 534 146H663Q722 146 722 200V280Z','@postal')
p('477 280V195C477 131 585 131 585 195V280Z','902434')
p('483 278V197C483 138 579 138 579 196V278Z','d24437')
b(494,210,74,10,bark,1,3);b(491,207,79,5,'ffc58e',1,2)
g(530,226,.8,-8)
b(-37,-12,73,49,'ffedbe')
l('-37 -12L0 15L36 -12M-36 36L-8 10M36 36L8 10','b67543',1)
e(0,14,6,6,red);end()
b(628,118,6,102,ink);b(628,109,49,27,red,1,2);e(631,220,11,11,bark);e(631,220,6,6,gold)
l('475 193Q478 140 531 141H678Q724 142 725 190',snow,11)
l('510 147H678',snow,14)
g(535,103)
l('-10 21L-9 35M5 21L2 35',bark,2)
p('12 9L58 -11L49 1L60 -1L19 17',ink)
e(0,0,30,27,'6b5047');e(-10,4,21,22,'dc662e');e(-17,-15,17,17,bark);e(-22,-20,3,3,ink);e(-22,-21,1,1,white)
p('-31 -19L-48 -12L-30 -12',ink);p('-7 0Q8 -19 39 7L15 17Z','403f47')
for i in range(5):l(f'{i*5} 2l11 7','aa7152',1)
end()
for i in range(41):
    x=C([U(-20,245),U(694,826)])
    grass(x,462,U(39,130 if x<400 else 195),'85534a',i%3==0)
bank('0 407Q194 444 460 406T809 416')
flakes(340);save()

start('窗台上的桂圆红茶','冬日 热茶 雪 咖啡 暖意 记忆','2a3650 4b506b b78273',True)
ridge(313,145,'263756',26)
for x in range(8,800,64):
    y=U(318,372)
    cabin(x,y,U(.23,.39))
for x in [747,522,809]:pine(x,371,U(91,215),'172338','8193b0')
flakes(390)
for i in range(170):
    x=U(0,807);y=U(286,391)
    gleam(x,y,U(1,18));e(x,y,U(.4,2),U(.6,3),gold,.42)
b(752,0,48,450,'422e34');b(752,0,7,450,'c67440');b(0,351,800,23,'463240')
grad('table','cc8456 955035 4a2b33')
b(0,370,800,82,'@table')
for i in range(138):
    x=U(0,800); y=U(373,455)
    e(x,y,U(4,120),U(.1,.8),C([bark,gold]),U(.24,.48))
g(588,383)
e(-45,10,188,18,'3a2330',.56);e(0,1,121,20,'bc9382');e(0,-4,123,18,'fce0b6');e(0,-2,102,12,'b4836b')
l('70 -81C162 -106 141 -25 53 -19','ffebc4',14)
grad('cup','ffecc7 e9bb8a b57253')
p('-82 -96Q-77 -3 -39 -2Q4 5 42 -2Q77 -8 82 -96','@cup')
l('-78 -71Q2 -54 78 -71','743e3d',4);l('-77 -63Q2 -46 77 -63','fff1b7',2)
e(0,-97,82,16,'fff2cc');e(0,-95,75,12,'7c3e2a')
e(-16,-91,46,5,'c77a45');e(17,-93,9,7,'70261e');e(37,-96,8,6,'ab3f25')
for i in range(17):
    g(U(-14,15),U(-7,8),U(.87,1.22))
    p('-5 -100C-86 -165 86 -169 -12 -242C113 -177 -71 -163 -5 -100',white,.08);end()
end()
for x,y in [(402,387),(449,414),(368,427)]:
    e(x,y,38,13,'82432b');e(x,y-5,38,12,'d2904e')
    for i in range(18):e(x+U(-32,32),y+U(-10,2),U(.5,3),2,bark,.74)
for j in range(4):
    g(713+j*28,426,U(.76,1.3),U(-61,-20))
    l('0 0L0 -88','855837',3)
    for i in range(32):
        y=U(-83,0);line(0,y,C([-1,1])*U(6,22),y-25,C(['31413d','517053']),2)
    end()
for i in range(13):e(U(703,787),U(410,438),6,6,'@flame')
save()
