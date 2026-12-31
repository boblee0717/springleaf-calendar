"""朝夕画历 · 风物。所有绘画以 SVG 路径和局部坐标生成。"""
from math import sin,cos,pi,radians,hypot,atan2
from pathlib import Path
import json,random
out=Path('build/art/china')
out.mkdir(exist_ok=True,parents=True)
collection=[
 ('天青瓶里一枝春','青花瓷 梅花 烟雨 江南'),
 ('南窗写竹','兰亭序 画卷 墨香 毛笔'),
 ('月满七弦','发如雪 古琴 月夜 竹影'),
 ('菱镜照海棠','红颜如霜 铜镜 梳妆 芍药'),
 ('燕过千山折扇开','千里之外 燕子 山水 折扇'),
 ('一炉松烟半卷书','兰亭序 竹简 香炉 读书'),
 ('伞下石桥雨','烟花易冷 纸伞 江南 雨巷'),
 ('团扇戏鱼','锦鲤 荷塘 团扇 夏天 七里香'),
 ('檐角灯市','东风破 上元 灯笼 夜色'),
 ('桂庭烹茶','爷爷泡的茶 茶壶 柿子 秋日'),
 ('纸鸢乘风','风筝 晴天 儿时 春风'),
 ('松间落子','棋局 松树 山岚 兰亭序'),
 ('双绦系白玉','玉佩 流苏 如意 中国风'),
 ('桂花笼中雀','稻香 鸟笼 金桂 早晨'),
 ('琵琶弦上落花声','东风破 琵琶 飘带 桃花'),
 ('绣绷里的春日','花海 刺绣 蝴蝶 丝线'),
 ('云鹤绕屏山','千里之外 屏风 白鹤 松云'),
 ('灯下家书','烛光 信笺 夜曲 思念 家乡')]
nights={2,8,12,17}
ink='403330'; tea='8b4932'; gold='efbb69'; cream='fff6db'; red='b9372c'; jade='478279'; blue='245184'; dark='252934'; nil='none'
def col(c):return c if c=='none' or c.startswith('url') else '#'+c
def grad(cols,vertical=0,rad=0):
 i='c'+str(len(defs))
 tag='radialGradient' if rad else 'linearGradient'
 t='cx="50%" cy="50%" r="50%"' if rad else f'x2="{1-vertical}" y2="{vertical}"'
 stops=cols.split()
 defs.append(f'<{tag} id="{i}" {t}>'+''.join(f'<stop offset="{k/(len(stops)-1):.3f}" stop-color="#{v[:6]}" stop-opacity="{float(v[7:] or 1)}"/>' for k,v in enumerate(stops))+f'</{tag}>')
 return 'url(#'+i+')'
def style(c,s,w,a):
 return f'fill="{col(c)}" stroke="{col(s)}" stroke-width="{w}" opacity="{a}"'
def p(d,c=nil,s=nil,w=1,a=1):add(f'<path d="{d}" {style(c,s,w,a)}/>')
def l(d,s,w=1,a=1):p(d,nil,s,w,a)
def e(x,y,w,h,c,s=nil,b=1,a=1):add(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{w:.2f}" ry="{h:.2f}" {style(c,s,b,a)}/>')
def r(x,y,w,h,c,s=nil,b=1,rr=0,a=1):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}" {style(c,s,b,a)}/>')
def g(x=0,y=0,z=1,t=0,v=None,a=1):
 add(f'<g transform="translate({x:.2f} {y:.2f}) rotate({t:.2f}) scale({z:.3f} {(z if v is None else v):.3f})" opacity="{a}">')
def end():add('</g>')
def clip(d):
 i='clip'+str(len(defs));defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>');add(f'<g clip-path="url(#{i})">')
def circle(x,y,w):return f'M{x-w} {y}a{w} {w} 0 1 0 {2*w} 0a{w} {w} 0 1 0 {-2*w} 0'
def line(x,y,X,Y,c,w=1,a=1):l(f'M{x:.1f} {y:.1f}L{X:.1f} {Y:.1f}',c,w,a)
def sh(x,y,w,h):e(x,y,w,h,shade)
def rosette(x,y,size,c,h,petals=8):
 g(x,y,size)
 for j in range(petals):
  g(0,0,1,360*j/petals)
  p('M0 -4Q-13 -14 0 -33Q13 -14 0 -4',c,h,1.3)
  l('M0 -9V-25',h,1.6);end()
 e(0,0,7,7,h,c,2);end()
def bloom(x,y,z,c,h,peony=0):
 g(x,y,z,U(-70,70))
 for k in range(3 if peony else 1):
  num=9-k if peony else 5
  for j in range(num):
   g(0,0,(1-.22*k)*U(.8,1.2),360*j/num+24*k)
   p('M0 1C-6 -2 -24 -16 -18 -28 Q-14 -37 -6 -36Q-2 -33 0 -37 C12 -43 23 -29 15 -16Q10 -5 0 1',c,h,.75)
   l('M0 -4Q-8 -14 -9 -25M0 -4Q6 -10 9 -25M0 -3V-30',h,.7,.62);end()
 e(0,0,7,7,h)
 for j in range(12):
  g(0,0,U(.45,1),j*30);line(0,0,0,-19,h,1.5);e(0,-19,2.5,3,gold);end()
 end()
def leaf(x,y,z,t,c,h):
 g(x,y,z,t)
 p('M0 0 Q-32 -33 -2 -82Q18 -41 0 0',c,h,.7)
 l('M0 0Q-8 -30 -2 -78M-4 -29L-14 -45M-4 -39L4 -51',h,1,.74);end()
def branch(x,y,X,Y,c,h,amount=13,fol=0,z=1):
 # angular old trunks, staggered twigs
 g(x,y,hypot(X-x,Y-y)/700,atan2(Y-y,X-x)*180/pi)
 p('M-10 -19Q64 -1 125 -24L240 -15L331 36Q416 36 491 12L573 23L702 -4L563 32L493 22L339 56L234 3L121 -3Q48 23 -10 21Z',ink)
 l('M0 -8L118 -17L233 -9L329 43L466 23M8 3L108 -7M365 41L490 17L540 25',gold,2,.54)
 for j in range(amount):
  u=U(55,640);v=(-17 if u<233 else -17+(u-233)*.57 if u<332 else 42-(u-332)*.14 if u<490 else 24)
  side=(-1)**j;dx=U(46,125);dy=side*U(31,143)
  p(f'M{u} {v+4}l{dx*.55} {dy*.4}l{dx*.45} {dy*.6}l{-dx*.45-5} {-dy*.6}L{u} {v-5}',ink)
  for m in range(3):
   a=u+dx*(.67+.16*m);b=v+dy*(.57+.21*m)
   if fol:
    leaf(a,b,z*U(.58,1.26),U(21,155),fol,h)
   if c:
    if m==1:e(a+10,b-5,6*z,9*z,h)
    else:bloom(a,b,z*U(.29,.61),c,h)
 end()
def mountains(y,amp,tint,alpha=1):
 g(0,0,a=alpha)
 for k in range(3):
  pts=[]
  seed=U(0,7)
  for x in range(-10,1611,7):
   h=y+k*amp*.47+amp*(.4*sin(x/144+seed)+.21*cos(x/59+seed)+.095*sin(x/19+seed)+U(-.05,.05))
   pts.append((x,int(h)))
  p('M'+' '.join(f'{x},{v}' for x,v in pts)+'L1620 950H-50Z',tint[k],a=.75)
  for x,v in pts:
   if U(0,1)<.55:line(x,v+2,x-18,v+U(9,48),tint[k],3,.54)
 end()
def ripples(y,c,amount=230):
 for j in range(amount):
  x=U(0,1600);v=U(y,912);line(x,v,x+U(9,134),v,c,U(.7,3),U(.14,.59))
def table(y,hue='ab643e',light='f1c384',slope=0):
 g(0,y,1,slope)
 r(-30,0,1700,530,grad(light+' '+hue,1))
 for j in range(135):
  u=int(U(-500,1590));v=int(U(0,365));dx=int(U(50,800))
  l(f'M{u} {v}q{dx*.4} {U(-12,10)} {dx} 0',ink if j%2 else cream,U(.5,2),U(.05,.19))
 line(0,1,1620,1,cream,3,.77);end()
def ring(x,y,w,hue,sz=1):
 for k in range(36):
  g(x,y,sz,10*k)
  l(f'M-14 {-w}h22v12H-7v-6h8M10 {-w}h4v15h-28',hue,2);end()
def tassel(x,y,z,c=red,t=0):
 g(x,y,z,t);l('M0 0Q-6 19 0 37',c,5)
 for b in [33,54,74]:e(0,b,12 if b==54 else 7,11,brass,ink)
 p('M-8 77 Q-7 151 -29 231Q0 244 21 233Q-5 137 8 77',grad('68272b '+c+' ff9360 '+c+' 8c2527'))
 for j in range(-11,12):l(f'M{j*.7} 85 Q{j} 196 {j*2.53+U(-6,4)} {U(222,245)}',gold if j%3 else ink,1,.55)
 r(-11,79,22,15,brass,rr=4);end()
def sun(x,y,z,c):
 e(x,y,z*2.5,z*2.5,grad(c+'.0.6 '+c+'.0',rad=1));e(x,y,z,z,c)
def bamboo(x,y,z,t,c,h):
 g(x,y,z,t)
 for j in range(4):
  g(0,-j*150)
  p('M-12 0Q-8 -70 -11 -149L11 -150Q6 -72 10 0Z',c);line(-7,-3,-7,-146,h,2,.5);l('M-14 1Q0 -4 14 1',h,4)
  if j>0:
   for q in [-1,1]:
    g(0,0,q*U(.6,1),0,U(.5,1))
    l('M0 0Q55 -93 186 -114M69 -70L103 -151M125 -104L170 -65',c,4)
    for a,b in [(69,-70),(103,-151),(164,-108),(170,-65)]:
     for m in [53,98,137]:
      g(a,b,U(.8,1.25),m+U(-18,18))
      p('M0 0Q-13 -60 0 -117Q8 -42 0 0',c);l('M0 -6L-2 -88',h,1,.53);end()
    end()
  end()
 end()
def swallow(x,y,z,t,c=dark):
 g(x,y,z,t);p('M0 0Q-44 5 -89 -64Q-54 -33 -9 -33Q9 -31 18 -16Q25 -29 42 -17L51 -17L41 -10Q27 11 10 8Q6 51 -50 87Q-24 54 -19 19L-97 47L-51 12L-111 17Z',c)
 p('M36 -8Q14 7 -10 3L12 -7Z',cream);e(35,-15,1.5,1.5,cream);end()
def carp(x,y,z,t):
 g(x,y,z,t)
 p('M-87 -14Q-107 -88 -182 -83Q-137 -53 -144 -28Q-171 -6 -156 43Q-124 8 -90 8M19 -21Q-28 -82 -59 -49L-38 -14M44 10Q32 71 -14 76L7 10',coral,red,1.5)
 p('M-100 -7C-34 -14 -28 -66 55 -40Q109 -28 109 -4Q91 34 40 35C-32 39 -33 4 -100 6Z',ivory,tea,1.8)
 p('M-79 -5Q-44 -15 -29 -28Q6 -52 58 -38Q34 -30 47 -16Q6 5 0 -8Q-40 -16 -47 3ZM63 -28Q98 -32 98 -2Q77 14 63 -28',coral)
 for j in range(7):
  for k in range(5-j%3):
   g(41-j*15,(-26+k*12+j%2*5)*(1-j*.1));l('M0 -5Q-12 2 0 8',gold,1.6);end()
 e(85,-13,5,5,ink,gold,2);l('M102 -2q18 0 25 20M104 -2q20 0 28 -17',tea,1.7);end()
def ribbon(x,y,z,t):
 g(x,y,z,t)
 p('M0 0C-192 40 -196 276 -17 322C134 362 50 220 -88 311C-325 470 -557 380 -870 477Q-550 413 -397 448C-71 495 -12 251 47 319C71 340 -240 181 18 15Z',coral,tea,2)
 l('M0 11C-211 103 -105 308 17 326C84 336 47 247 -94 329Q-234 444 -463 423',gold,3);end()
def porcelain(x,y,z,colour):
 g(x,y,z)
 sh(0,0,291,42);e(0,-10,149,19,blue)
 d='M-88 -435Q-57 -386 -70 -316C-82 -259 -219 -250 -202 -155Q-194 -75 -137 -28L-137 -9Q0 12 137 -9L137 -28Q194 -75 202 -155C219 -250 82 -259 70 -316Q57 -386 88 -435Z'
 p(d,ivory,blue,3);clip(d)
 for k in [-425,-415,-358,-321,-294,-278,-94,-86,-56,-29,-12]:
  l(f'M-227 {k-20}q227 48 454 0',blue,6 if k%2 else 3)
 for k in range(-4,5):
  g(41*k,-279-10*k*k/9,.68)
  p('M0 0Q-36 -19 -24 -55Q-10 -39 0 -76Q9 -40 24 -55Q32 -21 0 0',colour);l('M0 -5V-56',cream,2);end()
 for k in range(-2,3):
  g(k*108,-178-k*k*6,1,20*k)
  rosette(0,0,1.36,colour,cream,8)
  l('M0 34C-12 98 87 87 65 15S15 -66 55 -92M59 -5q33 49 0 67q-23 -13 -5 -27t6 16',colour,4)
  for a,b,t in [(-17,36,214),(15,-40,29),(41,-26,155),(-27,-29,-49)]:leaf(a,b,.62,t,colour,cream)
  end()
 for k in range(-9,10):e(k*20,-64-k*k*.19,8,12,colour)
 e(-111,-156,29,105,cream,a=.33);end()
 e(0,-435,87,13,ivory,blue,3);e(0,-435,75,8,blue);end()
def scroll(x,y,z,t):
 g(x,y,z,t);sh(0,0,461,60)
 p('M-370 -176 Q-326 -91 -380 28Q16 4 335 37L359 -146Q-26 -202 -370 -176',ivory,tea,2)
 for sign in [-1,1]:
  g(sign*349,-75,1,8)
  r(-12,-146,24,291,wood,rr=8);r(-32,-106,64,218,scrollpaper,tea,2,4)
  for yy in [-100,-94,96,101]:line(-32,yy,32,yy,gold,3)
  e(0,111,32,9,cream,tea,2);e(0,111,12,5,tea);end()
 end()
def pagoda(x,y,z,c):
 g(x,y,z);line(0,0,0,-415,c,5)
 for k in range(6):
  g(0,-57*k,1-.085*k)
  r(-69,-78,138,88,c)
  for u in range(-56,64,18):r(u,-65,9,36,gold,rr=3,a=.8)
  p('M-141 -124Q-81 -79 -6 -166L0 -197L6 -166Q81 -79 141 -124Q114 -82 69 -79L65 -70H-65L-69 -79Q-114 -82 -141 -124Z',c)
  l('M-132 -115Q-79 -81 -3 -124Q79 -81 132 -115',gold,2);end()
 end()
def clouds(x,y,z,c):
 g(x,y,z)
 for dx,dy in [(0,0),(120,113),(-44,165)]:
  g(dx,dy,1)
  for k in range(3):
   g(0,k*7)
   l('M-257 0H112Q172 -2 173 -26Q173 -55 138 -57Q106 -55 111 -34Q114 -19 138 -26M-216 -10H76Q42 -38 91 -61C115 -132 199 -113 208 -72Q246 -74 255 -35H409',c,2,.6);end()
  end()
 end()
def paint(n):
 if n==0:
  mountains(602,66,['bbceca','92b9b9','62919a'],.71)
  ripples(688,cream);table(724,'795d47','c89161')
  g(1480,168,1,22,a=.39);bamboo(0,440,.89,-5,'799c85',cream);end()
  porcelain(1180,799,.99,blue)
  branch(1170,370,1650,27,blush,red,18)
  branch(1212,372,934,93,blush,red,11,z=1.5)
  branch(1183,372,1430,330,blush,red,9,z=1.9)
  for i in range(-3,4):
   g(1180+i*20,422+i*i*.81,.3)
   rosette(0,0,1,blue,cream,6);end()
  for i in range(27):
   g(U(357,1600),U(769,920),U(.54,1.1),U(-70,70));e(0,0,13,6,blush,red,.6);end()
 elif n==1:
  g(0,0,a=.12);bamboo(1350,719,1,-14,ink,tea);end()
  table(674,'9f6642','d4a060',-2)
  scroll(822,847,1.17,-4)
  g(777,792,.44,-9,.21);bamboo(0,0,1,-37,'43483f',cream);bamboo(-25,100,.65,28,ink,cream);end()
  sh(1388,722,225,74);e(1381,693,161,64,ink)
  e(1381,677,165,63,'68625b',ink,6);e(1390,674,141,48,dark,ink,6)
  e(1445,670,71,29,'141922');e(1467,668,26,4,'888b88')
  g(1015,733,1,27)
  l('M0 -543q-44 -71 -1 -88q37 -1 2 88',tea,5)
  r(-12,-556,24,440,brass,tea,2,8)
  for j in [-543,-202,-153]:r(-15,j,30,37,wood,ink,2,3);line(-14,j+9,14,j+9,gold,3)
  p('M-13 -117Q-48 -68 0 0Q3 -40 17 -63Q28 -98 13 -117Z',grad('e4bd83 fff3ce 262320 151d1c',1),ink,2)
  for j in range(14):l(f'M{U(-14,13)} -116 Q{U(-42,35)} -89 0 -4',ink,.8,.55)
  end()
  for i in range(16):
   angle=U(0,pi*2);dist=U(11,48)
   e(992+dist*cos(angle),748+dist*.53*sin(angle),U(1,4.3),U(1,3.8),ink)
  g(1310,813,1,-6)
  r(-47,-74,94,87,coral,tea,2,4);p('M-47 -74l21 -26h90l-17 26Z',gold);p('M47 -74l17 -26v79L47 13Z',tea);rosette(4,-31,.88,gold,red);end()
 elif n==2:
  d=circle(1265,232,350)
  e(1265,232,371,371,wood,gold,4);clip(d)
  r(905,-130,710,730,grad('283d5d 579394 ced9b4',1))
  sun(1202,191,99,'ffefc0');clouds(1170,332,.8,cream)
  mountains(464,130,['88a8a2','487384','27465a'])
  bamboo(1535,564,.89,-9,'1f3842',jade);end()
  for v in [354,364]:e(1265,232,v,v,nil,gold,2)
  table(671,'372937','99604a',-2)
  for i in range(19):
   u=U(700,1500)
   line(u,777,u+13,787,tea,2)
  sh(975,771,633,100)
  g(1019,687,1,-12)
  body='M-541 -50Q-508 -39 -486 -65L-166 -74Q-128 -61 -91 -81L195 -93Q274 -55 319 -104L523 -104Q551 0 523 105H325Q276 61 204 95L-102 82Q-129 66 -166 76L-490 63Q-512 36 -541 50Q-553 0 -541 -50'
  g(0,29);p(body,ink,gold,2);end()
  p(body,grad('54292c a96240 502426 321e26',1),ink,4)
  for j in range(13):e(-420+j*66,-53-j*1.9,6,6,cream,gold,1)
  r(425,-93,19,184,wood,gold,3,8)
  for j in range(-3,4):line(-537,j*10,503,j*21,cream,1.7,.87)
  rosette(-485,0,.76,gold,tea);end()
  tassel(500,804,.82,red,25)
 elif n==3:
  branch(1620,16,948,189,blush,red,13,'8e9462')
  table(568,'a35444','e4a569',2)
  sh(1158,772,438,75);e(1165,738,237,47,wood,tea,3);e(1165,730,228,37,brass)
  p('M1023 722Q1154 599 1121 506H1213Q1195 622 1316 722Z',brass,ink,3)
  e(1166,406,246,247,brass,tea,5);ring(1166,406,232,tea)
  e(1166,406,208,208,grad('53676a a9bba9 f1deb7 9da99a 617275'),tea,4)
  clip(circle(1166,406,205))
  branch(941,557,1321,291,blush,tea,16,jade,1.25)
  p('M961 526L1268 176L1326 189L966 575ZM1001 615L1353 192L1371 203L1014 624Z',cream,a=.23);end()
  for j in range(12):
   g(1166,406,1,30*j);rosette(0,-218,.37,tea,gold,6);end()
  g(874,787,1,-17,.62);p('M-145 31Q-116 -116 0 -111Q118 -110 145 31Z',brass,tea,3)
  for j in range(-16,17):r(8.5*j-3,21,6.4,58-abs(j),brass,tea,1,2)
  for j in range(-2,3):rosette(j*47,-59+j*j*13,.68,tea,gold)
  end()
  for x,y,t in [(1512,812,105),(1435,837,237),(1473,791,-64),(1407,773,-55),(1480,778,-112)]:leaf(x,y,2.7,t,jade,cream)
  bloom(1497,691,3.3,coral,tea,1);bloom(1336,784,2.4,blush,red,1)
 elif n==4:
  mountains(705,161,['c3c3a4','8fafa1','578782']);ripples(819,cream)
  bamboo(1593,946,1.43,-12,'456d61','d6d8ad')
  g(1234,713,1,10)
  d='M-446 -281A528 528 0 0 1 446 -281L159 -100A188 188 0 0 0 -159 -100Z'
  p(d,scrollpaper,tea,3);clip(d)
  sun(21,-379,72,'df673e')
  g(-1100,-1000);mountains(621,108,['a6b4a7','638481','354953']);end()
  for k in range(-10,10):
   g(0,0,1,k*5.82)
   p('M0 0V-560L58 -560Z',cream if k%2 else tea,a=.13)
   line(0,0,0,-551,tea,1.1,.43);end()
  e(0,0,518,518,nil,gold,6);e(0,0,508,508,nil,tea,1.5)
  for j in range(-11,12):
   g(0,0,1,j*5);rosette(0,-484,.41,tea,gold);end()
  swallow(-157,-358,.36,-16);swallow(-80,-411,.23,-29);end()
  for k in range(-10,11):
   g(0,0,1,k*5.78)
   r(-5,-530 if abs(k)==10 else -198,10,580 if abs(k)==10 else 247,wood,tea,1,4);line(-3,-182,-3,38,gold,1);end()
  e(0,0,22,22,brass,ink,2);end();tassel(1234,714,.85,red,-15)
  swallow(969,106,.72,-19);swallow(1097,45,.36,-6)
 elif n==5:
  g(0,0,a=.18);bamboo(1571,661,1.15,-19,ink,cream);end()
  table(564,'76533c','c28754',1)
  g(842,733,1,-9)
  sh(0,42,423,166)
  for j in range(-12,12):
   h=10*sin(j*.44)
   r(j*27,-111+h,26,235,grad('90572f d4a469 ffe0a6 ce9050'),tea,1.4,4)
   for k in [-72,81]:
    l(f'M{j*27} {k+h}q14 6 27 0',ink,5)
    line(j*27,k+h,j*27+27,k+h,gold,1)
   for k in range(5):
    u=j*27+U(4,21);line(u,-92+h,u,113+h,tea,.66,.6)
  g(293,-26,1,4)
  for j in range(-5,6):
   v=8*j*j;r(j*20,-151+v*.33,20,260,brass,tea,1.3,6)
  for k in [-49,58]:l(f'M-100 {k}q110 38 220 0',red,13)
  e(10,98,111,49,'734635',tea,3)
  for j in range(6):e(10,98,10+j*17,4+j*7,nil,gold,5)
  end();end()
  g(1379,643)
  sh(0,21,223,53)
  for j in [-1,1]:
   g(0,0,j,0,1);p('M58 -73Q178 -63 158 -196Q118 -254 90 -179Q130 -182 124 -152Q115 -115 72 -126Z',bronze,ink,2)
   r(49,-66,31,92,bronze,ink,2,10);end()
  p('M-105 -167Q-161 -32 0 -29Q161 -32 105 -167Z',bronze,ink,3)
  e(0,-171,115,22,brass,ink,2);e(0,-173,99,14,ink)
  for i in range(-2,3):rosette(i*43,-109-4*i*i,.72,gold,ink)
  for j in range(3):
   g((j-1)*28,-174,1,(j-1)*14);r(-2,-161,4,168,tea);e(0,-161,4,6,red)
   p('M0 -166C-44 -206 79 -238 -12 -290S-21 -388 21 -439Q-52 -319 -3 -305C115 -243 -43 -214 0 -166',cream,a=.68);end()
  end()
 elif n==6:
  mountains(658,116,['92b9bc','779d9e','578181'])
  pagoda(901,557,.42,'526463')
  r(0,670,1600,300,grad('b8d5ce 6a9c9c',1));ripples(672,cream)
  p('M-20 687Q431 720 639 600Q968 381 1474 726L1232 732C1097 497 828 521 713 715L-20 757Z','625750',ink,2)
  l('M-20 687Q431 720 639 600Q968 381 1474 726',cream,13)
  for j in range(19):
   x=12+j*31
   y=688+7*sin(x*.007)-max(x-276,0)**2*.00054
   line(x,y,x+8,y+57,'bda88d',2,.65)
  l('M682 711C796 503 1096 463 1242 716','bd9a7c',9,.67)
  l('M695 713C813 504 1087 488 1237 715','f3dbaf',3)
  for j in range(37):
   y=U(726,875);x=U(50,965);e(x,y,U(6,21),U(1,6),nil,cream,1.5,.54)
  for j in range(220):
   x=U(0,1650);y=U(0,900);line(x,y,x-16,y+63,cream,1.3,.39)
  g(1326,414,1,-24,.77)
  e(0,0,361,361,grad('feab65 e05037 96242b',rad=1),tea,5)
  for j in range(44):
   g(0,0,1,j*360/44);line(0,0,0,-361,ink,2.7,.68);line(-3,0,-3,-361,gold,1.1,.81)
   if j%2:p('M0 0V-360L51 -356Z',tea,a=.18)
   if j%2==0:rosette(0,-329,.55,gold,red)
   end()
  e(0,0,287,287,nil,gold,3);e(0,0,304,304,nil,gold,6)
  clip(circle(0,0,282));branch(-285,169,198,-164,cream,red,18,z=1.14);end()
  e(0,0,33,33,brass,tea,2);e(0,0,15,15,wood);end()
  line(1304,660,1349,799,ink,17);line(1301,660,1346,799,gold,4)
  p('M795 900Q1146 773 1630 706V900Z',wood)
  for j in range(24):
   g(U(900,1600),U(807,893),U(.5,1.4),-51);e(0,0,9,15,blush);end()
 elif n==7:
  ripples(595,cream,350)
  for x,y,z,t in [(28,839,1.4,-12),(377,785,.89,10),(569,900,1.35,21),(1549,274,1.33,17),(1437,441,.78,7),(1508,844,1.42,42)]:
   g(x,y,z,t,.74*z);p('M0 0L112 -112C299 33 92 190 -69 139C-301 63 -147 -230 62 -138Z',grad('81a473 347169 234e50',rad=1),jade,2)
   for j in range(17):
    t=radians(j*19-41);line(0,0,139*cos(t),127*sin(t),'d0d79a',1.5,.67)
   e(-44,-30,17,12,'bbe0c8',cream,2);e(-72,-23,7,6,cream);end()
  carp(799,736,1.17,-38);carp(482,661,.59,146)
  g(1134,437,1,21)
  r(-16,165,32,332,wood,gold,3,12)
  e(0,0,247,247,ivory,tea,11);e(0,0,237,237,nil,gold,4)
  clip(circle(0,0,235))
  g(-900,-450);ripples(308,jade,52);end()
  carp(-44,-60,.94,-34);carp(87,90,.81,163)
  for i in range(12):
   x=U(-200,-105);line(x,233,x+31,81,jade,3);leaf(x+31,81,.95,U(-30,71),jade,gold)
  bloom(-139,80,1.3,blush,red,1);end()
  rosette(0,251,.79,gold,tea);end()
  bloom(1496,628,2.73,blush,red,1);bloom(144,745,1.91,blush,red,1)
 elif n==8:
  sun(990,326,87,'ffe7b9')
  mountains(702,146,['4a4459','362e40','241f34']);pagoda(386,782,.57,'302537')
  for i in range(3):
   x=U(1030,1600);y=U(100,400)
   for k in range(53):
    g(x,y,U(.34,1.4),k*6.79)
    l('M4 -85Q-2 -130 3 -169',gold,2,.56);e(3,-183,2,6,cream);end()
  p('M802 -22Q1289 44 1618 183V-22Z',wood,ink,7)
  l('M894 -7Q1357 74 1638 202',gold,6)
  for x,y,z in [(1443,405,1.11),(1116,139,.58),(962,45,.32)]:
   g(x,y,z)
   line(0,-252,0,-66,ink,6);line(-2,-252,-2,-66,gold,1.5)
   e(0,0,364,357,grad('ffaf58.0.41 ff6738.0',rad=1))
   e(0,0,180,178,grad('ffdf80 ff933c d32b27 812331',rad=1),ink,3)
   for j in range(1,9):e(0,0,j*20,177,nil,tea,2.4,.84)
   for j in [-1,1]:
    r(-89,163*j-17,178,39,wood,gold,3,5)
    for k in range(-4,5):rosette(k*19,163*j,.3,gold,tea,6)
   rosette(0,0,2.67,red,gold,12);tassel(0,184,1,red,9);end()
  for i in range(189):
   e(U(0,1600),U(734,902),U(1,6),U(1,8),gold,a=U(.1,.86))
 elif n==9:
  branch(1618,4,941,281,None,tea,16,'7b8841')
  for x,y,z in [(997,325,.88),(1268,233,1.12),(1418,155,.78),(1470,242,.64)]:
   g(x,y,z);line(0,-117,0,-45,ink,6);e(0,0,65,63,grad('ffd48a ed7b29 b2321f',rad=1),tea,1.2)
   for j in [-44,-19,14,51]:leaf(0,-48,.45,j+180,'52603c',ink)
   e(-26,-15,9,15,gold);end()
  table(567,'945539','efb264',2);sh(1141,755,413,78)
  g(1190,602)
  p('M137 -93C396 -253 344 121 147 77L143 27C309 84 310 -146 165 -54Z',wood,ink,5)
  p('M-107 -57C-233 -38 -256 -117 -300 -149L-347 -153Q-309 -127 -273 -26Q-226 66 -127 63Z',wood,ink,3)
  e(0,0,192,146,grad('e6a969 ab5431 652b21 3c2320',1),ink,3)
  r(-106,121,212,29,wood,ink,3,12)
  e(0,-112,148,32,wood,ink,3);e(0,-123,121,27,wood,gold,3);e(0,-156,33,25,wood,tea,4)
  for j in range(-2,3):rosette(j*59,9-7*j*j,1-j*j*.1,tea,gold)
  end()
  for x,y,z in [(735,775,1),(1434,807,.84)]:
   g(x,y,z);sh(0,36,163,38);e(0,27,132,30,ivory,tea,3)
   p('M-89 -61Q-82 11 -44 28Q0 40 44 28Q82 11 89 -61Z',ivory,blue,2)
   e(0,-61,89,22,cream,blue,2);e(0,-58,79,16,'a5632d',gold,3)
   for k in range(-2,3):rosette(k*28,-10-5*k*k,.53,blue,cream,6)
   end()
  for x,y in [(779,663),(1452,739)]:
   g(x,y,1,-16)
   p('M0 0Q-41 -59 -19 -78T-24 -175Q19 -118 -4 -81T0 0',cream,a=.54);end()
  for i in range(43):e(U(364,1530),U(813,894),U(2,11),3,tea)
 elif n==10:
  clouds(1104,343,1.02,cream);mountains(727,138,['bbcc9d','8cb49a','54876f'])
  l('M1446 931Q1069 698 1234 333',tea,2)
  g(1234,333,.94,22)
  for side in [-1,1]:
   g(0,0,side,0,1)
   p('M0 -49Q137 -206 325 -167Q215 -144 242 -67Q140 -94 154 5Q81 5 47 39Q103 198 205 209Q101 250 0 139Z',ink,gold,4)
   p('M34 -33Q118 -151 257 -150Q177 -111 193 -64Q130 -73 121 -20L66 1Z',coral,gold,4)
   p('M12 83Q51 161 137 210Q46 185 8 134Z',jade,gold,4)
   rosette(105,-68,1.04,jade,cream);rosette(174,-116,.59,cream,tea)
   for k in range(5):e(59+k*16,-42-k*22,5,5,gold)
   l('M32 14Q151 185 221 166Q322 152 245 254T323 381',red,14)
   l('M32 14Q151 185 221 166Q322 152 245 254T323 381',gold,2);end()
  e(0,-58,57,60,dark,gold,3);e(0,48,53,82,cream,tea,4)
  p('M0 -156L-18 -110H18Z',red)
  for x in [-26,26]:
   e(x,-73,16,19,gold);e(x,-75,11,13,ink);e(x+3,-78,4,5,cream)
  rosette(0,42,1.41,red,gold);end()
  for j in range(31):
   g(U(0,1600),U(829,947),U(.42,1.28),U(-22,32))
   leaf(3,39,1.36,31,'49684b','c9c991');line(0,42,0,-63,jade,3);bloom(0,-61,.68,cream,'cd7726');end()
 elif n==11:
  mountains(604,57,['bfccc5','8da9a0','487273'])
  branch(1620,50,941,295,None,tea,6)
  for i in range(24):
   x=U(972,1631);y=267-(x-926)*.31+U(-80,69)
   g(x,y,U(.66,1.19),U(-31,31))
   for j in range(26):
    g(0,0,U(.59,1.14),j*6.65-89);p('M-2 0L0 -86L3 -26L2 0',random.choice(['3e6454','315446','6e885b','60765b']));end()
   end()
  table(635,'453335','87604e',-1)
  g(1080,737,1,-5,.46)
  r(-351,-350,707,786,wood,ink,4,11)
  r(-350,-360,701,720,brass,ink,4,11)
  for j in range(-9,10):
   line(j*34,-306,j*34,306,ink,2.3);line(-306,j*34,306,j*34,ink,2)
  for j in [-6,0,6]:
   for k in [-6,0,6]:e(34*j,34*k,5,5,ink)
  black=grad('676761 38362e 121516',rad=1)
  occupied=set()
  for k in range(112):
   x,y=random.choice([(4,4),(-5,-5),(3,-6),(-6,6)])
   x=round(random.gauss(x,2));y=round(random.gauss(y,2))
   if (x,y) in occupied or max(abs(x),abs(y))>9:continue
   occupied.add((x,y))
   e(x*34+1,y*34,17,20,tea,a=.59);e(x*34,y*34-7,16,19,black if k%2 else ivory,ink,1);e(x*34-3,y*34-14,4,6,cream,a=.61)
  end()
  for x,y,z in [(1503,625,.81),(625,785,1)]:
   g(x,y,z);sh(0,41,133,42);e(0,4,111,82,wood,ink,3);e(0,-42,99,46,ink,gold,4)
   for j in range(37):
    q=U(0,2*pi);b=U(0,79);e(b*cos(q),-50+b*.36*sin(q),16,11,black if x<700 else ivory,ink,1)
   end()
 elif n==12:
  clouds(1160,216,.89,gold);clouds(1495,597,1.62,gold)
  ribbon(1307,269,1.31,7)
  g(1180,408)
  for j in [-1,1]:
   g(0,0,j,0,1);l('M11 -461C-92 -319 72 -263 49 -193Q37 -161 0 -162',red,15)
   l('M11 -461C-92 -319 72 -263 49 -193Q37 -161 0 -162',gold,3);end()
  celadon=grad('70998d c3e6c8 fcf6d6 9bcab9 638e84')
  e(0,0,191,191,nil,celadon,85);e(0,0,230,230,nil,gold,4)
  ring(0,0,218,'52826e')
  for j in range(24):
   g(0,0,1,j*15)
   rosette(0,-178,.72,'507463',cream,7)
   e(0,-152,7,7,gold,tea);end()
  for j in range(2):
   g(0,0,.78,180*j)
   carp(1,-77,1,12);end()
  for j in [-36,0,36]:
   g(0,0,1,j);tassel(0,211,1.15 if j==0 else .83,red,-j*.46);end()
  for j in range(5):
   e(0,-222-j*27,16,17,brass,tea,2);e(-6,-229-j*27,4,5,cream)
  end()
  for i in range(74):e(U(350,1630),U(623,934),U(1,4),2,gold,a=U(.3,.88))
 elif n==13:
  mountains(687,125,['dad1a2','a8b18b','778c6f'])
  g(1223,412)
  l('M0 -267C114 -380 -71 -401 -32 -320Q-5 -307 4 -350M0 -366V-455',tea,9)
  e(0,-266,30,27,brass,tea,4);r(-5,-243,10,21,wood)
  d='M-218 243V-63C-216 -295 211 -295 218 -63V243Q0 294 -218 243Z'
  p(d,cream,a=.35)
  for j in range(17):
   x=213*cos(pi*j/16)
   l(f'M{x} 232V-78 Q{x} -204 0 -229',tea,3,.55)
  line(-212,122,215,122,tea,16);line(-211,117,215,117,gold,4)
  # white-eye
  g(15,30,.94,-9)
  for i in [-8,10]:l(f'M{i} 51l18 42l16 3M{i+19} 93l-22 4',tea,4)
  p('M-46 0L-205 52L-164 62L-193 81L-3 51Z',ink,gold,2)
  p('M-128 29Q-54 1 4 -47C60 -126 107 -31 89 -4Q103 58 37 73Q-64 85 -128 29Z',grad('869433 bdb855 fff0d1 e1ae75',1),tea,2)
  p('M19 -11Q-48 -36 -142 41Q-10 54 19 -11Z','505d36',ink,2)
  for i in range(7):l(f'M8 {i*4-14}Q-57 {11+i*4} {-124+i*11} 40',gold,1.5)
  p('M84 -38L137 -28L86 -18Z',ink)
  e(64,-37,14,14,ink,cream,5);e(68,-41,4,4,cream);end()
  for j in range(21):
   x=217*cos(pi*j/20)
   l(f'M{x} 239V-70 Q{x} -191 0 -231',tea,4,.74)
   l(f'M{x+2} 239V-70 Q{x+2} -191 0 -231',gold,1)
  for b in [-73,177,222]:
   l(f'M-218 {b}q218 44 436 0',tea,13);l(f'M-218 {b-3}q218 44 436 0',gold,3)
  p('M-227 205Q0 249 227 205V266Q0 311 -227 266Z',wood,ink,3)
  for j in range(-7,8):rosette(j*29,256-j*j*.4,.55,tea,gold)
  end()
  branch(1617,854,812,749,gold,tea,13,'49644c',.92)
  branch(1643,65,1101,-14,gold,tea,12,'748547',1.2)
 elif n==14:
  mountains(696,127,['c4b8a0','ad9384','8e6765'],.62)
  ribbon(1245,289,1.16,-33)
  branch(1645,34,878,165,blush,red,14)
  g(1104,650,1,22);sh(0,136,273,69)
  body='M-31 -427C-42 -209 -207 -158 -209 -4C-210 244 210 244 209 -4C207 -158 42 -209 31 -427Z'
  g(22,6);p(body,wood,ink,6);end();p(body,brass,tea,9)
  g(0,-4,.95);p(body,grad('b57942 ffd994 f7c678 d18c44'),ink,3);end()
  r(-33,-556,66,262,wood,gold,3,11)
  for j in range(4):
   s=(-1)**j;g(s*28,-458-22*j,s,0,1)
   p('M0 -7H23Q53 -24 72 -12V14Q56 26 23 6H0Z',wood,ink,3);line(57,-14,57,15,gold,4);end()
  rosette(0,-581,1.44,tea,gold,10);rosette(0,22,2.69,tea,gold,12)
  for j in range(20):
   w=30+j*1.9;y=-418+j*16
   r(-w,y,2*w,7,wood,tea,2,1);line(-w,y,w,y,gold,1)
  r(-67,106,134,27,wood,ink,2,7)
  for j in [-3,-1,1,3]:line(4*j,-519,7*j,118,cream,2.8)
  end()
  for i in range(44):
   g(U(698,1654),U(617,921),U(.48,1.3),U(-54,77));e(0,0,14,6,blush,red,.5);end()
 elif n==15:
  table(677,'855039','cc9468',-3)
  g(1190,434,1,-11)
  e(0,0,276,276,wood,tea,4)
  r(-44,-327,88,56,brass,tea,3,8);line(-60,-307,60,-307,ink,7)
  e(0,0,250,250,ivory,gold,6)
  clip(circle(0,0,245))
  for j in range(-245,250,5):
   line(-250,j,250,j,tea,.66,.19);line(j,250,j,-250,ink,.5,.13)
  branch(-188,253,127,-121,coral,red,9,jade,1.69)
  bloom(-87,9,1.98,blush,red,1);bloom(53,94,1.42,coral,tea,1)
  g(-71,-116,.88,21)
  for j in [-1,1]:
   g(0,0,j,0,1);p('M0 0Q-24 -76 -82 -70Q-95 -10 -41 -2Q-79 33 -44 57Q-22 56 0 0Z',blue,ink,4)
   for v in range(4):e(-58+v*11,-40+v*7,6,14,jade,gold,1)
   rosette(-33,21,.52,gold,blue)
   l('M0 7Q4 -37 -23 -46',dark,2);end()
  e(0,0,6,29,ink);end();end()
  for i in range(176):
   g(0,0,1,i*360/176);line(-4,-230,3,-230,red,2.2);end()
  end()
  l('M1141 551Q1020 795 719 805C185 838 888 1000 1344 760',red,4)
  for i in range(9):
   x=658+i*29;y=827+i*5
   l(f'M{x} {y}q8 16 41 17',gold,2,.58)
  line(1100,655,1192,447,ink,4);line(1102,655,1194,447,cream,2)
  for x,y,c,t in [(1336,728,'af342f',0),(1460,745,jade,12),(816,777,'cb762c',-31)]:
   g(x,y,1,t);sh(0,72,87,31);r(-54,-61,108,132,c,tea,2,12)
   for j in range(46):line(-53,-52+j*2.5,53,-59+j*2.5,cream,1,.38)
   for j in [-1,1]:e(0,j*63,62,13,brass,tea,2)
   e(0,-63,19,6,ink);end()
 elif n==16:
  table(632,'936042','dfbe8c')
  sh(1251,798,445,62)
  for i in range(4):
   g(883+i*176,122+(i%2)*35)
   add(f'<g transform="skewY({(-1)**i*11})">')
   r(0,0,178,687,wood,ink,3,6);r(9,14,160,635,scrollpaper,gold,3)
   clip('M10 15H169V647H10Z');g(-882-i*176,-140)
   sun(1258,309,108,'cd5239');clouds(1305,455,.91,cream);mountains(582,103,['98a18c','647973','3c5052'])
   for x,y,z,t in [(1153,378,.73,-25),(1386,473,.51,-24),(1079,505,.48,16)]:
    g(x,y,z,t)
    p('M0 -12C-80 -180 -186 -157 -222 -192Q-180 -68 -86 -24L-236 0L-88 -2Q-39 29 0 12L160 0L119 -9Z',cream,ink,2)
    p('M-69 -31Q-171 -89 -222 -192L-142 -139Q-176 -102 -69 -31ZM-83 0L-285 -5L-142 6Z',ink)
    e(114,-6,15,8,red);p('M129 -7L195 -3L129 -1Z',ink)
    for k in range(6):l(f'M-29 -23Q-101 {-32-16*k} -157 -136',tea,1.6,.49)
    end()
   end();end()
   for j in range(3):rosette(45+j*45,608,.6,tea,gold)
   end();end()
  branch(1688,802,1048,887,cream,tea,16,'405c4b')
 elif n==17:
  e(1310,249,519,542,grad('f7a14d.0.5 e7a346.0',rad=1))
  table(614,'332734','866046')
  scroll(837,833,1,-7)
  g(1311,677)
  sh(0,15,233,63)
  e(0,0,153,38,brass,ink,4);e(0,-18,128,26,brass,ink,3)
  p('M-97 -29Q9 -76 -28 -219H28Q-9 -76 97 -29Z',brass,tea,3)
  for y in [-53,-167,-198]:e(0,y,46,17,brass,ink,3)
  p('M-140 -235Q-84 -182 0 -191Q84 -182 140 -235Z',brass,ink,3)
  e(0,-238,140,27,brass,tea,4)
  r(-49,-436,98,203,coral,tea,3,9)
  for j in [-1,0,1]:rosette(j*31,-294,.49,tea,gold,6)
  e(0,-435,49,12,gold,tea,1)
  p('M-45 -434Q-45 -366 -30 -386Q-16 -408 -5 -404Q5 -353 14 -369L25 -419Q48 -386 48 -431Z','ffbb73')
  line(0,-426,-7,-462,ink,6)
  e(0,-481,216,219,grad('ffec98.0.87 ffa136.0.35 ff9832.0',rad=1))
  p('M-7 -448Q-46 -469 4 -567Q56 -472 -7 -448Z',gold)
  p('M-7 -451Q-24 -484 2 -529Q34 -472 -7 -451Z',cream);end()
  g(903,746,1,-13)
  r(-157,-81,314,171,scrollpaper,tea,2,6);p('M-157 -82L0 38L157 -82Z',cream,tea,2)
  e(0,24,25,26,red,tea,3);rosette(0,24,.66,gold,red);end()
  branch(1734,876,1109,814,blush,red,11,'58694a')
  g(1607,425,1,-12,a=.19);bamboo(0,207,.69,3,'1d1d26',tea);end()
  for i in range(46):
   x=U(906,1484);y=U(90,567);e(x,y,U(.88,2.3),U(1,3),cream,a=U(.17,.73))
def draw(n):
 global defs,add,shade,brass,wood,blush,ivory,scrollpaper,bronze,coral,U
 random.seed(1178+n);U=random.uniform
 defs=[];body=[];add=body.append
 shade=grad('271623.0.55 271623.0',rad=1)
 brass=grad('8f562f d9964e ffe5a0 e9b863 a26b37')
 bronze=grad('284040 7c967f 374e47 182c30')
 wood=grad('472329 77402f a65a36 6f3727 391f21')
 blush=grad('fff8e7 ffc7be ed897f',1)
 ivory=grad('a6bdb9 fffbea fffff4 e1eadf 8a9c9c')
 scrollpaper=grad('cf9f69 fddc9a ffe9ba f4d8a6 d8ac74')
 coral=grad('832427 de4a2f f1874c be3424 88252a')
 bg=['f3f3e6 dce8df b6d7d7','fff4d6 e7d6ae e1bf89','1b2638 293144 40303a','fff0dd f6d6bf d39e8b','fcf6de f7ecd6 c6c5a2','eeeace e3d4ab bca384','dceae7 c8dfd9 93babc','e0f2e6 c0ded3 6fb0a2','20223b 362642 7f4444','ffecc9 f6eaca efc988','d2eced f3efda e5d3a4','e5eeea e6e9d9 a2beb9','222735 293844 3b5452','f2f5e1 fcf0cb d5daab','fdeee5 f9d7cc ca958d','ffeedf ffe5c3 ddac78','f8ecd5 f3ddae d1b47e','1d2330 282633 58383b'][n]
 r(0,0,1600,900,grad(bg,1));paint(n)
 # fine paper fibres, no external texture
 for j in range(1783):
  x=U(0,1600);y=U(0,900)
  line(x,y,x+U(-2,10),y+U(-4,4),ink if j%2 else cream,U(.44,1.61),U(.045,.155))
 svg='<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round"><defs>'+''.join(defs)+'</defs>'+''.join(body)+'</svg>'
 (out/f'{n:02}.svg').write_text(svg)
if __name__=='__main__':
 for j in range(18):draw(j)
 (out/'index.json').write_text(json.dumps([dict(title=t,tone='dark' if i in nights else 'light',tags=s) for i,(t,s) in enumerate(collection)],ensure_ascii=False,indent=2))
