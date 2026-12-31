"""A travelling cabinet of wonders. Pure SVG, 1600 x 900."""
import math,random,json
from pathlib import Path
from math import sin,cos,pi,sqrt
O=Path('build/art/fantasy')
O.mkdir(parents=True,exist_ok=True)
r=random.Random(71613)
u=r.uniform
pick=r.choice
docs=[]
G='ffe4a1'; W='fff6da'; D='202044'; R='c34d4b'; P='553454'; M='458692'; B='244964'
def c(x):
 return 'none' if not x else 'url(#'+x[1:]+')' if x.startswith('$') else '#'+x
def put(v): output.append(v)
def grad(n,*cols,h=False,rad=False):
 kind='radialGradient' if rad else 'linearGradient'
 suffix='' if rad else (' x2="1" y2="0"' if h else ' x2="0" y2="1"')
 put(f'<defs><{kind} id="{n}"{suffix}>'+''.join(f'<stop offset="{i/(len(cols)-1):.3f}" stop-color="#{co[:6]}" stop-opacity="{int(co[6:] or "ff",16)/255:.3f}"/>' for i,co in enumerate(cols))+f'</{kind}></defs>')
def start(title,tags,sky,l=False):
 global output,light
 output=[];light=l
 docs.append(dict(title=title,tags=tags,tone='light' if l else 'dark'))
 put('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linejoin="round" stroke-linecap="round">')
 grad('sky',*sky.split());grad('gold','a75d36','fff2b5','db9a52','ffdfa0',h=True);grad('red','6b2544','ed7352','ab374b','59244d',h=True)
 grad('shine','fffbd9dc','ffc96c5a','ffa95f00',rad=True)
 grad('pearl','fffde6','e9ad99','986485');grad('shade','3e4268','141635')
 a(0,0,1600,900,'$sky')
 if not l:
  for i in range(490):
   x=u(0,1600);y=u(0,800);e(x,y,u(.4,1.9),W,u(.06,.24) if x<850 and y<550 else u(.16,.88))
def done():
 for i in range(900):
  x=u(0,1600);y=u(0,900);e(x,y,u(.25,1.1),pick([D,W]),u(.025,.085))
 put('</svg>');(O/('%02d.svg'%(len(docs)-1))).write_text(''.join(output))
def shape(tag,attrs,f,s=None,w=1,o=1):
 put(f'<{tag} {attrs} fill="{c(f)}"'+(f' stroke="{c(s)}" stroke-width="{w}"' if s else '')+(f' opacity="{o:.2f}"' if o<1 else '')+'/>')
def a(x,y,w,h,f,s=None,sw=1,o=1,rr=0):shape('rect',f'x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rr}"',f,s,sw,o)
def e(x,y,b,f,o=1,d=None,s=None,w=1):shape('ellipse',f'cx="{x:.1f}" cy="{y:.1f}" rx="{b:.1f}" ry="{(d if d!=None else b):.1f}"',f,s,w,o)
def p(path,f=None,s=None,w=1,o=1):shape('path',f'd="M{path}"',f,s,w,o)
def poly(points,f=None,s=None,w=1,o=1):p(' '.join(f'{x:.1f},{y:.1f}' for x,y in points),f,s,w,o)
def line(x,y,X,Y,s,w=1,o=1):
 if s=="$gold":s="ecb96f"
 poly([(x,y),(X,Y)],None,s,w,o)
def g(x=0,y=0,k=1,t=0,o=1):
 put(f'<g transform="translate({x:.2f} {y:.2f}) rotate({t:.2f}) scale({k})" opacity="{o:.2f}">')
def end():put('</g>')
def star(x,y,b=6,col=G):
 g(x,y,round(b/10,3));p('0 -17Q1 -1 11 0Q1 1 0 17Q-1 1 -11 0Q-1 -1 0 -17',col);end()
def glow(x,y,b=7,col=G):
 e(x,y,b*5,'$shine',.72);e(x,y,b,col)
def dust(x,y,w,h,n=130):
 for i in range(n):
  X=x+r.gauss(0,w);Y=y+r.gauss(0,h)
  if X<862 and Y<565:continue
  if i%7==0:star(X,Y,u(2,9))
  else:e(X,Y,u(.6,2.8),pick([W,G]),u(.3,.95))
def clouds(y=595,color=W,alpha=.43,size=1):
 for j in range(22):
  g(u(-90,1700),u(y,y+145),round(u(.4,1.4)*size,2),o=u(.32,1)*alpha)
  for i in range(25):
   x=u(-195,195);b=max(2,1-abs(x)/200*1.9+2)*u(3,17)
   e(x,-b*.43,b*1.5,color,.52,b*.84)
  e(0,3,232,color,.6,8)
  end()
def hills(y,f,amp=40,o=1):
 z=[(-40,950)]
 for x in range(-40,1680,20):
  z.append((x,y+amp*(.54*sin(x*.008)+.45*sin(x*.013+.4)+u(-.05,.05))))
 poly(z+[(1680,950)],f,o=o)
def water(y,col,loc):
 a(0,y,1600,910-y,col)
 for i in range(440):
  X=u(-15,1610);Y=u(y,915);b=u(1,28)*(1+(Y-y)*.003)
  line(X-b,Y,X+b,Y,pick([D,W,G]),u(.4,3.8),u(.06,.31))
 for i in range(155):
  X=r.gauss(loc,50);Y=u(y,910);b=u(2,62)
  line(X-b,Y,X+b,Y,G,u(1,4),u(.18,.75))
def pine(x,y,k,f):
 g(x,y,round(k,3));a(-2,-67,4,70,f)
 for j in range(7):
  b=6+j*3;Y=-106+j*12
  poly([(0,Y)]+[(i*b/7,Y+32+u(-5,3)-abs(i)*.9) for i in range(7,-8,-1)],f)
 end()
def field(y,f,grass):
 hills(y,f,27)
 for i in range(300):
  x=u(-10,1620);Y=u(y+18,940);q=(Y-y)/110
  line(x,Y,x+q*7,Y-q*22,grass,u(.6,3),.54)
  if i%3==0:
   e(x+q*7,Y-q*22,q*u(1.2,4),pick([W,R,G]),.9)
def bird(x,y,k=1,t=0,f=D):
 g(x,y,k,t);p('-44 -17 Q-19 -21 0 0 Q15 -26 46 -22 Q18 -16 1 6 Q-15 -10 -44 -17',f);end()
def flag(x,y,k=1,t=0,f=R):
 g(x,y,k,t);line(0,0,0,-69,P,3);p('0 -67 C20 -79 38 -46 77 -59 C44 -24 17 -54 0 -39',f);e(0,-69,4,G);end()
def drape():
 grad('cloth','351333','98344c','481938','a13546','311733','7e294a','36133a',h=True)
 p('890 -20Q1320 78 1650 394L1650 -20','$cloth',G,4)
 p('1650 -40H1515Q1565 182 1446 539L1568 597Q1420 795 1437 937H1620','$cloth','b66851',5)
 for j in range(3):p(f'1453 {526+j*11}q87 41 157 0',None,G,6)
 for j in range(19):
  x=925+j*28;y=2+j*10+j*j*.33
  line(x,y,x-5,y+18,G,1);e(x-5,y+18,3,G)
# 00
start('礼帽里飞出的白鸽','魔术先生 魔杰座 魔术师 礼帽 白鸽 舞台 梦想','101833 382454 8e4869')
p('1303 0L778 841H1640L1425 0',W,o=.066)
drape()
p('-30 774Q750 710 1650 752V915H-30','$shade')
for j in range(5):e(1150,792,510-j*77,'ffb878',.08,85-j*12)
g(1154,581,1,-10)
p('-149 0 L-123 165 Q-109 221 108 174 L147 0','$shade',G,3)
p('-142 16Q0 76 142 19 L134 69 Q0 110 -135 68','$red',G,2)
e(0,0,214,D,d=54,s=G,w=4);e(0,-5,142,'9b507a',d=33,s=G,w=2)
line(-173,119,233,-96,D,18);line(176,-66,233,-96,W,17);line(-173,119,-137,101,'$gold',17)
end()
e(1150,488,308,'$shine',.7)
for j in range(4):
 p(f'{1035+15*j} 573 C1454 347 786 476 {1170+j*21} 188',None,G,2,.55)
dust(1155,395,134,123,228)
for X,Y,K,T in [(1095,425,.68,-14),(1296,283,.93,21),(1059,151,.46,-33)]:
 g(X,Y,K,T)
 p('-20 -5Q-56 -45 -74 -125 Q-21 -88 6 -22L16 -9','$pearl')
 p('-49 9 L-137 -4 Q-130 45 -106 62L-47 27 Q6 48 42 -4 Q52 -20 81 -15 Q64 -38 43 -28L21 -18Q-52 -37 -125 -118 Q-126 -93 -109 -74L-139 -94Q-135 -69 -111 -58L-131 -65Q-121 -34 -94 -28Q-105 -25 -113 -29Q-83 3 -49 9',W)
 e(56,-22,2,D);end()
done()
# 01
start('红瓦城堡的第一缕晨雾','梦幻 城堡 公主 童话 浪漫 雾','b5d8e1 fff3d2 f89f7e',True)
e(1110,377,295,'$shine');e(1110,377,177,W)
clouds(475);hills(638,'b291a4',109);hills(706,'6c7f90',72)
p('-40 760Q518 546 1190 563L1190 700Q728 645 -40 858','926a6c')
for j in range(9):
 g(56+117*j,721-j*16+j*j*.13)
 p('0 0L0 206H24V53Q68 -17 107 53L107 200H131V-18','9c7571');end()
p('830 921L929 683L1068 521L1375 493L1640 674V953','$shade')
def tower(x,y,h,w,roof=R):
 g(x,y)
 a(-w,0,w*2,h,'$pearl');a(-w,0,w*.93,h,W,o=.43)
 for j in range(2,int(h/23),2):
  for i in (-1,1):
   a(w*i*.5-5,j*23-8,10,23,B,rr=5)
 a(-w-6,-5,w*2+12,21,'c99c79',P,1)
 for i in range(6):a(-w-5+i*(2*w+10)/6,-14,7,13,G)
 if roof:
  p(f'{-w-12} -6Q-15 {-w*.65} 0 {-w*2.8}Q15 {-w*.65} {w+12} -6Z',roof)
  poly([(-w-12,-6),(0,-2.8*w),(-.29*w,-6)],W,o=.25)
  flag(0,-w*2.8,.53)
 end()
for x,y,h,w in [(1143,310,276,46),(1340,329,276,36),(1254,230,335,49),(1293,386,199,47),(1098,401,210,43),(1170,431,144,61),(1379,453,194,31),(1014,495,175,39)]:
 tower(x,y,h,w)
for i in range(112):
 x=u(800,1630);Y=555+abs(x-1230)*.45+u(0,135)
 pine(x,Y,u(.35,1.28),pick([B,'3a6869','325661']))
clouds(724,W,.23);field(836,'235263','a1b88c')
for i in range(7):bird(u(865,1030),u(330,466),u(.19,.42),u(-16,13),P)
done()
# 02
start('暮色里的流动马戏团','园游会 乔克叔叔 马戏团 气球 嘉年华','9aced9 fde3bd f59578',True)
clouds(578);hills(682,'ac8d98',62);hills(735,'51898e')
def tent(x,y,k):
 g(x,y,k);flag(0,-400,1.3)
 for j in range(-6,6):
  X=j*51;f=R if j%2 else W
  a(X,-151,52,158,f);a(X+21,-148,31,147,P,o=.08)
  p(f'0 -413Q{X*.65} -201 {X-8} -160Q{X+24} -87 {X+55} -160 Q{(X+51)*.65} -201 0 -413',f,'cb9465',1)
  glow(X+24,-133,4)
 p('0 -154Q-19 -61 -93 4H92Q24 -48 0 -154',D,G,4)
 for j in (-1,1):line(306*j,-157,384*j,15,P,1.8)
 end()
tent(1485,701,.62);tent(780,739,.47);tent(1191,741,.96);tent(1604,805,.8)
for i in range(3):
 g(866+i*305,229-i*42,.83,2-i*5)
 p('0 0Q170 173 380 0',None,P,2)
 for j in range(15):
  t=j/15;X=340*t+40*t*t;Y=346*t*(1-t)
  poly([(X,Y),(X+19,Y+16*(1-t*2)),(X+9,Y+34)],pick([R,W,M,G]))
 end()
field(758,'305766','7da785')
for i in range(22):
 x=u(42,1550);y=u(786,885)
 g(x,y,.63+i%4*.14,i%5-2)
 line(-7,3,1,-23,D,5);line(5,3,2,-24,D,5);e(0,-45,6,D)
 p('-6 -39Q-2 -42 5 -39L10 -15H-11Z',[D,P,B][i%3])
 line(-4,-36,-10,-23,D,3);line(4,-37,16,-23-i%5*4,D,3);end()
for i in range(10):
 x=u(848,989);y=u(401,560);line(920,793,x,y,P,1);e(x,y,22,pick([R,W,M,'ef9058']),1,29);e(x-8,y-13,4,W,.61,9)
done()
# 03
start('河畔摩天轮亮灯时','园游会 摩天轮 灯火 约会 夜景','0d1c3c 34336b db6e7a ffbb7d')
e(1199,387,401,'$shine',.32)
for i in range(99):
 x=u(-15,1640);y=u(583,700);a(x,y,39,716-y,pick([P,D,B]))
 for j in range(4):a(x+8+j*7,y+18,3,6,G)
g(1186,385)
for b in [42,98,219,231,245,266]:
 e(0,0,b,None,s=G if b>230 else R,w=3)
for j in range(30):
 t=j*12
 g(0,0,1,t);line(0,0,0,-265,'e7a3a4',2);line(0,-266,57,-225,G,2)
 for k in range(7):glow(0,-65-31*k,2.6)
 g(0,-265,1,-t);a(-17,2,34,32,R,G,1,rr=7);a(-13,6,26,14,W,rr=3);line(0,5,0,21,P,2);end();end()
for x in [-169,169]:
 line(0,0,x,355,D,28);line(0,0,x,355,G,3)
e(0,0,41,'$red',s=G,w=4);star(0,0,28)
end()
a(0,698,1600,34,D)
for j in range(93):glow(j*18,705,2.8)
water(723,'$shade',1184)
p('-10 907V822Q235 783 484 904',D)
for j in range(7):line(j*64,833,j*64,771+j*j*1.4,D,8)
p('0 771Q190 770 400 824',None,D,9)
done()
# 04
start('旋转木马的金色鬃毛','园游会 木马 约会 爱情 童话','ffd9bc fff3ca e98972',True)
clouds(593)
p('-10 750 C700 810 1018 744 1620 674V951H-10','8c475e')
for j in range(33):
 line(j*65,910,1210+(j*65-1210)*.83,759,'f1b88e',2,.7)
e(1268,748,543,'$red',d=78,s=G,w=11)
e(1268,715,544,'$gold',d=64,s=W,w=6)
for j in range(51):glow(1268+536*cos(pi*j/50),748+73*sin(pi*j/50),4)
for j in range(5):
 x=909+j*162;a(x,-6,13,730,'$gold',P,1)
 for i in range(18):line(x,i*40+6,x+12,i*40-5,P,3,.57)
for j in range(7):
 x=830+j*121
 p(f'{x} -8h121v142q-60 103 -121 0Z','$red' if j%2==0 else '$pearl',G,3)
 for i in range(10):
  t=i/10;glow(x+t*121,126+181*t*(1-t),4)
 star(x+60,104,28,W)
a(835,4,861,39,'$gold',P,4)
def horse(x,y,k,t):
 g(x,y,k,t)
 p('-84 0 Q-165 -48 -188 19 T-269 131 Q-205 135 -186 118 L-213 139 Q-115 133 -121 50 Q-120 11 -84 23','$red',G,4)
 p('-74 3Q-118 46 -73 87L-154 111L-165 143L-40 119L-9 49L62 4L134 -14L155 78L176 72L162 -44L69 -66','$pearl',P,3)
 p('-72 61 L-106 127 Q-116 147 -179 174L-167 197Q-100 182 -73 158L-18 66Q68 68 92 2L151 -70L200 -2L218 -20L171 -111L144 -111L91 -89Q86 -145 131 -174Q131 -133 194 -129Q225 -137 206 -164L152 -222L145 -268L117 -238Q48 -245 12 -122Q7 -65 -41 -52Q-145 -85 -136 21Q-126 61 -72 61',W,P,4)
 p('132 -229 Q56 -269 0 -198Q-47 -125 -128 -146Q-104 -115 -62 -113L-94 -98Q-55 -75 -38 -91L-62 -63Q20 -69 51 -157Q70 -212 132 -229','$gold',P,3)
 for j in range(5):p(f'102 -233Q44 {-223+j*10} 18 {-166+10*j}T-76 {-126+11*j}',None,R,3)
 p('-113 -44Q-89 56 0 26L29 -65Q-33 -34 -113 -44','$red',P,3)
 p('-110 -52 Q-55 -23 25 -72',None,'$gold',11)
 star(-50,-13,17)
 p('132 -223L105 -184Q65 -101 -99 -48M177 -185L158 -137M66 -144L114 -89',None,R,9)
 e(142,-201,5,D);e(192,-154,4,P);e(97,-119,14,R,s=G,w=4)
 for X,Y,T in [(-172,185,-21),(-156,127,-5),(210,-10,49),(166,74,77)]:
  g(X,Y,1,T);a(-12,-12,24,24,B,G,2,rr=4);end()
 end()
horse(1174,500,1.04,-4)
a(1142,195,16,219,'$gold',P,1);a(1142,568,16,200,'$gold',P,1)
dust(1210,390,255,140)
done()
# 05
start('时光机的星光回廊','时光机 逆时针 魔法 星空 回忆','0c162d 193c52 377d8d')
grad('portal','fff1ae','fb9874','7e4873','1d2c55',rad=True)
g(1195,403)
e(0,0,342,'$portal')
def gear(x,y,b,n):
 g(x,y,b/100)
 for j in range(n):
  g(0,0,1,360*j/n);a(-7,-109,14,16,'$gold');end()
 for j in range(6):
  g(0,0,1,j*60);line(0,0,0,90,'$gold',10);end()
 for rad,sw in [(89,17),(21,7),(74,2),(98,3)]:e(0,0,rad,None,s='$gold',w=sw)
 e(0,0,9,G)
 end()
for i in range(6):
 e(0,0,335-11*i,None,s='$gold' if i%2 else D,w=7)
for j in range(120):
 g(0,0,1,3*j);line(0,-325,0,-289 if j%5==0 else -314,G,4 if j%5==0 else 2);end()
for i in range(340):
 t=i*.052;z=258*math.exp(-.15*t);X=z*cos(t);Y=z*sin(t)
 g(X,Y,1,t*180/pi-8);a(-z*.076,-z*.035,z*.152,z*.06,'$gold',D,.7,rr=1);end()
p('-24 20L125 -191L9 8L-108 -77Z',D,G,2)
glow(0,0,12)
end()
p("1150 604L1243 604Q1373 756 1161 909H458Z",D)
for j in range(14):
 y=598+j*21;x=1194-1.8*j*j;w=98+j*42
 a(x-w/2,y,w,24,'$shade',G,1);a(x-w/2-5,y,w+10,5,'$gold')
p('-12 653Q448 710 765 612L569 940H-10',D)
p('1602 518Q1403 647 1322 944H1612',D)
for vals in [(980,604,83,24),(856,620,53,16),(1430,542,66,18),(1512,674,94,24),(306,822,109,24),(57,750,135,28)]:gear(*vals)
dust(995,478,310,184,280)
done()
# 06
start('旅行箱里的环球漫游','说走就走 旅行 全世界 巴黎 远方','addce1 fff2cf f4c494',True)
clouds(534)
hills(697,'7998a1',83);water(732,'81b6b6',1280)
p('-10 856L1608 712V931H-10','a26956')
for j in range(19):line(112*j-81,924,100*j,855-j*8,'543d4a',3)
p('846 654L876 408Q888 370 932 367L1445 351Q1510 349 1519 395L1552 664','$red',P,10)
a(904,395,585,231,'f3b88a',G,6,rr=32)
for i in range(35):
 x=u(886,1490);y=u(461,615)
 a(x,y,46,668-y,pick([R,M,B,'d58361','ffe8bc']))
 for j in range(3):
  for k in range(6):a(x+6+13*j,y+12+20*k,5,11,pick([G,W,B]))
g(1135,590)
p('-150 0Q-38 -114 -5 -436H6Q36 -120 150 0H98Q-3 -169 -98 0Z',B,P,4)
for j in range(15):
 y=-379+20*j;w=14+j*j*.38
 poly([(-w,y),(w,y),(-w-5,y+19)],None,G,1.7)
for y,w in [(-200,77),(-107,118),(-362,33)]:a(-w,y,w*2,14,P,G,2)
line(0,-431,0,-468,B,4);end()
g(1370,533)
a(-63,-166,126,180,W,P,2);e(0,-165,76,M,d=91,s=G,w=3)
a(-78,-161,156,32,'$gold')
for j in range(-2,3):a(24*j-8,-122,16,103,B,rr=7)
a(-12,-284,24,37,G);e(0,-284,10,P)
end()
p('866 610L1516 587L1476 780L910 821Z','$red',P,8)
p('876 647L1503 621M890 792L1476 756',None,G,5)
for x in (965,1398):
 g(x,614-(x-965)*.061,1,(x-1160)*.019);a(-22,-7,44,191,'$gold',P,3);a(-25,42,50,43,P,G,5,rr=8);end()
p('1093 655V708L1275 700V648',None,P,22)
for j in range(5):bird(872+j*31,218+40*sin(j*1.2),.36,-14)
done()
# 07
start('海盗船驶向朝霞','水手怕水 海盗 水手 航海 冒险 自由','c5d9df f9e9c8 fa9469',True)
e(1264,390,236,W);clouds(458,W,.59)
hills(619,'9a8590',80);water(645,'428696',1110)
g(1195,612,1,-6)
for x,h,w in [(-145,393,136),(22,514,189),(209,364,145)]:
 line(x,50,x,-h,P,10)
 flag(x,-h,1,f=D)
 for X in [-291,293]:line(x,-h,X,0,P,1.6)
 for j in range(3):
  y=-h+34+j*(h-98)/3;b=w*(.68+j*.18)/2;H=(h-98)/3
  g(x,y)
  p(f'{-b} 0Q{-b+35} {H*.5} {-b-17} {H-5}Q0 {H-39} {b+27} {H+3}Q{b+45} {H*.7} {b} 0Z',W if j!=1 else '$pearl',P,2)
  line(-b-15,0,b+17,0,P,6)
  for i in range(5):
   X=(i-2)*b/2.6
   p(f'{X} 0q33 {H*.62} 4 {H-20}',None,'bb8059',1,.72)
  end()
p('-338 -72Q-44 20 315 -61L219 92Q17 134 -220 80Z','$shade',P,6)
p('-310 -41Q-21 38 292 -29M-249 42Q-20 100 243 46',None,G,6)
for j in range(-7,8):
 x=34*j;e(x,39-x*x*.00071,7,G)
line(-385,-128,-226,11,P,8)
p('-372 -126L-178 -337Q-244 -218 -182 -80Z',W,P,2)
end()
for j in range(11):
 y=689+24*j
 p(f'-40 {y}'+''.join(f'q60 {-u(17,44):.1f} 120 0t120 0' for i in range(7))+'v201H-40',pick(['306778','194960','2f7987']),W,2)
 for i in range(19):
  x=u(-20,1600);p(f'{x} {y+13}q30 -12 61 2',None,W,1.4,.54)
for j in range(7):bird(u(876,1040),u(161,320),u(.2,.55),u(-20,15),B)
done()
# 08
start('云端寄来的风','告白气球 天空 浪漫 热气球 云海','a8d8e8 ffe9cc e4a098',True)
e(1254,371,330,W,.57)
clouds(459);hills(704,'a8949e',82);clouds(640,W,.85,1.5)
def balloon(x,y,k,t,cols):
 g(x,y,k,t)
 for j in range(12):
  v=cos(j*pi/12);z=cos((j+1)*pi/12)
  p(f'0 -222 C{v*164} -222 {v*251} -68 {v*181} 69 Q{v*149} 131 {v*47} 222 H{z*47} Q{z*149} 131 {z*181} 69 C{z*251} -68 {z*164} -222 0 -222',cols[j%len(cols)],P,1)
  X=v*182;Y=z*182
  p(f'{X} 61 Q{(X+Y)*.5} 136 {Y} 61',None,G,4)
  e(X,61,6,G)
 a(-48,212,96,17,P,G,4)
 for j in range(-2,3):line(j*22,224,j*17,287,P,3)
 a(-37,277,74,55,'$gold',P,3,rr=10)
 for j in range(4):line(-34,282+j*11,34,282+j*11,'b87556',2)
 a(-42,272,84,13,P,G,2)
 end()
balloon(1476,516,.37,9,[M,W,G]);balloon(916,471,.25,-5,[P,W]);balloon(1200,330,1,4,[R,W,'e57f50',G])
for j in range(8):bird(u(851,1472),u(590,701),u(.24,.56),u(-19,24),P)
clouds(779,W,.84,1.44)
done()
# 09
start('月光下的琴键长桥','夜曲 钢琴 琴伤 浪漫 音乐 月光','081638 293761 a77299')
e(1223,328,315,'$shine',.73);e(1223,328,183,W)
clouds(565,'d5afd1',.29);hills(759,'383154',100);water(767,D,1276)
def keys(t):
 return (1217-1150*t*t+246*sin(2*pi*t),397+545*t,19+462*t*t)
for j in range(48):
 t=(j/48)**1.42;X,Y,b=keys(t);x,y,z=keys(((j+1)/48)**1.42)
 poly([(X-b,Y),(X+b,Y),(x+z,y+11),(x-z,y+11)],P)
 poly([(X-b,Y),(X+b,Y),(x+z,y),(x-z,y)],W if j%2 else 'ebc1ad',D,1.2)
 if j%7 not in [0,3]:
  poly([(X+b*.27,Y),(X+b,Y),(x+z,y-2),(x+z*.17,y-2)],D)
dust(1270,480,170,116,233)
for j in range(9):bird(953+j*68,264+87*sin(j*.76),.31+j*.026,21-j*4,D)
done()
# 10
start('在弯月下荡秋千','星晴 浪漫 秋千 星星 月亮 陪伴','111737 392e5e 945882')
grad('moon','fffbea','fadd99','ffa881')
e(1191,311,395,'$shine',.28)
p('1369 106A253 253 0 1 0 1432 428 A218 218 0 1 1 1369 106','$moon',W,3)
for j in range(36):
 t=u(2.11,4.55);b=u(198,237)
 e(1191+cos(t)*b,316+sin(t)*b,u(2,7),'e0ab73',.23)
for x,y in [(1409,90),(1230,190),(900,187),(1500,309),(1012,112),(1463,234),(1373,389),(889,479)]:
 line(x,-2,x,y,'efc5a2',1.7,.72);star(x,y,17,W);e(x,y,51,'$shine',.53)
dust(1224,331,180,141)
clouds(636,'fbb89d',.39,1.5);hills(763,'54426d',71);hills(812,D,44)
g(1214,676,1,-8)
for x in [-79,79]:
 line(x,-157,x,5,G,4)
 for j in range(8):e(x,-j*19,3,W)
a(-91,0,182,11,D,G,2,rr=5)
def cat(x,y,k):
 g(x,y,k)
 p('-31 0 Q-52 -45 -19 -68 Q-37 -80 -32 -116 L-13 -99 Q0 -103 14 -99 L32 -116 Q38 -81 22 -68 Q54 -16 31 0',D,G,1)
 p('27 -9Q72 19 45 48Q15 74 16 40',None,D,11)
 p('-19 -69 Q0 -60 24 -69',None,R,7)
 end()
cat(-29,0,.91);cat(31,0,.66)
end()
clouds(841,'7e6ca3',.67,1.4)
done()
# 11
start('翻开森林的那一页','床边故事 童话 故事书 森林 鹿','e6ebb7 fff8d2 e3af74',True)
e(1248,346,237,W)
hills(672,'adba89',69);field(746,'397875','93b689')
for j in range(12):
 g(1158,734-j*4,1+j*.007)
 p('-415 -18 Q-225 -113 0 -15Q223 -113 396 -24L290 -218Q140 -249 0 -180Q-87 -263 -295 -226Z',P if j<2 else W,'bb8768',2)
 end()
g(1158,690)
p('-424 -31L-314 -222Q-143 -288 0 -163Q174 -291 319 -237L420 -30Q159 -147 0 -3Q-206 -152 -424 -31Z',W,'c18560',4)
line(0,-163,0,-7,'c18560',2)
p('3 -24Q30 31 49 108L83 64L119 99Q112 36 26 -42',R)
end()
for j in range(49):
 X=u(913,1464)
 if 1090<X<1245:X+=184
 pine(X,548+u(-35,50),u(.6,2.8),pick(['6b9a82','428376','385c61','9bb36b']))
g(1194,526,1.12)
p('-99 -199C-82 -131 -81 -69 -45 -69Q-3 -59 37 -67Q90 -76 81 -28L68 9L99 52L109 103H94L79 57L44 32L20 -8Q-9 6 -49 -3L-57 43L-74 111H-85L-80 49L-86 -12Q-113 -42 -112 -84L-123 -163L-165 -166Q-179 -171 -176 -182L-139 -207L-136 -230L-117 -214L-81 -228Z','d7814f',P,2)
p('-103 -187 Q-107 -80 -75 -57L-94 -17Q-131 -95 -119 -176Z',W)
p('62 -58L102 -89Q112 -65 78 -42M45 7L65 104H50L33 19M-46 -4L-18 101H-30L-67 -3','ad6550')
for i in range(14):e(u(-47,46),u(-54,-23),u(1.5,3),W)
e(-140,-193,3,D);e(-175,-180,4,D)
for j in [-1,1]:
 g(-116,-212,1,j*31)
 p('0 0Q-14 -62 12 -105 M-3 -34L-31 -66V-87M1 -65L31 -90V-114',None,'8e5340',5)
 end()
end()
for j in range(36):
 x=u(864,1557);y=u(199,430)
 g(x,y,u(.42,1.21),u(-36,36));p('-2 0Q-28 -6 -18 -21Q-2 -22 0 -4Q12 -24 21 -13Q22 3 -2 0',pick([R,W,'e1ad3f']));end()
done()
# 12
start('鲸鱼驮着一座夜城','漂流 梦 星空 鲸鱼 蒸汽 远方','101f39 174e69 3e8ca1')
e(1297,379,335,'$shine',.34)
for i in range(10):
 p(f'0 {640+i*22} Q670 {530+i*44} 1630 {706+i*9}',None,'95e1d2',2,.24)
clouds(719,'afc8e7',.19,1.6)
for j in range(32):
 x=u(951,1249);y=u(231,413)
 a(x,y,32,468-y,pick([D,P,B,M]),G,.8)
 poly([(x-2,y),(x+16,y-u(12,57)),(x+34,y)],pick([R,'916474']),G,1)
 for m in range(2):
  for i in range(int((451-y)/21)):a(x+5+m*14,y+6+i*21,5,11,pick([G,W,B]))
g(1110,466)
grad('blue','559caa','224966','272344')
p('-241 -19C-191 -130 -69 -89 91 -38Q337 34 384 -122Q295 -120 268 -215Q349 -217 397 -159Q407 -244 490 -266Q496 -156 426 -131Q384 163 89 203C-153 236 -308 131 -241 -19','$blue',G,3)
p('-253 56Q-197 142 57 128Q224 130 344 53Q222 200 83 203Q-197 250 -253 56','$pearl',G,3)
for j in range(8):
 p(f'-244 79Q-156 {222-j*12} 88 {201-j*9}Q216 {193-j*11} 319 {83-j*4}',None,P,1.5,.8)
p('28 85Q175 75 241 237Q100 252 6 127','$blue',G,3)
for j in range(4):
 p(f'57 {103+j*12}Q151 {115+j*23} 221 227',None,G,1.4,.7)
e(-167,11,15,D,s=G,w=3);e(-162,7,4,W)
for x,y,b in [(-55,33,47),(13,11,25),(94,36,38),(159,31,21)]:gear(x,y,b,14)
end()
dust(1212,456,230,207,230)
for j in range(30):
 x=u(27,1523);y=u(655,923)
 e(x,y,u(3,23),None,s=G,o=.39)
clouds(865,'95bcde',.31)
done()
# 13
start('玻璃球里下雪了','圣诞星 雪花 水晶球 屋顶 冬天','131833 3e355a 775374')
a(0,749,1600,170,'$shade')
for i in range(92):
 x=u(-20,1620);y=u(764,917);line(x,y,x+u(44,245),y-4,G,1.5,.16)
grad('glass','f1d5be','8487ac','324968',rad=True)
e(1191,402,308,'$glass',1,s=G,w=4)
e(1295,257,61,W);e(1295,257,143,'$shine')
for j in range(37):
 x=u(932,1454);y=540+u(-30,49)-abs(x-1191)*.15
 pine(x,y,min(u(.63,2.1),(1.2-abs(x-1191)/300)*4),pick(['406584',B,'62889d']))
p('904 502Q1021 458 1214 525Q1337 536 1478 507A307 307 0 0 1 904 502',W)
g(1183,518)
a(-107,-109,224,109,R,P,3)
a(61,-212,31,106,R)
p('-115 -110L-24 -222L137 -106Z','653653')
p('-121 -102L-25 -218L136 -102',None,W,19)
p('-125 -99L-31 -204L52 -108V8H-125Z','a85657',P,3)
p('-131 -104L-31 -216L59 -103',None,W,12)
a(-52,-63,39,68,P,G,2)
for x,y in [(-94,-52),(14,-52),(85,-52),(-32,-133)]:
 glow(x,y,17);line(x-15,y,x+15,y,P,3);line(x,y-15,x,y+15,P,3)
for j in range(13):
 e(75+27*sin(j*.49),-232-11*j,j*1.3+8,W,.26)
end()
for i in range(213):
 t=u(0,pi*2);b=293*sqrt(u(0,1));e(1191+b*cos(t),402+b*sin(t),u(1,4.6),W,.74)
p('925 356A272 272 0 0 1 1151 132',None,W,19,.31)
p('933 285A289 289 0 0 1 1115 124M1472 341Q1493 450 1432 518',None,W,4,.77)
p('994 625H1391L1461 783Q1185 863 921 783Z','$red',G,5)
for y,b in [(642,202),(760,258),(781,266)]:e(1191,y,b,'$gold',d=21,s=P,w=2)
for j in range(12):star(995+36*j,696,10)
for j in range(40):
 x=u(-20,1600);y=u(789,891);e(x,y,u(3,11),'$shine',.6);star(x,y,u(2,7))
done()
# 14
start('追星人的黄铜望远镜','星晴 宇宙 星空 望远镜 探索','071833 173b59 74557a')
grad('saturn','ffcb8e','e58975','8c4d6d')
g(1032,197,1,-19)
e(0,0,171,'$shine',.44)
e(0,0,147,None,d=27,s=G,w=5)
e(0,0,86,'$saturn')
for i in [-4,-2,-1,2,3,4]:
 y=i*15;b=sqrt(86*86-y*y)
 p(f'{-b} {y}Q0 {y+15} {b} {y}',None,G,3,.42)
for j in range(4):
 b=141-6*j
 p(f'{-b} 0Q0 {53-j*3} {b} 0',None,W,4)
end()
for j in range(6):
 x=868+j*110;y=349+sin(j*3.5)*67;star(x,y,9)
 if j:line(X,Y,x,y,W,1,.33)
 X,Y=x,y
dust(1234,243,220,118,250)
hills(658,'545271',86);hills(718,'353855',47)
for j in range(115):
 x=u(-19,1613);pine(x,u(739,820),u(.3,1.74),D)
p('-15 853L1610 731V922H-15','$shade',G,2)
for j in range(22):
 x=81*j;line(x,919,x+28,853-6*j,'795a6c',1.5)
g(1246,513)
for j,k in [(-1,307),(1,291),(.14,363)]:
 X=j*164
 line(0,0,X,k,P,29);line(-6,3,X-6,k,'d28457',15)
 line(X*.75,k*.75,X*.82,k*.82,G,28);e(X,k,14,D)
line(-123,232,131,219,G,6)
line(0,0,0,-103,'eeb76c',26)
e(0,0,37,'$gold',s=P,w=3);e(0,0,16,B,s=W,w=2)
g(2,-61,1,36)
grad('tube','473349','e7975a','fff3bb','c67946','582f40')
a(-205,-48,403,96,'$tube',P,3)
a(160,-32,91,64,'$shade',G,3)
a(246,-18,66,36,'$tube',P,3)
for j in [-185,-141,-15,86,149,243,303]:
 h=112 if j<160 else 61
 a(j-7,-h/2,16,h,'$gold',P,3,rr=3)
e(-205,0,23,'$shade',d=64,s=G,w=8)
e(-210,-17,7,W,.73,21);end()
gear(0,0,39,15)
end()
done()
# 15
start('悬在晴空的风车岛','乌克丽丽 风车 旅行 天空 自由','a7d9e0 fceec5 ffaa7c',True)
clouds(567,W,.53,1.55)
hills(745,'83909c',132);hills(842,'577783',101)
clouds(791,W,.74,1.3)
g(1200,495)
p('-333 14L-236 88L-192 77L-84 226L-41 189L7 289L90 144L107 166L147 92L194 107L240 48L322 8Z','$shade')
for j in range(18):
 x=u(-227,211);Y=(1-abs(x)/300)*u(114,266)
 poly([(x,6),(x+u(-34,40),Y),(x+42,8)],pick(['57465c','716075','8e6b70',P]),o=.79)
e(0,3,326,'458374',d=47)
for i in range(204):
 x=u(-312,312);y=u(-18,27)*(1-abs(x)/321)
 e(x,y,u(5,21),pick(['426958','678a57','8fad69','a0af58']),d=u(6,21))
 if i%6==0:
  p(f'{x} {y}q-21 41 5 {u(34,95)}',None,'70985b',4)
for j in range(16):
 x=pick([-1,1])*u(128,263);pine(x,u(-15,11),u(.5,1.42),pick([B,M,'326354']))
p('-104 0L-53 -241H58L101 0Z','$pearl',P,3)
p('-79 -224L0 -316L77 -224Z','$red',P,3)
a(-17,-61,34,61,B,rr=12)
for j in (-1,1):a(48*j-10,-120,21,34,B,W,3,rr=5)
g(0,-221,1,28)
for j in range(4):
 g(0,0,1,90*j)
 line(0,0,227,0,P,9)
 p('45 0 L72 -41L220 -58L221 0Z',W,R,4)
 for i in range(8):line(81+i*19,0,81+i*19,-41-i*2,R,2)
 end()
e(0,0,22,R,s=G,w=5);end()
for j in range(41):e(u(-253,253),u(-12,27),u(1.5,5),pick([W,R,G]))
end()
for j in range(8):bird(u(864,1420),u(592,730),u(.3,.68),u(-23,14),P)
done()
# 16
start('纸鹤携灯渡河','许愿 灯笼 纸鹤 梦境 祝福','1b2042 492c57 ad4f61')
hills(614,'653455',62);hills(678,'42284c',49);water(715,'$shade',1267)
for j in range(12):
 x=j*167
 p(f'{x-49} 733v-91h192v92h-31q-58 -113 -130 0Z',D)
 a(x-50,628,190,21,P,G,1)
 glow(x-31,621,6)
def lantern(x,y,k):
 g(x,y,k)
 e(0,0,90,'$shine',.69)
 p('-23 -33Q-44 0 -23 33H23Q44 0 23 -33Z','$red',G,2)
 for i in (-2,-1,1,2):
  p(f'{i*7} -33 Q{i*18} 0 {i*7} 33',None,G,1)
 a(-20,-38,40,8,G);a(-20,30,40,8,G)
 glow(0,0,7);line(0,39,0,81,G,3);a(-4,59,8,29,R)
 end()
for j in range(37):
 x=u(863,1608);y=u(53,627)
 if abs(x-1162)>218 or y>460 or y<177:lantern(x,y,u(.18,.67))
for j in range(13):lantern(u(34,1602),u(752,923),u(.28,.59))
g(1190,342,1,-6)
p('-107 -42L-164 -235L90 -78L34 62Z','$pearl',W,2)
p('5 32L273 -29L61 111L-111 20Z',W,G,2)
p('-57 75L-209 -129L-282 -49L-209 -80L-119 67L22 114Z',W)
p('-209 -129L-119 67L-55 75Z','c89594')
p('6 99L-117 -2L239 -245L146 -58Z',W)
p('6 99L239 -245L146 -58Z','edbaa0')
p('-100 -6L8 97L-41 119Z','d78981')
line(-42,119,-62,155,G,3);lantern(-62,188,1.32)
end()
dust(1244,356,201,147,182)
done()
# 17
start('王后花园的白骑士','将军 棋局 花园 骑士 勇气','bedcd9 f7ebc8 e8a37b',True)
e(1205,319,246,W,.8);clouds(498)
hills(641,'9ca29b',74)
for x in [882,1006,1380,1494,1581]:
 a(x-20,276,40,384,'$pearl');e(x,276,23,'$gold')
 a(x-25,274,50,21,W);a(x-31,621,62,42,G)
 for j in range(5):line(x+j*6-15,310,x+j*6-15,619,'ac7c71',2)
for i in range(291):
 x=u(-55,1673);y=656+u(-45,68)
 e(x,y,u(15,48),pick([M,B,'64857a']))
 if i%3==0:e(x,y,u(3,12),pick([W,R,'f4957b']))
a(0,688,1600,242,W)
def tile(i,j):return 962+i*(95+29*j),688+20*j+6.1*j*j
for j in range(6):
 for i in range(-14,12,2):
  d=i+j%2;poly([tile(d,j),tile(d+1,j),tile(d+1,j+1),tile(d,j+1)],B)
def base(x,y,k):
 g(x,y,k)
 e(0,0,180,P,.38,32)
 p('-148 -5Q-146 -44 -110 -47L-92 -112H91L114 -48Q144 -45 148 -5Q16 46 -148 -5Z','$pearl',P,4)
 for y,b in [(-39,119),(-105,111)]:e(0,y,b,'$gold',d=22,s=P,w=3)
 end()
for x,y,k in [(872,698,.47),(1467,695,.64)]:
 g(x,y,k)
 p('-91 -113Q-24 -192 -51 -279H51Q24 -192 91 -113Z','$pearl',P,4)
 e(0,-293,81,'$pearl',s=P,w=4);a(-66,-243,132,27,'$gold',P,3,rr=12);end()
 base(x,y,k)
g(1181,781)
p('-113 -112Q-93 -218 -18 -311L-56 -348Q-75 -297 -150 -266Q-205 -254 -216 -318L-129 -470L-107 -562L-65 -511Q141 -483 144 -251L94 -112Z','$pearl',P,5)
p('-69 -501Q74 -428 69 -250L29 -131H101L168 -219L137 -224L172 -254L143 -266L166 -316L137 -304L144 -373L112 -360L108 -427L85 -407Q28 -518 -69 -501Z','$gold',P,3)
for j in range(5):
 p(f'-53 -486Q{113+j*20} {-376-j*16} {55+j*14} {-157-j*13}',None,P,2,.48)
p('-118 -455Q-156 -357 -209 -312L-203 -304L-98 -388L-66 -464L-96 -518Z',W)
p('-125 -437L-18 -311Q-54 -254 -186 -348',None,R,11)
p('-102 -425L-64 -433Q-72 -407 -102 -425',P)
e(-185,-315,6,P);e(-35,-333,15,'$gold',s=P,w=3)
end()
base(1181,781,1)
for i in range(70):
 x=u(-34,1680);y=u(716,951)
 if abs(x-1190)>169:
  g(x,y,u(.38,1.15),u(-160,160));p('0 0Q-32 2 -23 -19Q-4 -27 0 0',R);end()
done()
assert len(docs)==len(set(i['title'] for i in docs))==18
(O/'index.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2))
