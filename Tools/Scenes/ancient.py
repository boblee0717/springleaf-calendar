"""十八景 · 青山有约。以矿物色、描金和层染画远行与习武。"""
from pathlib import Path
import random as R, math as M, json
dest = Path(__file__).resolve().parents[2]/'build/art/ancient'
dest.mkdir(exist_ok=True,parents=True)
catalog=[]
# sky, haze, distant hill, middle hill, near hill, ink, light, accent, sun
pal=[
"f9dfbc fff4dd e8c49e b58e78 6b6561 25343c ffe4ac ac3731 f76944",
"d6e7dc fff5d8 a5c4ba 629793 335e64 162f3b fce3ad b33224 f28d53",
"152942 686584 565479 3e4060 252c4c 101931 ffd89b d75136 fff2c4",
"2d3843 d27c48 b46443 934439 4e2f32 241d2b ffb763 bd3731 ffe5a2",
"e7edf5 ffffff b3c8d2 7c99aa 3f586b 192f42 fff7e8 c14138 f6a481",
"f9dcb0 ffefd1 e5b678 c87a42 994833 482936 ffe3a0 b13327 fff4ce",
"102b37 417d82 36636b 245160 173a4a 0d1f30 fce0a9 cb3c2f fff9da"]
rand=R.uniform
def add(s): scene.append(s)
def fmt(n):return f'{n:.1f}'
def pts(xy):return ' '.join(f'{x:.1f},{y:.1f}' for x,y in xy)
def path(d,c,a=1,s="none",w=1):add(f'<path d="{d}" fill="{c}" opacity="{a}" stroke="{s}" stroke-width="{w}"/>')
def poly(xy,c,a=1):path('M'+pts(xy)+'Z',c,a)
def line(d,c,w=1,a=1):path('M'+(d if isinstance(d,str) else pts(d)),'none',a,c,w)
def oval(x,y,rx,ry,c,a=1):add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{c}" opacity="{a}"/>')
def dot(x,y,r,c,a=1):oval(x,y,r,r,c,a)
def rect(x,y,w,h,c,a=1):add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}" opacity="{a}"/>')
def group(x=0,y=0,k=1,r=0,a=1):add(f'<g transform="translate({x:.1f},{y:.1f}) rotate({r:.1f}) scale({k})" opacity="{a}">')
def end(): add('</g>')
def grad(n,c1,c2):add(f'<linearGradient id="{n}" x2="0%" y2="100%"><stop stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
def start(p,title,tags,x,y,r,light=None):
 global scene,S,H,D,B,N,I,G,A,U
 R.seed(470+len(catalog))
 scene=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linejoin="round" stroke-linecap="round">']
 S,H,D,B,N,I,G,A,U=['#'+c for c in pal[p].split()]
 catalog.append(dict(title=title,tone='dark' if p in (2,3,6) else 'light',tags=tags))
 grad('sky',S,H);grad('hill',B,D);grad('water',H,B);grad('cliff',N,I);grad('red','#ed6d3c',A)
 add(f'<radialGradient id="halo"><stop stop-color="{U}" stop-opacity=".58"/><stop offset="1" stop-color="{U}" stop-opacity="0"/></radialGradient>')
 rect(0,0,1600,900,'url(#sky)')
 if p in (2,3,6):
  for _ in range(220):dot(rand(0,1600),rand(0,560),rand(.35,1.35),G,rand(.15,.6))
 dot(x,y,r*2.15,'url(#halo)');dot(x,y,r,U,.95)
 for _ in range(40):
  u,v=rand(930,1720),rand(60,600);w=rand(50,260)
  oval(u,v,min(w,u-800),rand(.6,5),H,rand(.13,.68))
 for _ in range(12):
  u,v=rand(40,970),rand(300,550)
  oval(u,v,rand(80,350),rand(1,6),H,.13)
def save():
 # flecks of mineral pigment
 for _ in range(1250):
  x,y=rand(0,1600),rand(0,900)
  oval(x,y,rand(.3,1.6),rand(.2,.9),R.choice([G,I]),rand(.03,.13))
 add('</svg>')
 (dest/f'{len(catalog)-1:02}.svg').write_text(''.join(scene))
def ridge(h,amp,c,a=1):
 phase=rand(0,17);v=0;xy=[]
 for x in range(-20,1630,10):
  v=.76*v+rand(-.06,.06)*amp
  y=h-amp*(.49+.23*M.sin(x/156+phase)+.16*M.sin(x/52-phase)+.1*M.sin(x/21))*min(1,.36+max(0,x-760)/550)+v
  xy.append((x,y))
 group(a=a)
 poly(xy+[(1650,950),(-50,950)],c)
 for i in range(0,len(xy)-1,2):
  x,y=xy[i];l=rand(15,140)
  poly([(x,y+1),xy[i+1],(x+rand(-95,5),y+l)],H,.075)
 line(xy,G,1.2,.42)
 end()
def hills(h=760,amp=250):
 ridge(h-62,amp,D,.72);ridge(h-8,amp*.84,'url(#hill)',.88);ridge(h+35,amp*.7,N,.85)
def mist(h):
 for _ in range(80):
  x=rand(-100,1700);y=h+rand(-36,36)
  oval(x,y,rand(50,360),rand(.5,5),H,rand(.1,.5))
def birds(x,y,k=1,count=6):
 for i in range(count):
  group(x+i*25*k,y+rand(-25,24)*k,k*rand(.38,1),rand(-20,20))
  path('M-22 -8Q-9 -8 0 0Q11 -12 23 -9Q10 -6 0 5Q-11 -5 -22 -8',I,.8);end()
def lake(y):
 rect(0,y,1600,900-y,'url(#water)')
 for _ in range(310):
  x,v=rand(0,1600),rand(y,901)
  oval(x,v,rand(4,112),rand(.3,1.7),R.choice([G,I,H]),rand(.09,.53))
def cliff(x,y,k=1):
 group(x,y,k)
 edge=[(-205,23),(-154,8),(-100,10),(-50,-5),(170,-5),(285,-38),(610,-70)]
 poly(edge+[(610,670),(30,670),(-30,295),(-26,216),(-95,185),(-112,118),(-177,84)],'url(#cliff)')
 for i in range(53):
  u=rand(-170,590);v=60-max(u,0)*.18
  poly([(u,v),(u+rand(7,62),v-22),(u+rand(0,48),v+rand(45,345))],R.choice([I,B,G]),rand(.06,.32))
 poly(edge+[(610,-18),(255,14),(142,29),(-70,40),(-180,55)],N)
 line(edge,G,3,.88);end()
def pine(x,y,k=1,c=None):
 c=c or I; group(x,y,k)
 path('M-17 0Q-35 -53 8 -106L14 -158L-25 -203L-18 -265L-10 -208L24 -164L23 -99Q-8 -49 9 0Z',c)
 line('-10 -3Q-20 -51 14 -104L18 -158L-18 -204',G,2,.36)
 for u,v in [(-140,-144),(110,-190),(-85,-223),(-25,-277),(50,-248),(158,-127)]:
  line([(8,v+70),(u*.43,v+29),(u,v)],c,7)
  for i in range(45):
   dx=rand(-65,65)
   oval(u+dx,v-25+dx*dx/155+rand(-9,16),rand(4,28),rand(3,9),c)
   if not i%3: oval(u+dx,v-33+dx*dx/155,rand(2,15),1.6,G,.4)
 end()
def roof(x,y,k=1):
 group(x,y,k)
 path('M-234 -43Q-165 5 -49 -78L0 -113L53 -75Q168 5 234 -43L204 1Q88 22 -204 1Z',I)
 path('M-205 -22Q-114 -20 0 -105Q110 -18 205 -22Q131 16 -205 -14Z',N)
 for i in range(-23,24):
  t=i/23;line([(t*40,-89+abs(t)*19),(t*194,1-14*t*t)],G,1.5,.35)
 line('-235 -45Q-216 -16 -190 -11Q0 10 190 -11Q216 -16 235 -45',G,4)
 for i in range(-18,19):dot(i*10,10-i*i*.038,2.7,G,.58)
 path('M-9 -100L0 -151L9 -100Z',I);dot(0,-130,5,G);end()
def hall(x,y,k=1):
 group(x,y,k)
 rect(-149,-140,298,140,A)
 for i in range(-3,4):
  rect(i*40-16,-106,32,85,I)
  rect(i*40-12,-97,24,53,G,.89)
  for j in [-6,0,6]:rect(i*40+j,-98,2,55,A)
  rect(i*40-12,-68,24,4,I)
 for i in range(-4,5):rect(i*39-5,-131,10,131,'#85372d')
 rect(-183,-20,366,21,I);rect(-183,-21,366,4,G);roof(0,-130);end()
def lantern(x,y,k=1):
 group(x,y,k)
 dot(0,0,86,'url(#halo)',.55)
 line('0 -75V68',I,2);rect(-5,30,10,39,A)
 oval(0,0,26,32,'url(#red)');oval(0,0,13,31,G,.46)
 for n in [-31,26]:rect(-14,n,28,6,I);rect(-12,n+2,24,2,G)
 end()
def flag(x,y,k=1):
 group(x,y,k);rect(-4,-325,8,326,I);dot(0,-327,8,G)
 path('M2 -312C110 -367 145 -240 316 -296Q276 -256 206 -261Q242 -233 281 -244C157 -182 115 -285 2 -204Z','url(#red)')
 path('M3 -220C95 -286 149 -184 260 -237C148 -201 95 -299 3 -235Z',G,.7)
 path('M0 -294C67 -322 110 -276 186 -257Q138 -258 81 -281Q48 -294 0 -280Z',G,.18)
 line('0 -308Q-70 -291 -97 -243T-204 -208',A,7);end()
def hero(x,y,k=1,pose=0):
 group(x,y,k)
 # facing left, grounded fighting stance or travelling robes
 if pose:
  path('M-33 -104L14 -109L-42 -69L-71 -10L-65 -5L-103 -3L-104 -10L-90 -14L-77 -86Z',I)
  path('M-14 -94L18 -105L63 -63L90 -11L112 -5L110 0L75 0L60 -21Z',I)
  path('M-18 -173L-55 -145L-108 -156L-111 -138L-51 -116L-14 -130Z',I)
  path('M-107 -154L-129 -146L-128 -164L-111 -167Z',I)
  path('M3 -161L41 -176L76 -221L89 -209L54 -153L10 -130Z',I)
  dot(84,-219,11,I)
 else:
  path('M-28 -61L35 -58L14 -10L34 -2L8 0L0 -32L-12 -10L-10 0L-44 0L-28 -12Z',I)
  path('M-16 -165L-33 -136L-54 -92L-23 -82Z',I)
 path('M-23 -173Q-39 -152 -18 -113L-50 -48Q-19 -58 6 -36L44 -73L89 -48Q23 -94 20 -152Q9 -177 -23 -173Z',I)
 path('M-12 -112Q-6 -67 -36 -54L8 -70L22 -52Q46 -64 70 -61L5 -120Z',N)
 path('M-8 -161Q-15 -144 7 -113L16 -125Z',B)
 path('M-19 -166L-33 -184L-28 -203L-4 -208L8 -190L-2 -167Z',I)
 dot(-3,-211,9,I)
 if not pose:path('M-64 -190L-12 -220L38 -190Q-9 -183 -64 -190Z',I);line('-61 -191L-12 -219L36 -191',G,1.6)
 path('M-26 -175L-21 -161C50 -200 81 -126 165 -163C65 -146 48 -222 -26 -175Z',A)
 path('M-14 -174C52 -190 67 -109 131 -135Q80 -132 46 -177Z',A)
 line('-21 -111L18 -121',A,8);end()
def leaves(x,y,rx,ry,c,n=75):
 for _ in range(n):
  group(x+rand(-rx,rx),y+rand(-ry,ry),rand(.25,1),rand(-100,110),rand(.52,1))
  path('M-15 0Q-4 -9 16 1Q0 7 -15 0',c);end()
def stairs(x,y,w,h):
 for i in range(29):
  t=i/28;u=(t*.38+t*t*.62)
  z=y+u*h;d=w*(1+u*2.4)
  rect(x-d,z,2*d,6+u*32,N)
  rect(x-d,z,2*d,2+u*6,D)
  line([(x-d,z),(x+d,z)],G,1,.72)
 for side in [-1,1]:
  line([(x+side*w,y),(x+side*w*3.5,y+h)],I,15)
  line([(x+side*w,y-6),(x+side*w*3.5,y+h-6)],G,3)
def grasses(x,y,rx,ry,n,c):
 for _ in range(n):
  u=x+rand(-rx,rx);v=y+rand(-ry,ry);l=rand(5,90)
  path(f'M{u:.1f} {v:.1f}q{-l*.15:.1f} {-l*.7:.1f} {-l*.6:.1f} {-l:.1f}q{l*.5:.1f} {l*.3:.1f} {l*.72:.1f} {l:.1f}',c,rand(.4,.9))
def horse(x,y,k=1,c=None):
 group(x,y,k);c=c or I
 # extended gallop
 path('M-61 -99L-92 -58L-165 -69L-202 -39L-197 -29L-175 -44L-106 -34Q-73 -28 -46 -65Z',N)
 path('M48 -99L76 -51L57 -27L111 -9L116 -19L80 -34L122 -70L106 -105Z',N)
 path('M-140 -156Q-84 -212 1 -155Q-19 -157 -51 -148Q-9 -139 8 -120Q-43 -144 -88 -102Z',c)
 path('M123 -133Q178 -170 193 -129Q220 -78 280 -110Q249 -77 220 -86Q243 -69 278 -79Q220 -48 185 -96Q160 -139 127 -104Z',c)
 path('M-178 -108L-148 -151L-155 -179L-132 -164L-124 -182L-117 -162Q-81 -179 -50 -129C-19 -98 40 -134 92 -139Q156 -142 135 -77L150 -39L221 -12L223 -2L199 -1L135 -22L84 -71Q45 -47 -10 -55L-62 -31L-166 -6L-191 -11L-158 -22L-85 -52L-64 -91L-94 -136L-114 -118L-134 -117L-163 -92Z',c)
 path('M-54 -128Q-33 -110 -11 -100L68 -124L50 -68Q14 -65 -29 -84Z',A)
 line('-39 -114L-21 -91L44 -79L61 -121',G,3)
 for i in range(7):line([(-17+i*10,-83+i*2),(-14+i*10,-74+i*2)],G,2)
 line('-168 -121L-149 -105Q-70 -82 -34 -152M-147 -147L-130 -117',G,2)
 dot(-137,-138,2.5,G);line('66 -129Q113 -148 124 -120',G,3,.6)
 path('M-78 -228L-65 -243L-42 -236L-40 -221L-52 -199L-18 -183L17 -125L-18 -112L-52 -94L-39 -72L-15 -61L-44 -60L-81 -103L-42 -133L-61 -177L-90 -149L-115 -153L-82 -181L-66 -213Z',I)
 dot(-45,-244,8,I)
 path('M-66 -206Q-43 -223 -10 -208C60 -192 59 -218 125 -193Q95 -201 57 -185C9 -160 -2 -198 -44 -188Z',A)
 line('-57 -210Q-4 -184 39 -203T126 -210',G,2,.76);end()
def pagoda(x,y,k):
 group(x,y,k)
 for j in range(7):
  group(0,-j*80,1-j*.07)
  rect(-80,-125,160,125,A);rect(-79,-115,158,85,I)
  for z in range(-3,4):
   rect(z*22-7,-93,14,39,G);rect(z*22,-93,2,39,A)
  for z in range(-5,6):rect(z*22-2,-51,4,29,G)
  rect(-115,-48,230,3,A);roof(0,-112,.68);end()
 rect(-3,-648,6,109,I)
 for i in range(7):oval(0,-629+i*9,i+6,4,G)
 dot(0,-654,7,G);end()
def arch(x,y,k=1):
 group(x,y,k)
 for u in [-208,-130,130,208]:
  rect(u-13,-264,26,264,'url(#red)')
  rect(u-12,-255,4,251,G,.55)
  for v in [-243,-215,-58,-23]:rect(u-16,v,32,7,G)
  rect(u-20,-29,40,29,I)
 rect(-254,-266,508,58,A);rect(-238,-256,476,38,N)
 for i in range(-13,14):dot(i*17,-236,4,G)
 rect(-153,-206,306,12,I);roof(-201,-237,.51);roof(201,-237,.51);roof(0,-269,.86)
 for u in [-166,166]:lantern(u,-164,.78)
 end()
# 01
start(1,'云阶入山门','山门 晨练 霍元甲 初心 山寺',1168,314,210)
hills(761,332);mist(657);ridge(819,180,N);pine(1547,607,1.29,N);pine(924,660,.66,N)
cliff(1092,596,1.22);stairs(1194,607,127,300);arch(1194,605,1.08)
hero(1164,728,.45);pine(1602,811,1.33);birds(882,340,.87)
grasses(394,876,506,51,370,I);leaves(1368,480,275,370,A,49);save()
# 02
start(3,'披风过千嶂','悬崖 夕照 豪情 龙拳 江湖',1240,351,258)
hills(792,333);mist(648);ridge(898,220,I)
cliff(1307,577,1.27);flag(1456,599,.91);hero(1174,594,1.32)
birds(844,448,1.04,8);leaves(1273,572,362,306,G,97);pine(1625,654,.9)
save()
# 03
start(0,'长城秋望','长城 中国风 山河 万里 边塞',1118,279,107)
hills(752,315);mist(641);birds(881,398)
def wall(seq):
 for ((x,y,w),(u,v,z)) in zip(seq,seq[1:]):
  poly([(x-w,y),(u-z,v),(u+z,v),(x+w,y)],D)
  poly([(x+w,y),(u+z,v),(u+z,v+z*.89),(x+w,y+w*.89)],N)
  n=max(4,int(M.hypot(x-u,y-v)/(3+.15*w)))
  for side in [-1,1]:
   line([(x+side*w,y),(u+side*z,v)],I,3)
   for h in range(n):
    f=h/n;a=w+(z-w)*f;b=x+(u-x)*f+side*a;d=y+(v-y)*f
    rect(b-a*.06,d-.14*a,.14*a,.2*a,N)
    rect(b-a*.06,d-.14*a,.14*a,.04*a,G)
def tower(x,y,k):
 group(x,y,k)
 poly([(-86,0),(-63,-139),(58,-139),(86,0)],N)
 poly([(58,-139),(103,-151),(135,-14),(86,0)],I)
 for v in range(16):
  line([(-80+v*1.2,-v*8),(82-v*1.3,-v*8)],D,1,.43)
 for u in [-45,-16,16,45]:
  rect(u-7,-106,14,36,I);dot(u,-106,7,I)
 rect(-75,-138,150,10,D)
 for u in range(-72,85,22):rect(u-9,-154,17,24,N)
 roof(10,-147,.44);flag(52,-148,.37);end()
poly([(0,731),(430,626),(631,667),(829,573),(957,617),(1215,453),(1310,709),(1310,940),(0,940)],"url(#hill)")
for u,v in [(403,652),(649,695),(797,607),(931,635),(1070,612)]:
 pine(u,v,.14,B)
wall([(0,731,4),(430,626,11),(631,667,12),(829,573,18),(957,617,27),(1215,453,56)])
tower(823,597,.32);ridge(885,214,B);cliff(1332,494,.92)
wall([(1215,467,53),(1505,598,66),(1330,686,102),(893,798,144),(1139,973,203)])
tower(1213,500,1.15);pine(1590,879,1.18);pine(765,914,.72);leaves(1208,573,414,290,A,93)
save()
# 04
start(5,'赤骥逐日','奔跑 草原 骏马 将军 英雄 追逐',1211,397,235)
hills(754,170);ridge(846,180,B);ridge(890,119,N)
for i in range(88):
 x=rand(1090,1690);y=rand(590,797)
 oval(x,y,rand(5,129),rand(.5,6),G,rand(.22,.67))
horse(594,719,.47,N);horse(760,747,.65,N);horse(1169,749,1.68)
grasses(800,910,824,62,780,I);leaves(1198,713,521,119,G,150);birds(881,314,.9)
save()
# 05
start(1,'翠竹听拳','竹林 拳法 霍元甲 双截棍 练习',1155,389,159)
hills(784,205)
def bamboo(x,y,k,c,r):
 group(x,y,k,r)
 for j in range(7):
  v=-j*164
  path(f'M-13 {v}q6 -70 0 -158h26q-5 85 0 158Z',c)
  rect(-14,v-161,28,5,c);rect(-13,v-158,26,3,G,.4)
  line([(6,v-2),(7,v-153)],G,2,.4)
  if j in (2,4,5,6):
   sg=R.choice([-1,1])
   group(0,v,f'{sg} 1')
   line('0 0Q55 -76 169 -86',c,4)
   for a in range(14):
    u=a*11
    group(u,-u*.87+u*u*.002,R.uniform(.56,1.2),rand(-78,84))
    path('M0 0Q52 -24 89 5Q46 -6 0 0Z',c);end()
   end()
 end()
for j in range(13):bamboo(rand(939,1700),729,rand(.6,1),D,rand(-7,10))
for x,r in [(887,8),(1007,9),(1361,2),(1535,-5),(1584,-5)]:bamboo(x,770,1,N,r)
ridge(866,161,'url(#cliff)');oval(1179,759,223,15,I,.45);hero(1175,765,1.54,1)
bamboo(1474,950,1.53,I,9);leaves(1160,467,380,340,N,83);grasses(761,941,850,70,415,I)
save()
# 06
start(2,'灯下演武','拳法 武馆 同门 练武 夜色 霍元甲',1235,219,114)
hills(768,222);ridge(785,145,I)
hall(1269,653,1.69);hall(774,674,.76)
rect(0,663,1600,238,'url(#cliff)')
for i in range(-10,8):line([(1200+i*109,664),(1200+i*218,914)],B,2,.65)
for v in [669,689,722,768,832,899]:line([(0,v),(1600,v)],B,2,.65)
for i in range(8):
 u=735+i*118
 lantern(u,500+33*M.sin(i*.8),.83)
 oval(u,722,39,5,G,.16)
for u in [608,747,886,1025,1164,1303,1442]:hero(u,710,.48,1)
for u in [702,966,1230,1494]:
 oval(u,823,104,11,I,.89);hero(u,821,.98,1)
pine(1644,759,1.39);leaves(1372,713,371,179,A,48);save()
# 07
start(6,'一叶渡江湖','江湖 船 明月 渔火 烟花易冷 漂泊',1158,299,184)
hills(740,342);mist(623);lake(637)
for i in range(68):oval(rand(1102,1218),rand(639,891),rand(8,85),rand(.8,2.7),G,rand(.18,.58))
pine(1577,641,.94);cliff(1606,620,.42)
path('M854 687Q1000 727 1277 703Q1374 697 1495 659Q1466 711 1366 737Q1154 761 965 738Z',I)
line('855 688Q1169 765 1494 659',G,3)
path('M1135 711Q1153 565 1269 581L1352 605L1360 691Z',N)
for i in range(18):
 line(f'{1145+i*10} {710-i}q0 -112 {98-i*6} {-124+i}',G,2,.43)
line('927 828L1108 433',I,7);hero(1058,709,.95)
line('1092 699V548L1143 533',I,5);lantern(1137,572,.57)
for i in range(54):oval(rand(975,1371),rand(752,844),rand(10,97),1.6,I,.47)
birds(880,414,.81);grasses(1491,902,188,65,149,I);save()
# 08
start(2,'塔影摇星河','古塔 祈愿 月夜 烟花易冷 相思',1296,219,152)
hills(769,260);mist(655);lake(684)
cliff(1271,647,.73);pagoda(1176,652,.91)
pine(1460,701,1.17);pine(1604,721,1.74);pine(1124,658,.46)
for i in range(65):
 x=rand(816,1606);y=rand(55,607);k=rand(.12,.33)
 dot(x,y,42*k,'url(#halo)');rect(x-10*k,y-16*k,20*k,31*k,G,.86)
for i in range(49):oval(rand(962,1083),rand(704,878),rand(6,69),rand(.5,2),G,.52)
ridge(955,121,I);save()
# 09
start(3,'金鼓震山河','鼓声 时间 英雄 将军 国术 豪迈',1124,321,197)
hills(769,300);ridge(806,187,I)
for u in range(260,1670,133):flag(u,792,.37)
rect(0,770,1600,140,'url(#cliff)')
for i in range(16):line([(1200+i*55-644,770),(1200+i*164-1804,900)],I,2)
def drum(x,y,k):
 group(x,y,k)
 for s in [-1,1]:
  line([(s*120,48),(-s*131,266)],I,31)
  line([(s*124,45),(-s*120,250)],A,5)
  rect(s*135-30,254,60,18,I)
 rect(-157,149,347,16,I)
 path('M0 -166Q91 -195 168 -155Q292 -46 190 121Q112 190 -4 166Z','url(#red)')
 oval(101,-1,127,168,I,.37)
 for i in [75,101,122]:line(f'{i} -170Q{i+175} 3 {i+5} 166',G,5,.73)
 oval(-6,0,138,173,A);oval(-6,0,127,163,I)
 oval(-6,0,117,154,G)
 oval(-6,0,107,145,'#cc7245');oval(-6,0,104,141,'#ffe5a2')
 for i in range(44):
  t=i/22*M.pi
  dot(-6+122*M.cos(t),158*M.sin(t),3.4,G)
 for i in range(9):
  group(-6,0,1,i*40)
  path('M0 -71Q-45 -28 0 -12Q-26 -28 0 -71',A,.54);end()
 dot(-6,0,14,A);end()
drum(717,710,.35);drum(854,700,.39);drum(1332,464,1.28)
group(1020,782,'-1.12 1.12');hero(0,0,1,1)
for x,y in [(-117,-158),(84,-216)]:
 line([(x,y),(x-70,y-93)],G,8);dot(x-70,y-93,12,A)
 path(f'M{x-70} {y-94}q9 -50 -63 -34q59 2 54 41Z',A)
end();leaves(1206,584,388,334,G,126);save()
# 10
start(2,'丹凤朝阳','凤凰 中国风 火焰 蜕变 飞翔',1236,274,207)
hills(816,310);mist(708);ridge(896,196,I)
def plume(x,y,k,r,c):
 group(x,y,k,r)
 path('M0 0C-32 -65 -23 -176 0 -241Q-3 -174 17 -115Q32 -47 0 0',c)
 path('M-3 -8Q-21 -136 -1 -235Q-12 -130 -3 -8',G,.87)
 for j in range(5):
  v=-57-j*20
  line([(-10,v),(8,v-24)],G,1,.65)
 end()
for j in range(14):
 f=j/13
 x=1192+j*11
 d=f'{x} 388C{1160+j*21} {632-j*17} {1030+j*57} {479+j*29} {798+j*53} {825-j*8}'
 line(d,['#be3e30','#f08b33','#eb5631'][j%3],23*(1-.4*f));line(d,G,2.4)
 group(798+j*53,825-j*8,.75,48-j*4)
 path('M0 12Q-54 -17 -2 -94Q39 -51 0 12',A);oval(-3,-32,11,26,G);oval(-3,-30,6,15,N);end()
for s in [-1,1]:
 group(1221,358,f'{s} 1')
 for i in range(21):
  plume(47+i*6,26-i*3,1.12-i*.021,26+i*3.8,['#b33332','#d8452b','#ff9f3b','#ed6e28'][i%4])
 for i in range(15):plume(19+i*3,13+i*3,.76-i*.023,38+i*5,['#e45524','#ffae48'][i%2])
 end()
path('M1340 474C1219 435 1125 418 1184 287Q1192 229 1127 257L1084 264L1122 227Q1189 177 1224 250C1190 324 1337 303 1340 474','url(#red)')
path('M1125 237Q1181 209 1198 257Q1145 383 1272 423Q1163 402 1186 281Q1198 237 1125 237',G)
for i in range(4):line(f'1166 221Q1210 {210-i*20} {1253+i*17} {175-i*25}',A,5)
dot(1145,226,6,I);dot(1144,225,2,G);leaves(1241,460,361,378,G,130);save()
# 11
start(6,'青龙出海','龙拳 龙 中国风 山海 腾飞',1097,253,145)
hills(841,289)
def dragon_head(x,y,k,r):
 group(x,y,k,r)
 for i in range(12):
  group(rand(-21,71),rand(-49,18),rand(.53,.93),rand(32,127))
  path('M0 -155C-43 -72 49 -57 0 0C74 -54 -16 -103 0 -155',R.choice([A,'#db6b30',G]));end()
 for h in [0,46]:
  line([(h-39,-40),(h-8,-89),(h+45,-114),(h+67,-154)],G,7)
  line([(h,-96),(h+2,-143),(h+19,-158)],G,5)
  line([(h+40,-118),(h+87,-114)],G,5)
 path('M-69 -64Q38 -99 66 -10L32 67L-87 83L-117 45L-160 33L-160 7L-102 2Z',N,1,G,4)
 path('M-93 8L-72 -47L40 -64L-13 -46L-41 14L-77 28Z',B)
 path('M-98 -51Q-52 -27 24 -53Q-45 5 -98 -51',G)
 dot(-58,-29,9,I);dot(-61,-32,3,G)
 oval(-144,14,8,5,I);line('-155 28Q-136 41 -79 32L-35 22',G,3)
 for j in (0,1):
  line(f'-135 17C-287 {-93+j*187} -282 {130+j*34} -68 {99+j*21}T101 {145+j*16}',G,2.2)
 path('M-111 55Q-71 140 36 86Q-13 140 -57 128Q9 142 51 113Q-94 187 -111 55',A);end()
d='1530 860C1781 519 1008 786 1104 529C1165 383 1524 587 1483 337C1462 181 1188 101 1112 286'
for c,w in [(G,122),(I,116),('#247376',96),(N,76)]:line(d,c,w)
def curve4(a,b,c,d,t):return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
for ctrl in [[(1530,860),(1781,519),(1008,786),(1104,529)],[(1104,529),(1165,383),(1524,587),(1483,337)],[(1483,337),(1462,181),(1188,101),(1112,286)]]:
 for i in range(22):
  p,q=zip(*ctrl);t=i/22
  x=curve4(*p,t);y=curve4(*q,t);r=M.degrees(M.atan2(curve4(*q,t+.001)-y,curve4(*p,t+.001)-x))
  group(x,y,1,r)
  for v in range(-36,37,18):
   line(f'0 {v-9}q-21 9 0 18',G,1.5,.71)
  path('M-14 55L-33 82L19 55Z',A);end()
dragon_head(1139,309,1.05,-22)
def wave(x,y,k,c):
 group(x,y,k)
 path('M-236 55Q-86 17 -46 -69Q24 -185 111 -80Q61 -105 35 -67Q-19 3 138 16L198 248H-238Z',c)
 for j in range(7):line(f'{-202+j*15} {56+j*7}Q{-75+j*9} {30+j*4} {-46+j*9} {-66+j*3}Q25 {-166+j*12} 102 -86',G,1.6,.67)
 for j in range(30):dot(rand(-38,116),rand(-134,-76),rand(1,5),G,.8)
 end()
for j in range(8):wave(35+j*229,rand(794,886),rand(.7,1.4),N if j%2 else I)
save()
# 12
start(0,'古寺暮钟','古钟 禅意 寺院 宁静 雪',1360,252,158)
hills(781,293);mist(659);ridge(902,244,B);cliff(844,670,.41);pagoda(816,677,.34)
pine(1516,748,1.3);pine(913,771,.61);cliff(1187,695,1.24)
group(1248,280,1.18)
for u in [-231,231]:
 rect(u-15,-73,30,468,A);rect(u-17,324,34,74,I);rect(u-12,-69,5,367,G,.43)
rect(-278,-84,556,37,I)
roof(0,-92,1.55)
line('0 -49V0',I,12)
dot(0,16,36,I);dot(0,16,19,G)
path('M-174 310Q-117 259 -117 96Q-111 23 0 24Q111 23 117 96Q117 259 174 310Q0 367 -174 310','url(#cliff)')
for v,w in [(83,110),(104,115),(185,118),(212,123),(285,147),(301,157)]:
 line(f'{-w} {v}q{w} 35 {2*w} 0',G,3,.83)
for i in range(7):
 for j in range(3):
  u=-92+i*31;v=130+j*23-u*u*.001
  dot(u,v,6,B);dot(u-2,v-2,3,G)
for i in range(-4,5):
 u=i*31;v=257-u*u*.001
 path(f'M{u} {v}q-29 -31 0 -16q29 -15 0 16q27 31 0 18q-28 13 0 -18',G,.79)
line('90 -52L218 216L294 -62',I,3);rect(127,209,231,38,A)
for x in [135,162,285,335]:rect(x,206,8,44,G)
end();birds(915,393,.67);leaves(1231,555,413,322,A,84);save()
# 13
start(4,'烟雨过虹桥','石桥 伞 江南 雨 相遇 青花瓷',1048,358,95)
hills(700,251);mist(589);lake(628)
for i in range(25):hall(158+i*60,636,rand(.12,.32))
path('M523 685Q1204 205 1778 697L1600 800L1512 790Q1185 282 875 729L523 754Z',N)
line('528 675Q1204 195 1778 687',I,21)
line('528 666Q1204 186 1778 678',G,7)
for j in range(46):
 t=j/45;u=523*(1-t)**2+2*1204*t*(1-t)+1778*t*t;v=663*(1-t)**2+2*183*t*(1-t)+675*t*t
 rect(u-4,v-43,8,48,I);dot(u,v-45,6,I)
line('523 620Q1204 140 1778 632',I,6)
for i in range(4):line(f'{876-i*15} 734Q1185 {282-i*35} {1512+i*15} 787',G,3,.57)
group(1216,423,1.07)
path('M-38 1Q-23 -42 -25 -70Q-13 -118 10 -92Q21 -37 55 -6L-3 -8Z',A);dot(-12,-99,15,I);dot(-2,-113,7,I)
line('-34 -58L-34 -149',I,4)
path('M-135 -98Q-72 -149 -37 -145Q27 -154 72 -126Z','url(#red)')
for u in range(-131,79,23):line([(-34,-145),(u,-116-u*.135)],G,1,.66)
end();pine(1583,543,1.35);path("M-10 701Q341 674 588 661L677 680L766 710Q773 783 119 796H-10Z",N);pine(488,697,.48);pine(303,709,.27)
for j in range(509):
 x=rand(0,1630);y=rand(0,907);line([(x,y),(x-7,y+28)],H,1.4,.41)
grasses(1445,908,208,58,156,I);save()
# 14
start(1,'飞瀑鸣鹤','瀑布 山林 仙鹤 自由 江湖',1105,247,153)
hills(820,368);mist(610)
def crag(x,y,k):
 group(x,y,k)
 path('M-232 740L-174 285L-113 225L-103 67L-51 48L-33 3L37 0L92 67L114 213L147 244L183 361L228 721Z','url(#cliff)')
 for _ in range(36):
  u=rand(-93,90);v=rand(5,182)+abs(u)
  poly([(u,v),(u+rand(9,30),v+16),(u+rand(-49,32),v+rand(60,463))],R.choice([B,G,I]),rand(.05,.26))
 pine(18,23,.51);end()
crag(1512,163,1.53);crag(1337,238,1.03);crag(995,591,.7)
path('M1298 259Q1243 255 1234 351Q1196 620 1087 809L1368 805Q1290 704 1322 272Z',H,.78)
for i in range(70):
 x=rand(1231,1325)
 line(f'{x+25} 261C{x-22} 340 {x+8} 610 {x+rand(-138,41)} 816',H,rand(.4,5),rand(.18,.8))
lake(795)
for i in range(111):
 x=rand(1067,1398);y=rand(742,810)
 oval(x,y,rand(8,52),rand(8,33),H,rand(.17,.65))
cliff(1559,721,.84);pine(1520,714,1.08)
def crane(x,y,k,r):
 group(x,y,k,r)
 for i in range(9):
  group(0,0,1,i*5-23)
  path('M-6 4Q-52 -82 -38 -181Q-29 -109 28 -45L25 8Z',I)
  path('M-8 4Q-41 -58 -23 -121Q-17 -88 33 -47L43 1Z',H)
  end()
 line('60 0L195 15M60 -6L202 -4',I,4)
 path('M-37 0Q7 -43 81 -5Q9 27 -37 0',H)
 path('M-8 -5Q80 -5 132 108Q98 90 47 92Z',H)
 for i in range(6):
  path(f'M{16+i*9} {46+i*3}q26 8 {52+i*4} 64L{35+i*10} {91+i*2}Z',I)
 line('-17 -4Q-93 -1 -152 -33',I,12);line('-9 -6Q-62 -4 -99 -18',H,12)
 oval(-155,-33,20,12,I);oval(-155,-41,11,6,A);dot(-163,-33,2,H)
 path('M-170 -38L-231 -48L-169 -29Z',I);end()
crane(1249,433,.45,6);crane(1109,282,.93,11);birds(887,482,.84)
save()
# 15
start(0,'放纸鸢上九霄','纸鸢 风筝 扶摇 童年 远方',1348,405,132)
hills(822,237)
path('M-30 727Q425 637 707 713T1683 639V931H-30Z',B)
path('M-20 829C405 1023 959 538 1607 715V925H-20Z',N)
path('M812 925Q1343 772 1623 794V921H812Z',I)
for _ in range(240):
 x=rand(390,1640);y=rand(768,942)
 oval(x,y,rand(3,18),rand(.8,3),G,rand(.14,.69))
grasses(1130,903,551,44,357,I);hero(1009,708,.49,1)
line('1050 603Q1267 500 1232 275',I,2)
group(1232,275,1.07,17)
for s in [-1,1]:
 group(0,0,f'{s} 1')
 path('M0 8Q103 -184 287 -124Q230 -95 187 -35Q135 22 0 22Z',I)
 path('M21 -7Q128 -159 256 -122L185 -77L136 -18Z',A)
 for j in range(8):
  u=35+j*19;v=-23-j*9
  path(f'M{u} {v}l39 -27l-20 30Z',G)
 path('M0 -4Q26 83 129 144Q35 117 0 71',I)
 path('M5 27Q31 84 88 118Q37 99 9 69',A)
 line('125 143Q115 231 194 243T207 395',A,8)
 line('125 143Q90 237 158 271T180 415',G,5)
 end()
oval(0,-1,33,78,I);oval(0,18,20,47,G);dot(0,-62,30,I)
for u in [-12,12]:dot(u,-64,9,G);dot(u,-64,5,I)
path('M-10 -84L0 -116L10 -84Z',A);end()
birds(903,470,.9);leaves(1313,647,461,187,A,57);save()
# 16
start(4,'踏雪寻梅','梅花 冬天 雪 武侠 独行 发如雪',1078,255,105)
hills(738,248);ridge(791,217,N);mist(617)
hall(1386,657,1.38)
path('M-20 686Q650 570 1050 684Q1295 709 1627 601V930H-20Z','url(#sky)')
path('M-10 875Q414 731 725 798C1021 852 1245 682 1635 747V905H-10Z',H)
hero(978,749,.76)
for i in range(12):oval(952-i*26,763+i*12+i%2*8,13,5,B,.38)
def plum(x,y,k):
 group(x,y,k)
 path('M322 700Q131 546 159 350L74 250L-22 224L-208 57L-52 168L78 217L125 103L83 -44L154 102L101 240L214 326Q183 460 392 598Z',I)
 def twig(x,y,r,l,d):
  u,v=x+M.cos(r)*l,y+M.sin(r)*l
  line([(x,y),(u,v)],I,d*2.2)
  line([(x,y-4),(u,v-3)],H,d*.7)
  if d>1:
   for s in [-1,1]:twig(u,v,r+s*rand(.14,.72),l*rand(.59,.88),d-1)
  else:
   for _ in range(5):
    p,q=u+rand(-15,15),v+rand(-16,16);scale=rand(.42,1.16)
    for i in range(5):
     dot(p+M.cos(i*1.257)*6*scale,q+M.sin(i*1.257)*6*scale,5*scale,R.choice([A,'#ce4744','#f3796e']))
    dot(p,q,2.5*scale,G)
 for p,q,r,l in [(-17,206,-2.81,88),(-131,117,-2.03,78),(132,118,-2.06,89),(169,365,-.93,96),(80,236,-1.48,64)]:
  twig(p,q,r,l,5)
 end()
plum(1312,58,1.1)
for _ in range(408):dot(rand(0,1600),rand(0,900),rand(.88,4),H,rand(.36,.95))
leaves(1289,529,340,366,A,50);save()
# 17
start(5,'大漠归关','大漠 丝路 沙丘 边关 远行 归来',1229,296,218)
ridge(748,219,D)
path('M-20 711Q669 544 1178 689L1626 593V912H-20Z',B)
path('M-20 683C560 771 897 516 1630 569V905H-20Z',D)
path('M748 642L778 474L1660 375V666Z',B)
for i in range(29):
 u=779+i*31;v=462-i*3.5
 rect(u,v,21,32,B);rect(u,v,18,5,G)
for u,v,k in [(900,447,.86),(1184,429,1.72),(1494,396,1.1)]:
 group(u,v,k)
 path('M-100 42L-77 -78H77L103 22Z',N)
 for i in range(-2,3):rect(i*29-5,-59,10,31,I)
 hall(0,-73,.58);flag(71,-128,.33);end()
path('M1118 593V523A64 64 0 0 1 1246 523V593Z',I)
path('M-40 853Q553 559 1644 553V922H-40Z',D)
path('M-31 689Q673 675 1235 942H-31Z',B)
path('M308 940Q1117 608 1639 670V922Z',N)
for i in range(115):
 x=rand(33,1600);y=rand(788,939)
 oval(x,y,rand(4,99),rand(.4,2),G,.24)
def camel(x,y,k):
 group(x,y,k)
 path('M-40 -62L-19 -15L-23 -4H-8L-15 -52L40 -49L18 -13L12 -6H28L64 -47L54 -76Z',I,.83)
 path('M-119 -98L-89 -110Q-62 -158 -64 -82Q-49 -37 -33 -92Q-7 -166 12 -104Q42 -147 60 -95L79 -80L73 -32L89 -6L71 -1L59 -25L46 -55L4 -48L-32 -6L-51 -6L-27 -43L-25 -58Q-79 -34 -84 -87L-115 -88Z',I)
 path('M-24 -90Q1 -78 53 -103L42 -60H-11Z',A)
 line('-17 -81Q9 -69 48 -88',G,4);rect(-3,-130,27,31,I);end()
for i in range(6):
 u=866+i*135;v=823-i*20;k=.48+i*.084
 oval(u+34,v,79,5,I,.36)
 camel(u,v,k)
 if i:line([(u-119*k,v-95*k),(u-135+60*(k-.084),v+20-80*(k-.084))],I,1.8)
line('741 807L811 778',I,1.7);hero(741,852,.49);birds(919,294,.73);save()
# 18
start(6,'百舸争流','龙舟 江面 鼓点 端午 竞渡 伙伴',1237,234,156)
hills(728,257);mist(599)
for i in range(13):hall(657+i*86,620,rand(.22,.4))
lake(621)
def boat(x,y,k):
 group(x,y,k)
 for i in range(8):
  group(84+i*72,-89,1,-17)
  path('M-27 42L-35 -28L-11 -51L18 -40L35 41Z',A);dot(-8,-62,19,I)
  line('-24 -65L5 -73L69 -62',G,5)
  line('-8 -29L-57 -8L-76 -17',I,13);end()
 path('M-89 -178Q157 -5 687 -116L758 -192L706 -45Q455 42 13 -18Z',A)
 path('M-50 -112Q167 -4 711 -93L690 -58Q199 38 7 -42Z',I)
 line('-53 -136Q180 -24 684 -106L746 -170',G,5)
 for j in range(18):dot(4+j*39,-58+32*M.sin(j*.19),7,G)
 for i in range(8):
  u=21+i*72;line([(u,-124),(u+68,55)],G,6);line([(u+47,0),(u+68,55)],B,15)
 flag(643,-85,.69)
 dragon_head(-60,-151,.72,9)
 for i in range(79):
  u=rand(-36,748);v=rand(-11,48)
  oval(u,v,rand(1,38),rand(.7,3),G,rand(.26,.87))
 end()
boat(308,665,.31);boat(575,712,.45);boat(967,787,.93)
for i in range(166):
 x=rand(709,1585);y=rand(780,859)
 dot(x,y,rand(.51,3.7),H,.84)
wave(1477,935,1.16,I);wave(131,976,.93,N);save()
assert len(catalog)==18 and len(set(s['title'] for s in catalog))==18
(dest/'index.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
