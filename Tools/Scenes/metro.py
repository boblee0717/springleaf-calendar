"""Small hours in an imaginary city. Run from the project root."""
from pathlib import Path
import json, random, math
out=Path('build/art/metro')
out.mkdir(parents=True,exist_ok=True)
U=random.uniform
Q=random.choice
dawn=['#ffe8aa','#ffbd65','#ffd494','#c2744b','#91b2c6']
ink='#0b1425'
blue='#293850'
gold='#ffd785'
cream='#fff2bb'
rust='#a85039'
red='#d96843'
jade='#397878'
index=[]
def a(s): lines.append(s)
def begin(t): a('<g transform="'+t+'">')
def end():a('</g>')
def stroke(s,w):return f' stroke="{s}" stroke-width="{w}"' if s else ''
def r(x,y,w,h,c,o=1,b=0,s=None,t=1):
 a(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{b}" fill="{c}" fill-opacity="{o:.3f}" stroke-opacity="{o:.3f}"{stroke(s,t)}/>')
def e(x,y,h,v,c,o=1,s=None,w=1):a(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{h:.2f}" ry="{v:.2f}" fill="{c}" fill-opacity="{o:.3f}" stroke-opacity="{o:.3f}"{stroke(s,w)}/>')
def p(d,c,s=None,w=1,o=1):a(f'<path d="M{d}" fill="{c}" fill-opacity="{o:.3f}" stroke-opacity="{o:.3f}"{stroke(s,w)}/>')
def l(d,c,w=1,o=1):p(d,'none',c,w,o)
def line(x,y,u,v,c,w=1,o=1):l(f'{x:.1f} {y:.1f}L{u:.1f} {v:.1f}',c,w,o)
def grad(k,cols,rad=False,h=False):
 mode='radialGradient' if rad else 'linearGradient'
 ext='' if rad or h else ' x2="0" y2="1"'
 a(f'<defs><{mode} id="{k}"{ext}>')
 for i,c in enumerate(cols):
  col,op=c if isinstance(c,tuple) else (c,1)
  a(f'<stop offset="{i/(len(cols)-1):.3f}" stop-color="{col}" stop-opacity="{op}"/>')
 a(f'</{mode}></defs>')
 return f'url(#{k})'
def glow(x,y,z,k='warm',o=1,sy=None):e(x,y,z,sy or z,'url(#'+k+')',o)
def light(x,y,z=4,sz=60):
 glow(x,y,sz);e(x,y,z,z,cream)
def start(name,tags,colors,moon=None):
 global lines,wall,lit,wood,metal,ground,glass
 lines=[]
 random.seed(748+len(index))
 index.append(dict(title=name,tone='dark',tags=tags))
 a('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round">')
 sky=grad('sky',colors)
 grad('warm',[('#fff5ab',.94),('#ffae47',.5),('#ff8720',.18),('#ff7b24',.055),('#ff884f',0)],True)
 grad('fog',[('#ffc5a0',.54),('#ec8a70',.22),('#c67582',0)],True)
 grad('night',[(ink,0),(ink,.1),('#000313',.5)],True)
 wall=grad('wall',['#131c2d','#433041','#986044','#382633'])
 lit=grad('lit',['#a34933','#ffae4b','#ffe297','#ed8c37'])
 wood=grad('wood',['#ac5c3e','#5b2d28','#281d25'])
 metal=grad('metal',['#293951','#527187','#1e3146',ink],h=True)
 ground=grad('ground',['#60404b','#243049','#111e31','#091625'])
 glass=grad('glass',['#182238','#2b4057','#607382','#293852'])
 r(0,0,1600,900,sky)
 for i in range(240):
  x=U(0,1600);y=U(0,540);z=U(.2,1.7)
  e(x,y,z,z,'#fff5d1',U(.09,.53))
 for i in range(70):
  x=U(-100,1700);y=U(400,628)
  e(x,y,U(40,360),U(1,10),Q([ink,'#e49d93']),U(.015,.042))
 glow(1230,540,760,'fog',.78,470)
 if moon:
  x,y,z=moon;glow(x,y,z*6,'warm',.46);e(x,y,z,z,cream,.94)
def city(y=690,h=1):
 for j in range(3):
  x=-10
  while x<1600:
   w=int(U(19,58)*(j+1)*.79)
   v=int(y-U(118-33*j,188-42*j)*h-(80 if x>865 and U(0,1)<.3 else 0))
   if x<840:v=max(v,558+j*28)
   c=['#564459','#303449','#172437'][j]
   r(x,v,w+2,max(1,y-v+40),c)
   r(x,v,w*.18,max(1,y-v+40),ink,.26)
   if U(0,1)<.64:
    r(x+w/4,v-8,w*.36,10,c)
    line(x+w*.4,v,x+w*.4,v-U(8,51),c,2)
   for yy in range(v+8,y,9+j*5):
    for xx in range(int(x+5),int(x+w)-4,8+j*5):
     if U(0,1)<.32:r(xx,yy,U(2,5+j),U(2,4+j),Q(dawn),U(.16,.9))
   x+=w
 for i in range(70):
  x=U(0,1600);yy=y-U(0,25);light(x,yy,U(1,3),U(4,27))
def pave(y=710,water=False):
 r(0,y,1600,900-y,ground)
 for i in range(86):
  x=U(-40,1660);v=U(y,910)
  e(x,v,U(18,260),U(.5,6),Q([ink,blue,'#8a99af']),U(.035,.19))
 for i in range(44):
  x=U(0,1600);h=U(10,180);c=Q(dawn)
  for j in range(28):
   z=U(0,1)
   e(x+U(-13,13),y+z*h,U(.6,23)*(.25+z),U(.35,1.8),c,(1-z)*U(.08,.45))
 if not water:
  for x in range(-3200,3200,226):line(602,y,x,920,ink,1.6,.51)
  for u in [.08,.24,.5,.89]:line(0,y+(900-y)*u,1600,y+(900-y)*u,ink,2,.7)
def gleam(x,y,w,h):
 glow(x,y,w*1.55,'warm',.27,h)
 for i in range(145):
  j=U(0,1);xx=x+U(-w,w)
  e(xx,y+j*h,U(.5,24),U(.4,2.2),Q(dawn[:4]),U(.1,.7)*(1-j))
def wire(d):
 l(d,ink,3)
def rail(x,y,w,h):
 for xx in range(x,x+w,35):r(xx,y,5,h,ink)
 for yy in [y,y+15,y+h-12]:
  r(x,yy,w,7,ink);r(x,yy,w,1,'#dca579',.54)
def vine(x,y,sz,colors=None):
 cs=colors or ['#0c1c29','#102937','#203e3f','#496153','#8c7a46']
 for i in range(int(sz*1.5)):
  ang=U(0,6.29);dist=U(0,sz);u=x+math.cos(ang)*dist;v=y+math.sin(ang)*dist*.58
  z=U(3,12)
  a(f'<ellipse cx="{u:.1f}" cy="{v:.1f}" rx="{z:.2f}" ry="{z*.41:.2f}" transform="rotate({U(-80,80):.1f} {u:.1f} {v:.1f})" fill="{Q(cs)}"/>')
def tree(x,y,s,autumn=False):
 begin(f'translate({x} {y}) scale({s})')
 p('-34 5Q-8 -141 -16 -253L-49 -360L-7 -281L9 -394L17 -258L96 -379L12 -219Q7 -100 34 5Z',ink)
 l('14 -2Q-5 -180 9 -255',blue,4)
 for i in range(18):
  u=U(-190,190);v=U(-490,-324)
  l(f'0 {-U(200,350):.0f}Q{u*.14:.0f} {v+42:.0f} {u:.0f} {v:.0f}',ink,U(3,11))
  vine(u,v,U(50,114),[ink,'#3b252b','#7a3c30','#b7572b','#e4913f'] if autumn else None)
 end()
def lamp(x,y,s):
 begin(f'translate({x} {y}) scale({s})')
 r(-8,-378,16,378,metal)
 for yy,w,h in [(-70,15,70),(-14,25,14),(-88,19,11),(-360,18,9),(-381,36,12),(-481,51,9)]:
  r(-w,yy,w*2,h,metal,1,4);r(-w,yy,w*2,2,gold,.69)
 p('-32 -381L-46 -472H46L32 -381Z',lit,ink,5)
 p('-57 -480Q-12 -491 0 -524Q15 -493 57 -480Z',ink)
 e(0,-520,6,9,gold)
 for z in [-1,1]:line(z*21,-472,z*15,-381,ink,5)
 glow(0,-426,234);e(0,-426,11,28,cream);end()
def bike(x,y,s):
 begin(f'translate({x} {y}) scale({s})')
 for u in [0,169]:
  for j in range(15):
   t=j*math.pi/15;dx=58*math.cos(t);dy=58*math.sin(t)
   line(u-dx,-58-dy,u+dx,-58+dy,'#8f8886',1,.68)
  e(u,-58,60,60,'none',1,ink,8);e(u,-58,55,55,'none',1,'#dfaa72',2)
 for c,w in [(ink,10),('#cd784a',5)]:l('0 -58L57 -130L81 -50L0 -58M81 -50L131 -135L56 -130M130 -135L169 -58M56 -130L49 -152M132 -133L118 -170L144 -177',c,w)
 l('28 -155L70 -155M107 -173L118 -170',ink,11)
 e(81,-50,17,17,'none',1,ink,4);l('81 -50L94 -30H108',ink,4)
 p('143 -110L132 -147H201L190 -111Z',wood,ink,4);vine(164,-155,37)
 for i in range(23):e(U(138,189),U(-186,-151),4,4,Q(dawn))
 end()
def figure(x,y,s,c=ink,umbrella=False):
 begin(f'translate({x} {y}) scale({s})')
 e(0,0,28,5,ink,.6)
 l('-9 -51L-9 -8L-14 -1H-6M8 -51L14 -5H24',ink,10)
 p('-25 -38Q-16 -70 -17 -84Q-16 -106 -9 -114L10 -113Q22 -105 18 -85L29 -40Z',c)
 e(2,-124,12,15,'#b56c45');p('-11 -110Q-23 -145 4 -141Q15 -140 16 -127L7 -128L2 -111Z',ink)
 l('-11 -111Q6 -105 13 -113',rust,5)
 if umbrella:
  l('5 -83Q22 -76 22 -92V-193',ink,3);l('8 -100L17 -82L22 -95',c,10)
  p('-49 -153Q-34 -185 21 -186Q77 -183 92 -153Q73 -159 59 -151Q39 -160 22 -150Q4 -159 -13 -150Q-29 -159 -49 -153Z',red)
  l('-13 -152Q-7 -179 21 -186Q50 -179 59 -152',rust,2)
 end()
def finish(rain=0):
 if rain:
  for i in range(1050):
   x=U(0,1600);y=U(0,900)
   if rain==1:line(x,y,x-6,y+U(12,38),'#d1e9f9',U(.4,1.3),U(.04,.22))
   else:
    z=U(.4,3.5);e(x,y,z,z,'#fff6df',U(.11,.76))
 r(0,0,1600,900,'url(#night)',.63)
 grain={}
 for i in range(2200):
  x=U(0,1600);y=U(0,900)
  u,v=x+U(.4,3.5),y+U(-1,1)
  key=Q([cream,ink]),round(U(.6,2.8)),round(U(.017,.094)*30)/30
  grain.setdefault(key,[]).append(f'{x:.1f} {y:.1f}L{u:.1f} {v:.1f}')
 for (c,w,o),strokes in grain.items():l('M'.join(strokes),c,w,o)
 a('</svg>')
 (out/f'{len(index)-1:02}.svg').write_text(''.join(lines))
def pane(x,y,w,h,c=None,n=3):
 r(x,y,w,h,c or lit,1,1,ink,8)
 for j in range(1,n):r(x+w*j/n-4,y,8,h,ink)
 r(x,y+h*.22,w,7,ink)
 r(x-10,y+h,w+20,11,metal)
def string(x,y,u,v,k,n):
 for j in range(n+1):
  t=j/n;xx=x+(u-x)*t;yy=y+(v-y)*t+4*k*t*(1-t)
  if j:line(px,py,xx,yy,ink,2)
  px,py=xx,yy;line(xx,yy,xx,yy+9,ink,3);light(xx,yy+13,4,37)
def canopy(x,y,w,h,n,c=rust,c2='#eeb878'):
 for j in range(n):
  q=w/n;u=x+j*q;z=c if j%2==0 else c2
  p(f'{u} {y}h{q+1}l-24 {h}h{-q-1}Z',z)
  r(u-24,y+h-5,q+1,31,z,1,11);e(u-24+q/2,y+h+12,q/2,12,ink,.16)
 line(x-24,y+h,x+w-24,y+h,gold,2,.66)
def shelves(x,y,w,h,n):
 for j in range(n):
  yy=y+j*h/n
  u=x+2
  while u<x+w-19:
   z=U(5,17);t=U(.28,.82)*h/n
   r(u,yy-t,z,t,Q([jade,rust,blue,'#aa6342',gold,'#754051',ink]),.91,1)
   r(u,yy-t+4,z,2,cream,.58);u+=z+2
  r(x,yy,w,7,ink)
def steam(x,y):
 for i in range(12):
  u=U(-30,30)
  l(f'{x+u} {y}c{U(10,60)} -43 -53 -55 -8 -104s-31 -75 {U(-22,30)} -123',cream,U(2,13),U(.018,.09))
night=['#050f22','#0f2340','#293b57','#9c6261']
teal=['#051525','#0b2939','#1c4957','#cf9267']
plum=['#0b0f26','#231f40','#53354e','#ca7651']
# 1. A narrow block, warm baguettes and a little bike against the curb.
start('转角烘焙坊','老街 面包店 自行车 甜甜的 浪漫手机',plum,(970,192,36))
city(678,.86);pave(687);gleam(1220,733,249,194)
p('899 685L899 371L1132 214L1620 112V755L1132 731Z',wall)
p('899 685L899 371L1132 214V731Z',ink,None,1,.35)
l('880 370L1132 200L1620 96',ink,28);l('880 365L1132 195L1620 91','#ad694b',3)
for j in range(19):
 y=249+j*25;line(1132,y,1610,y-65+j*4,'#f6b67c',1.3,.18)
for x in [1194,1400]:
 pane(x,240-(x-1194)*.16,130,130,glass if x==1400 else lit,2)
 rail(x-18,int(330-(x-1194)*.16),165,54);vine(x+105,359-(x-1194)*.16,36)
for x in [938,1025]:pane(x,390-(x-938)*.5,59,90,lit,2)
pane(946,536,143,133,None,2);pane(1160,488,103,230,None,1);pane(1290,489,288,172,None,2)
for j in [579,640]:
 r(1290,j,289,8,wood)
 for i in range(6):
  x=1316+i*46;e(x,j-12,22,13,'#ae4c24');e(x,j-16,19,9,'#e78a32')
  for k in range(3):line(x-11+9*k,j-11,x-5+9*k,j-19,cream,3)
canopy(1138,407,505,79,13)
for x in [1140,1281,1591]:light(x,536,8,95)
bike(907,739,.77);lamp(724,709,.26)
figure(803,725,.68);vine(1568,742,90)
finish()
# 2. Late autumn promenade
start('银杏灯影','公园 单车 长椅 秋天的回忆 黑色毛衣',teal,(996,194,42))
city(652,.8);pave(656,True);rail(0,635,1600,65)
p('0 698L1600 684V900H0Z',ground)
for x,s in [(105,.23),(376,.27),(626,.31),(882,.68),(1324,1.26)]:lamp(x,730,s)
tree(1542,747,1.39,True);tree(1478,762,.9,True)
for i in range(380):
 x=U(0,1600);y=U(716,900);e(x,y,U(2,10),U(.8,2.5),Q(['#ffb854','#ac5635',ink]),U(.3,1))
glow(1315,721,309,'warm',.47,51)
for x in [1001,1213]:l(f'{x} 764l-11 -124m3 79h43l14 46',ink,12)
for y in [647,668,689,713,727]:r(957,y,315,15,wood,1,3);r(957,y,315,2,gold,.6)
bike(1332,812,1.15)
for i in range(48):
 x=U(942,1599);y=U(238,716);p(f'{x} {y}q10 -6 14 5q-9 4 -14 -5',Q(['#ca713f','#f9c256']))
finish()
# 3. Cat on a rainy windowsill, a cup and journal.
start('夜猫与手冲','咖啡 猫 雨天 窗边 等你下课 珊瑚海',night)
city(704,1.12)
for i in range(215):
 x=U(0,1600);y=U(560,694) if x<849 else U(403,694)
 z=U(2,19);e(x,y,z,z,Q(dawn),U(.1,.45))
for i in range(467):
 x=U(0,1600);y=U(0,704);v=U(.8,3.3)
 e(x,y,v,v*1.66,'#abd9ec',.23);e(x,y+v,v*.65,v*.46,cream,.4)
for x in [898,1500]:r(x,0,34,708,metal);r(x,0,4,708,'#9b8174')
r(0,694,1600,222,wood)
for i in range(142):
 e(U(0,1600),U(698,900),U(24,172),U(.4,2),Q([gold,ink]),U(.07,.23))
p('528 780L781 718L951 803L706 881Z','#191b26')
p('538 767L778 703L950 790L702 858Z','#cc9e6e')
l('544 773L705 861L946 795',cream,5);l('686 751L853 783',ink,9);l('686 751L720 757',gold,5)
e(1075,778,159,34,ink,.53);e(1075,756,157,33,'#edd3a1')
e(1194,676,44,45,'none',1,'#d89958',20)
p('964 619Q968 788 1075 762Q1175 783 1186 619Z',grad('cup',['#995132','#ffe7ad','#f3c481','#ae5732'],h=True))
e(1075,620,111,31,cream);e(1075,623,103,25,'#512b21');e(1075,623,94,19,'none',1,'#a36538',3);steam(1072,600)
p('1315 697Q1294 655 1350 563L1340 501L1335 438L1380 469Q1408 459 1431 465L1474 432L1461 513Q1461 540 1437 558Q1521 648 1508 697Z',ink,'#cd895b',3)
l('1473 685C1582 656 1567 781 1427 746Q1368 730 1349 753',ink,28)
for x in [1344,1454]:l(f'{x} 524l-46 -13m46 17l-48 6' if x==1344 else f'{x} 524l46 -13m-46 17l48 6','#daa46f',1)
r(1220,0,4,194,ink);glow(1222,273,260);e(1222,267,37,45,cream)
p('1107 247Q1111 190 1204 170V147H1240V170Q1333 193 1337 247Z',metal)
e(1222,247,115,9,gold);glow(1222,260,144)
finish()
# 4. Convenience store and reflected neon
start('雨停前的便利店','便利店 雨伞 霓虹 说好的幸福呢 一路向北',teal)
city(664,.65);pave(667);gleam(1241,688,336,246)
wire('742 0Q1230 308 1650 121');wire('894 0Q1265 270 1640 170')
r(920,298,723,394,wall)
r(949,390,651,243,'#fde7af')
for x,w in [(966,191),(1390,211)]:shelves(x,483,w,156,4)
for x in [948,1160,1266,1372,1587]:r(x,389,12,294,metal)
for y in [447,581,630]:r(945,y,664,7,metal)
for x in (1174,1280):r(x,465,92,194,glass,.57);r(x+39,539,9,39,cream)
r(900,270,725,120,ink)
for j,c in enumerate([jade,cream,red,gold,'#326778']):
 r(904,275+j*21,714,21,c)
for x in range(963,1620,134):
 glow(x,340,141,'warm',.42);light(x,394,6,95)
for x in [1396,1482,1568]:
 r(x,601,57,87,ink,1,8);r(x+4,610,49,11,gold);r(x+7,627,43,8,blue)
lamp(879,698,.66);figure(1061,766,1.27,ink,True);gleam(1064,776,52,137)
finish(1)
# 5. Rooftop laundry
start('风吹过晒台','屋顶 晾衣 城市 星空 夏天的风 星晴',plum,(1038,154,47))
city(749,1.42);pave(761)
r(0,726,1600,62,ink);r(0,723,1600,6,'#9c6a61')
for x in [1430,1554]:r(x,378,13,351,ink)
l('1437 693L1560 406M1437 406L1560 693',ink,8)
r(1389,225,214,214,metal,1,17,ink,5)
for y in [249,411]:e(1496,y,108,15,'none',1,ink,6)
p('1375 226L1495 164L1617 226Z',ink)
for x in [852,1380]:
 r(x,296,9,499,ink)
 r(x-13,763,34,40,metal)
wire('855 307Q1129 401 1385 309')
for x,y,s,ang,c in [(952,338,.76,7,'#d08a6e'),(1095,351,1.04,3,'#f5deac'),(1270,342,.86,-8,jade)]:
 begin(f'translate({x} {y}) rotate({ang}) scale({s})')
 l('0 0Q-12 -5 -6 -14Q14 -19 3 9L58 36H-57L3 9',ink,3)
 p('-20 15L-62 31L-108 87L-73 105L-51 78Q-46 173 -103 207Q-27 246 56 209Q38 158 50 77L68 98L107 78L61 28L21 15Q2 40 -20 15Z',c)
 p('-43 44Q-15 141 -76 205Q2 163 -43 44M27 55Q10 171 46 204Q25 141 27 55',ink,None,1,.25)
 end()
for x in [700,1339,1487]:
 r(x-39,722,78,71,wood,1,11);vine(x,703,72)
string(865,558,1604,523,91,16)
finish()
# 6. Fruit market
start('灯下橘子摊','街市 水果 灯笼 园游会 麦芽糖',night)
city(670,.6);pave(675)
for x,y,s in [(228,603,.32),(460,582,.44),(656,554,.56)]:
 begin(f'translate({x} {y}) scale({s})')
 r(0,0,316,239,wood);pane(10,54,290,122);canopy(0,-23,337,65,7);end()
r(933,326,702,382,wood)
for x in [911,1270,1588]:r(x,318,15,474,ink)
canopy(885,211,814,134,15,jade,'#ead6a0')
for x in [974,1134,1300,1480]:
 v=U(400,470)
 r(x-2,357,4,v-357,ink);r(x-3,v+49,6,68,red)
 e(x,v,51,57,rust);e(x,v,42,58,red);e(x,v,24,55,lit)
 for dy in [-57,57]:r(x-23,v+dy-4,46,9,ink)
 glow(x,v,141)
figure(1271,680,1.25,jade)
r(888,619,750,169,wood)
for j in range(2):
 for i,c in enumerate(['#ec8c31','#a23228','#93a842','#e8c463']):
  x=894+177*i;y=602+j*87
  r(x,y,169,90,ink)
  for k in range(5):
   for g in range(6+k):
    u=x+45+g*16-8*k;v=y-23+k*15+U(-4,4);e(u,v,12,12,c,1,'#663420',1);e(u-4,v-5,4,3,cream,.66)
  r(x-3,y+44,175,34,wood,1,3)
string(557,573,883,385,116,11);figure(742,764,1.29);figure(810,770,1.14,rust)
vine(1606,744,119);finish()
# 7. Bell tower and pigeons at midnight
start('广场慢了五分钟','钟塔 广场 时光机 回到过去',night,(1410,196,54))
city(728,.84);pave(742)
for x in range(6,1700,158):
 y=U(612,699);r(x,y,155,746-y,wall)
 p(f'{x-9} {y}l89 -49l88 49Z',ink);r(x-3,y,166,4,'#756177')
 for j in range(4):pane(x+15+j*35,y+18,20,32,Q([glass,lit]),1)
r(1078,267,233,473,wall)
r(1102,252,186,462,ink,.4)
for j in range(14):r(1096,432+20*j,192,2,'#f5b16e',.2)
for y in [247,438,597,711]:
 r(1064,y,260,17,metal);r(1064,y,260,2,gold,.7)
for x in [1094,1266]:r(x,248,20,458,metal)
for x in [1134,1177,1220]:
 r(x,493,31,78,lit,1,15,ink,3)
 for j in range(5):r(x,514+j*10,31,4,ink)
r(1145,632,96,104,ink,1,46);r(1145,674,96,66,ink)
p('1048 248Q1166 170 1194 64Q1226 180 1340 248Z',ink)
for x in [1092,1150,1238,1296]:line(1194,69,x,245,blue,4)
light(1194,64,5,44)
glow(1194,347,218);e(1194,347,82,82,lit,1,ink,10);e(1194,347,70,70,cream)
for j in range(60):
 begin(f'rotate({j*6} 1194 347)');r(1192,279,4,12 if not j%5 else 4,ink);end()
l('1159 305L1194 347L1248 326',ink,7);e(1194,347,6,6,rust)
for j in range(11):
 x=U(874,1121);y=U(214,461);l(f'{x} {y}q9 -2 17 7q5 -13 14 -15',ink,3)
tree(1553,753,.82);lamp(918,777,.63);figure(994,788,.84,red);figure(1036,786,.95)
finish()
# 8. Old arch crossing the river
start('河湾一盏月色','河岸 拱桥 灯火 月光 青花瓷 上海一九四三',teal,(1110,208,76))
for j,c in enumerate(['#334457','#253849','#182c3f']):
 d='0 680'
 for x in range(0,1800,91):
  y=U(520,641)+32*j-(123 if x>859 else -43);d+=f'L{x} {y}'
 p(d+'V800H0Z',c)
pave(669,True);gleam(1081,675,87,248)
for i in range(345):
 x=U(0,1600);y=U(642,666);e(x,y,U(1,6),U(.5,2.5),Q(dawn),U(.2,1))
p('491 683Q1088 328 1700 463L1711 737H1520Q1378 314 883 694L735 691Q738 611 595 687Z',wall,ink,5)
l('491 683Q1088 328 1700 463',ink,16)
l('872 694Q1378 287 1531 736',ink,24)
l('876 690Q1378 281 1538 736',gold,2)
for j in range(54):
 t=j/53;x=491+1194*t+15*t*t;y=683-710*t+490*t*t
 line(x,y,x,y-43,ink,5)
l('491 640Q1088 285 1700 420',ink,8)
for t in [.325,.49,.66,.83]:
 x=491+1194*t+15*t*t;y=683-710*t+490*t*t
 lamp(x,y,.293);gleam(x,693,23,175)
figure(1200,436,.46,red);figure(1225,435,.49)
p('0 676Q466 687 778 900H0Z',ink)
for i in range(17):vine(i*43,711+i*12,51)
tree(1614,701,1.12)
finish()
# 9. Last streetcar
start('开往旧城的末班车','电车 轨道 最后一班车 一路向北 漂移',plum)
city(696,.94);pave(696)
for x in [925,1270]:
 line(348,686,x+230,900,ink,17);line(348,686,x+230,900,'#cd996e',3)
for x,y in [(658,578),(884,445),(1490,87)]:
 r(x,y,12,725-y,metal);line(x-71,y+14,x+79,y+14,ink,6)
wire('498 641Q962 432 1530 70');wire('591 636Q999 500 1580 168')
p('797 526L1121 301H1423L1622 383V741H1102L797 687Z',ink)
p('789 507L1115 301V736L789 680Z',wood)
p('790 531L1114 379V601L790 625Z',lit)
for j in range(9):
 t=(j/8)**1.7;x=791+323*t;line(x,524-152*t,x,630-26*t,ink,4+8*t)
p('789 628L1115 609V644L789 642Z',gold)
r(1106,302,347,439,grad('tram',['#ca5d39','#75282b','#362535']),1,41,ink,7)
r(1084,291,388,40,metal,1,20)
l('1142 294L1321 187L1227 166L1157 201L1363 148',ink,8)
for x in [1130,1288]:
 r(x,363,141,192,lit,1,16,ink,10)
 r(x+8,403,125,144,glass,.58)
 l(f'{x+113} 530l-86 -53',ink,6);r(x+7,396,128,6,ink)
r(1110,579,338,22,gold);r(1110,607,338,4,gold)
for x in [1173,1389]:
 e(x,659,34,34,metal,1,ink,5);light(x,659,21,166);gleam(x,746,40,180)
r(1089,724,381,38,metal,1,11);r(1214,710,130,54,ink,1,15)
for x in [906,955,992]:figure(x,707,.68,Q([ink,blue,rust]))
finish(1)
# 10. Cinema
start('散场后不赶时间','电影院 电影 散场 最长的电影 浪漫手机',night)
city(670,.75);pave(678)
r(938,0,745,725,wall)
for x in range(956,1622,34):r(x,0,8,723,ink,.48)
for x in [996,1250,1490]:
 r(x,475,197,206,lit,1,11)
 pane(x,486,197,200,glass,2)
 for u in [x+74,x+112]:r(u,604,10,38,gold)
for x in [1116,1184,1252,1320]:
 r(x,51+abs(x-1219)*1.4,49,310,metal,1,24,ink,3);r(x+18,61+abs(x-1219)*1.4,10,295,gold,1,5)
r(870,278,766,170,wood,1,38,ink,8)
r(904,309,741,105,lit,1,24,ink,3)
for y in [337,365,393]:r(909,y,734,3,rust,.6)
for y in [291,432,463]:
 for x in range(902,1610,24):light(x,y,5,31)
for x in range(933,1620,115):light(x,471,7,85)
figure(1052,746,1);figure(1106,748,.93,rust);figure(1444,757,1.06)
gleam(1180,765,231,164)
begin('translate(393 574) scale(.84)')
p('0 191L11 117Q17 100 166 92L252 19Q270 8 436 27L523 94Q632 109 636 133L652 196Z',wood,ink,7)
p('202 92L259 34L428 42L494 92Z',glass,ink,7)
r(343,37,10,55,ink);r(10,150,639,7,gold);r(0,188,652,9,metal)
for x in [133,536]:
 e(x,187,56,56,ink);e(x,187,33,33,metal,1,'#aaa195',5);e(x,187,14,14,ink)
light(617,133,13,92);end()
finish()
# 11. Tall bookshop with a rolling ladder
start('书店最上面一层','书店 阅读 梯子 手写的从前 半岛铁盒',teal)
city(705,.74)
r(0,691,1600,217,wood)
for x in [856,1465]:r(x,0,47,704,wood)
for y in [588,690]:r(0,y,879,13,metal)
r(913,0,690,772,grad('oak',['#3c2630','#8c4530','#241724'],h=True))
for x in [939,1259,1579]:
 r(x,0,290,705,'#1c1925');shelves(x,76,286,683,8)
 for j in range(8):r(x-7,74+j*85.4,307,12,wood)
r(896,727,740,57,wood)
begin('translate(1309 115) rotate(16)')
for y in range(49,740,64):r(0,y,140,16,wood,1,5,ink,2);r(0,y,140,3,'#ffcb87')
for x in [0,134]:
 r(x,0,20,752,wood,1,8,ink,2);r(x,7,3,728,gold,.64);e(x+10,751,14,14,ink)
end()
p('586 788L1600 751V900H644Z',wood)
for j,w in enumerate([238,200,220,200]):
 r(740+j*6,768-33*j,w,33,Q([jade,rust,blue]),1,5,ink,3);r(752+j*6,774-33*j,w-12,21,'#cfac7b')
r(1063,462,12,325,metal);e(1068,786,78,13,metal)
p('927 517L978 370H1148L1205 517Z',lit,ink,4);e(1066,517,139,13,cream);glow(1066,506,297,'warm',.72)
p('1218 811Q1300 759 1390 799Q1491 734 1563 778L1599 851Q1494 816 1400 875Q1300 837 1218 865Z','#eec08a')
l('1390 800L1400 875',wood,4)
finish()
# 12. Laundromat
start('滚筒里的蓝色星期天','自助洗衣店 日常 周末 简单爱',night)
city(655,.55);pave(662);gleam(1242,754,295,173)
r(861,0,790,756,glass)
for y in range(0,740,32):r(861,y,776,2,ink,.3)
for x in range(869,1635,42):r(x,0,1.4,743,ink,.35)
for j in range(3):
 x=897+j*245
 for y in [201,463]:
  r(x,y,240,258,grad(f'white{j}{y}',['#b9d8ce','#678b94','#304f68']),1,11,ink,5)
  r(x+15,y+13,210,41,metal,1,5)
  r(x+22,y+19,57,17,jade);e(x+182,y+33,14,14,'#b5c7bb')
  for k in range(5):light(x+99+k*12,y+32,2,9)
  for z,c in [(92,ink),(87,metal),(76,'#97b0b8'),(69,glass)]:e(x+122,y+151,z,z,c)
  begin(f'translate({x+122} {y+151}) rotate({U(-40,40)})')
  p('-63 10Q-22 47 11 9T64 10Q52 63 0 66Q-49 66 -63 10Z',Q([rust,jade,gold,'#dddabe']))
  l('-51 -7Q-49 -45 -16 -51',cream,6,.57);end()
r(869,54,749,46,metal);r(888,93,695,12,cream)
for x in range(929,1650,136):glow(x,112,138,'warm',.49)
r(858,0,21,759,metal)
p('825 624H1091L1056 765H866Z',metal,ink,6)
for j in range(11):line(844+j*23,645,876+j*17,744,'#9cbabc',5)
for x in [889,1030]:e(x,781,18,18,ink);e(x,781,8,8,blue)
p('847 626Q875 560 952 586Q1023 535 1076 626Z','#da8b60')
l('827 627H1095L1117 577H1140',ink,10)
figure(1346,808,1.37,ink);finish()
# 13. Wheel above waterfront fair
start('一圈刚好看完烟火','摩天轮 烟花 园游会 浪漫手机',plum)
city(701,.73);pave(702,True);gleam(1202,707,286,246)
for x,y,z in [(1454,208,159),(951,271,93),(1340,164,70)]:
 for j in range(54):
  ang=U(0,6.28);dx=z*U(.43,1.01)*math.cos(ang);dy=z*U(.46,1.01)*math.sin(ang)
  for i in range(5):
   t=.23+i*.19;xx=x+dx*t;yy=y+dy*t+z*t*t*.23
   line(xx,yy,xx+dx*.09,yy+dy*.09+4,gold,1.6,t*.84);e(xx,yy,1.8,1.8,cream,t)
begin('translate(1195 383)')
for k in [235,244,263]:
 e(0,0,k,k,'none',1,ink,6);e(0,0,k,k,'none',1,'#e5a264',1.5)
for j in range(24):
 begin(f'rotate({j*15})')
 l('0 0L0 -263M-59 -224L0 -263L59 -224','#c99a74',2)
 line(0,0,66,-254,ink,2)
 for y in range(-235,0,34):light(0,y,2.2,19)
 for j2 in range(5):
  begin(f'rotate({j2*3})');light(0,-248,3,19);end()
 begin(f'translate(0 -263) rotate({-j*15})')
 r(-17,-3,34,40,Q([jade,rust,red]),1,10,ink,2);r(-14,1,28,22,lit,1,5);r(-1,0,2,22,ink);end();end()
l('-153 296L0 0L153 296',ink,26);l('-155 296L0 0L155 296','#d5ab75',5)
e(0,0,37,37,wood,1,gold,5);light(0,0,16,108);end()
for x in range(776,1601,123):
 r(x,630,113,59,lit)
 p(f'{x-8} 630l64 -72l64 72Z',rust);p(f'{x+28} 630l28 -72l28 72Z',gold)
 for i in range(4):r(x+8+i*27,642,17,48,ink)
string(433,566,1479,545,118,40);rail(0,792,1600,111)
figure(1060,892,1.32);figure(1132,894,1.21,rust)
finish()
# 14. An elevated railway and platform seen from the street
start('高架上的一排暖窗','高架 火车 站台 车厢 轨迹',teal,(991,154,49))
city(742,.97);pave(745)
p('0 672L1634 417V548L0 696Z',metal)
for j in range(6):
 t=(j/5)**1.9;x=342+t*1238;y=660-.091*x;w=16+t*55
 r(x,y,w,109+91*t,metal)
 l(f'{x+w/2} {y+72}l{-w*1.4} -89m{w*1.4} 89l{w*1.4} -98',ink,8+w*.3)
for k in range(5):
 t=k/4;x=722+933*t*t;v=678-x*.16;h=(x-450)*.22
 if k==0:continue
 s=(722+933*((k-1)/4)**2)+6;z=678-s*.16;h0=(s-450)*.22
 p(f'{s} {z}V{z-h0}L{x} {v-h}V{v}Z',glass,ink,5)
 for j in range(6):
  u=s+(x-s)*(j+.1)/6;u2=u+(x-s)*.12
  p(f'{u} {678-u*.16-(u-450)*.17}L{u2} {678-u2*.16-(u2-450)*.17}V{678-u2*.16-(u2-450)*.064}L{u} {678-u*.16-(u-450)*.064}Z',lit)
 l(f'{s} {z-h0*.17}L{x} {v-h*.17}',red,6)
for i in range(36):
 x=i*47;y=671-.15*x;h=14+x*.052
 l(f'{x} {y}l44 {h-7}l3 {-h}',ink,5)
l('0 671L1645 424M0 685L1645 524',ink,11)
for x in [906,1320]:
 r(x,234,11,374,metal);line(x-56,251,x+62,243,ink,7)
wire('817 530Q985 255 1630 71')
bike(1042,828,1.06);lamp(1471,797,1.22);vine(1546,791,83)
finish()
# 15. Late dinner
start('深夜一碗热汤','宵夜 街头 推车 飘香 稻香',plum)
city(675,.57);pave(677);gleam(1252,774,278,164)
tree(1596,688,1.1)
r(950,331,506,325,wood);r(969,352,464,238,lit)
for x in [969,1215,1426]:r(x,369,10,215,wood)
for x in [979,1232]:shelves(x,456,185,120,2)
for x in [1034,1383]:
 for j in range(12):
  t=j*.52;line(x,714,x+83*math.sin(t),714+83*math.cos(t),'#8e7162',2)
 e(x,714,87,87,'none',1,ink,14);e(x,714,80,80,'none',1,'#b37b47',3);e(x,714,12,12,wood)
r(932,586,544,115,wood,1,5,ink,5)
for x in range(945,1472,24):r(x,596,3,99,ink,.58)
r(898,573,610,23,wood,1,6,ink,4)
p('868 333Q946 328 986 216H1405Q1451 319 1535 333Z',metal,ink,8)
for i in range(18):line(987+i*24,225,897+i*35,329,ink,5)
r(871,329,657,22,wood)
for x in range(979,1405,86):
 p(f'{x} 351h81v64q-30 14 -81 11Z',jade);r(x,356,81,4,gold,.46)
e(923,413,50,77,red);e(923,413,33,69,lit)
for y in range(361,470,11):e(923,y,45,2,rust,.73)
glow(923,414,194)
figure(1379,589,1.12,ink)
r(1121,508,145,65,metal,1,15)
e(1194,510,74,13,cream);e(1194,510,64,9,rust);steam(1191,504)
for x in [1016,1328]:
 p(f'{x} 537h83q-6 35 -41 35q-35 0 -42 -35Z','#ebcd98')
 e(x+41,537,42,7,cream);e(x+41,537,35,5,'#a4552d')
 l(f'{x+49} 537l33 -58m-24 58l36 -48',ink,4)
for x in [1102,1278,1452]:
 l(f'{x-26} 815l11 -136h38l14 136',ink,11);e(x,679,50,15,wood)
figure(822,786,1.23);finish()
# 16. A glass conservatory
start('屋顶小温室','花房 星光 玻璃 家 晴天 花海',teal,(920,212,45))
city(723,1);pave(747);rail(0,659,1600,98)
p('903 733V352L1185 138L1512 352V733Z',grad('amber',['#415867','#be835a','#ffcd7c','#4c6048']),ink,12)
for i in range(64):
 x=U(927,1495);y=U(422,718)
 l(f'{x} 729Q{x-55} {y+43} {x} {y}',jade,4)
 vine(x,y,U(15,52))
 if i%3==0:
  for j in range(12):e(x+U(-23,23),y+U(-12,12),4,5,Q([red,gold,cream]))
for x in range(909,1517,100):
 line(x,353,x,734,ink,11);line(x,353,1185,138,ink,7)
for y in [353,535,706,734]:line(903,y,1517,y,ink,12)
p('927 364L991 364L926 513ZM1019 570L1100 371V490L1019 682ZM1319 582L1498 367V467L1319 660Z',cream,None,1,.18)
string(908,352,1504,352,97,14)
for x in [745,898,1460,1568]:
 r(x-47,713,94,99,wood,1,22);r(x-53,708,106,22,wood,1,7)
 vine(x,681,86)
 for j in range(21):
  u=x+U(-74,74);v=U(645,704);e(u,v,9,7,Q([cream,rust,red]));e(u,v,3,3,gold)
finish()
# 17. Zigzagging escape stairs
start('楼上有人在等我','公寓 外梯 窗灯 家 回家 听妈妈的话',night)
city(705,.84);pave(719);r(914,0,732,860,wall)
for j in range(38):
 y=j*23
 for x in range(920+(j%2)*36,1610,76):r(x,y,72,20,Q([rust,red,ink]),U(.09,.22))
for y in [32,286,540]:
 for x in [979,1210,1441]:
  pane(x,y,132,182,Q([glass,lit,lit]),2)
  p(f'{x+3} {y}h52l-25 102l16 80h-43Z',rust,None,1,.74)
  r(x-11,y-11,154,17,metal)
  if x==1441:vine(x+34,y+161,44)
 rail(947,y+127,507,81);r(937,y+199,528,18,metal)
for y,sign in [(231,1),(485,-1),(739,1)]:
 begin(f'translate({988 if sign>0 else 1388} {y}) scale({sign} 1)')
 for i in range(17):r(i*24,i*15,35,9,ink);r(i*24,i*15-56,4,59,ink)
 l('0 -56L407 198M0 10L407 264',ink,9);end()
wire('853 5Q1041 225 1632 78')
lamp(887,816,.97);tree(1618,857,.76,True);finish()
# 18. Booth on a snowy night
start('落雪那通电话','电话亭 初雪 想念 枫 我落泪情绪零碎',night)
city(678,.64);pave(687);r(0,694,1600,240,grad('snow',['#8793a7','#4e6886','#303854']))
for i in range(47):e(U(0,1600),U(698,913),U(52,389),U(3,18),'#cedbe6',U(.04,.21))
for x in [107,398,634,886,1481]:lamp(x,695,.26 if x<867 else .69)
tree(1626,750,1.28)
e(1242,780,258,26,ink,.55);glow(1194,767,276,'warm',.61,42)
r(1033,228,341,543,wood,1,8,ink,5)
r(1056,306,205,438,lit);r(1281,306,66,438,glass)
r(1060,246,281,38,lit)
p('1008 230Q1044 132 1193 146Q1345 132 1397 230Z',wood,ink,5)
p('1007 227Q1029 125 1194 134Q1351 118 1402 224Q1360 202 1326 204Q1187 144 1007 227Z','#c1cfda')
r(1007,214,394,24,wood,1,7)
r(1072,390,71,114,metal,1,12);l('1090 413Q1062 558 1143 552Q1199 542 1196 430',ink,4)
figure(1183,728,2.21);l('1201 521Q1268 540 1200 453',ink,19)
for x in [1056,1124,1192,1260,1282,1348]:r(x,300,9,450,wood)
for y in range(299,751,90):r(1054,y,304,10,wood)
r(1018,747,367,30,wood,1,5);r(1222,533,21,8,cream)
glow(1151,321,177,'warm',.7)
for j in range(23):
 x=U(822,1033);y=U(783,925);e(x,y,8,16,ink,.19)
finish(2)
assert len(index)==18
(out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
