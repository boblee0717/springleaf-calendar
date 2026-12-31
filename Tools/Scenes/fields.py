"""East Rift Valley, eighteen small landscapes. All coordinates in a 1600x900 frame."""
import math as m, random as r, json
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'build'/'art'/'fields'
D.mkdir(exist_ok=True,parents=True)
R=r.uniform
C=r.choice
S=m.sin
K=m.cos
pi=m.pi
A=[]
def f(x):return str(round(x,1)) if isinstance(x,float) else str(x)
def col(c):return 'url(#'+c[1:]+')' if c.startswith('@') else ('none' if c=='-' else '#'+c)
def point(x,y):return f(x)+','+f(y)
def put(s):a.append(s)
def style(c,s='-',w=1,o=1):
 return ' fill="'+col(c)+'"'+(' stroke="'+col(s)+'" stroke-width="'+f(w)+'"' if s!='-' else '')+((' fill-opacity="%.3f"'%o if c!='-' else '')+(' stroke-opacity="%.3f"'%o if s!='-' else '') if o!=1 else '')
def p(d,c,s='-',w=1,o=1):put('<path d="M'+d+'"'+style(c,s,w,o)+'/>')
def poly(pts,c,s='-',w=1,o=1):p(' '.join(point(*q) for q in pts)+'Z',c,s,w,o)
def line(pts,c,w=1,o=1):p(' '.join(point(*q) for q in pts),'-',c,w,o)
def l(x,y,X,Y,c,w=1,o=1):line([(x,y),(X,Y)],c,w,o)
def b(x,y,w,h,c,o=1):put(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"'+style(c,o=o)+'/>')
def e(x,y,w,h,c,o=1,t=0,s='-',sw=1):
 put(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(w)}" ry="{f(h)}"'+(f' transform="rotate({f(t)} {f(x)} {f(y)})"' if t else '')+style(c,s,sw,o)+'/>' )
def g(x,y,z=1,t=0):put(f'<g transform="translate({f(x)} {f(y)}) rotate({f(t)}) scale({z})">')
def end():put('</g>')
def grad(n,*colors,rad=False):
 k='radialGradient' if rad else 'linearGradient'
 put('<defs><'+k+' id="'+n+'"'+('' if rad else ' x2="0" y2="1"')+'>'+''.join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="#{s[:6]}" stop-opacity="{int(s[6:] or "ff",16)/255:.3f}"/>' for i,s in enumerate(colors))+'</'+k+'></defs>')
def start(title,tags,pal=0,sun=None):
 global a,night,leaf,far
 r.seed(322+len(A));a=[];night=pal>=4
 A.append(dict(title=title,tags=tags,tone='dark' if night else 'light'))
 put('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linejoin="round" stroke-linecap="round">')
 colors=['a5dbe3 fff6d8 fcd597','ffe5b8 fff1c8 f3b279','c1e0cf fff3cc d6e0b6','f3bf9d ffe6b1 ec8864','0c2244 214968 f68e59','101632 284978 60a199'][pal]
 far=(['233858','192e48','142738','101f2d'] if night else [['b1c8b9','7aa8a0','518880','3b6860'],['dcb389','aeaa81','7e916b','577364'],['a1beaa','72a496','4e8573','335e54'],['da9684','b3776e','81666a','635366']][pal])
 leaf='11232d 18363b 214740 356357 659371'.split() if night else '22473d 386348 658546 93ad4d ced262'.split()
 grad('sky',*colors.split());grad('sun','fffbeebf','ffed9800',rad=True)
 grad('light','fffedbff','ffc85e80','ffab3700',rad=True)
 grad('gold',*('9c9551 7a613b 372e2b' if night else 'ffdf76 e39832 885329').split())
 grad('grass',*('437062 233d38 081d28' if night else 'cbd463 719443 254f3d').split())
 grad('wood','ce8c4c','94502e','50352b')
 grad('pond',*('486ca1 183650 112537' if night else 'f8ecc0 89b9a7 326b6f').split())
 b(0,0,1600,900,'@sky')
 if night:
  for i in range(270):e(R(0,1600),R(0,515),R(.4,1.7),R(.4,1.6),'fffddd',R(.2,.8))
 if sun:
  x,y,h=sun;e(x,y,h*4,h*4,'@sun',.6);e(x,y,h,h,'fffde2')
 for j in range(15):
  x=R(-200,1600);y=R(160,565)
  g(x,y,round(R(.7,2),2))
  p('0,0 Q47,-3 84,-16 T184,-15 Q203,-13 209,-9 L330,2 Q221,4 137,8Z','efc19b' if night else 'fffdea',o=.035 if night else .18)
  end()
def save():
 # Uneven flecks left by a dry brush
 put('<defs><pattern id="paper" patternUnits="userSpaceOnUse" width="233" height="217">')
 for c in ['fff6db','633931']:
  d=[]
  for i in range(1050):
   d.append(point(R(0,233),R(0,217))+'l'+point(R(1,5),R(-2,.1)))
  p('M'.join(d),'-',c,.85,.044)
 put('</pattern></defs>');b(0,0,1600,900,'@paper')
 put('</svg>');s=''.join(a)
 (D/('%02d.svg'%(len(A)-1))).write_text(s)
 print(len(A),len(s))
def ridge(y,amp=150,n=3):
 for j in range(n):
  x0=R(1020,1580);pts=[]
  for x in range(-4,1610,4):
   z=x/65+j*2.8
   h=y+j*38-amp*(1-j*.23)*m.exp(-((x-x0)/(265+j*50))**2)+17*S(z*.47)+6*S(z*2.4)+3*S(z*4)+R(-4,4)
   pts.append((x,h))
  grad('hill'+str(j),far[j],far[max(j-1,0)] if j else ('495574' if night else 'fff1ce'))
  poly(pts+[(1610,910),(-4,910)],'@hill'+str(j))
  for x,h in pts[::2]:
   w=R(1,6)
   e(x,h,w,w*R(.8,2),far[j],.7)
   if r.random()<.3:l(x,h+6,x-R(10,40),h+R(12,55),'fff7dc',R(1,6),.06)
def bush(x,y,w,h=None,pal=None,k=70):
 h=h or w*.76;cs=pal or leaf
 for i in range(k):
  t=R(0,pi*2);q=R(0,1)**.5;u=q*S(t);v=q*K(t)
  X=x+u*w;Y=y+v*h;d=w*R(.06,.21)
  c=cs[max(0,min(len(cs)-1,int((1-v*.72-u*.45)*len(cs)*.46+R(-.6,.5))))]
  e(X,Y,d,d*R(.45,.96),c,.94)
  for _ in range(3):e(X+R(-d,d),Y+R(-d,d),d*.43,d*.19,C([c,c,cs[-1]]),R(.4,.95),R(-60,50))
def tree(x,y,z=1,pal=None):
 g(x,y,z)
 p('-24,0Q-7,-41 -10,-100L-32,-194L-3,-125L9,-250L11,-139L68,-182Q13,-125 11,-87Q4,-26 22,1Z','46392b')
 p('-17,-4Q-4,-53 -8,-106L-25,-171L2,-98Q-7,-55 -10,-17Z','a47c4a')
 for u,v,w in [(-43,-164,51),(65,-169,62),(26,-209,75),(-55,-221,60),(-4,-265,52)]:bush(u,v,w,pal=pal,k=40)
 end()
def distant(y):
 for i in range(74):
  x=R(-35,1640);w=R(10,70)
  bush(x,y-R(1,18),w,w*R(.25,.6),[far[2],far[3],leaf[2],leaf[3]],9)
def field(y,c='@gold'):
 b(0,y,1600,910-y,c)
 for i in range(860):
  x=R(-50,1600);h=R(y,900)
  l(x,h,x+R(3,80),h+R(-3,2),C(['ffe997','fffcd8','453d29']),R(.5,3.4),R(.06,.28))
def grass(y,n=440,pal=None,x0=-15,x1=1630):
 for i in range(n):
  x=R(x0,x1);h=R(y,930);w=R(14,105)*(h-y+90)/(990-y);d=R(-.6,1)*w
  p(point(x,h)+'q'+point(d*.36,-w*.76)+' '+point(d,-w)+'q'+point(-d*.6,w*.45)+' '+point(-d+R(2,9),w),C(pal or leaf),o=R(.57,.96))
def birds(x,y,z=1,n=6):
 for i in range(n):
  g(x+R(-130,130)*z,y+R(-35,55)*z,round(z*R(.45,1.2),2),R(-28,22))
  p('-19,-6Q-6,-6 0,-1 Q7,-12 18,-11Q7,-8 1,3Q-8,-4 -19,-6','574944' if not night else 'e9ce9c');end()
def house(x,y,z=1):
 g(x,y,z)
 b(-163,-135,237,135,'dfa059' if night else 'ffe3ab')
 poly([(74,0),(74,-138),(133,-219),(199,-137),(199,-16)],'995438' if night else 'c58459')
 for i in range(9):
  for j in range(12):
   if r.random()<.45:b(-161+j*19,-105+i*11,18,9,'b76140',.19)
 poly([(-164,-134),(75,-134),(74,-112),(-163,-120)],'683627',o=.57)
 poly([(-193,-126),(-121,-218),(136,-218),(78,-126)],'933c2a')
 for i in range(42):l(-190+6.3*i,-129,-119+i*6,-217,C(['cd673a','7a372b','ed9056']),R(1,4),.8)
 line([(-193,-128),(78,-128),(133,-216),(213,-131)],'573129',9)
 line([(-128,-220),(137,-220),(213,-132)],'d47546',6)
 b(-82,-97,57,97,'49332b')
 for X in [-148,1,112]:
  b(X,-93,42,51,'68392b');b(X+4,-89,34,43,'ffdc84' if night else '354947')
  for i in range(3):l(X+7+i*12,-88,X+7+i*12,-45,'ae5e3a',2)
  l(X,-65,X+42,-65,'b7633c',3);l(X-4,-40,X+46,-40,'f4bc73',4)
  if night:e(X+20,-66,76,76,'@light',.42)
 for X in [-165,-16,72]:b(X,-127,8,128,'7a3728')
 line([(-170,0),(76,0),(200,-14)],'594b3b',9)
 end()
def palm(x,y,z=1):
 g(x,y,z)
 p('-13,0 Q16,-163 3,-296L14,-296Q26,-133 9,0','544831')
 for i in range(28):l(10*S(i/9),-i*10,14+6*S(i/9),-i*10-2,'ccb16c',2,.55)
 for i in range(13):
  g(7,-285,round(R(.6,1.14),2),-164+i*25)
  p('0,0Q69,-52 149,6Q77,-20 0,5',C(leaf))
  for j in range(1,22):
   u=j/22;x=147*u;h=-80*u*(1-u)
   poly([(x,h-5),(x+10,h-4),(x+30,h+R(13,53)*S(u*pi))],C(leaf[1:]))
  end()
 end()
def grain(x,y,z=1,t=0):
 g(x,y,z,t)
 p('0,0 Q-22,-143 29,-245 Q53,-295 126,-238','-','9c6729',5)
 p('0,0 Q-22,-143 29,-245 Q53,-295 126,-238','-','ffe180',2)
 for i in range(9):
  q=i/9;u=34+105*q;v=-252-72*q*(1-q)+23*q
  p(point(u,v)+'q22,13 29,63','-','e4a231',2)
  for j in range(7):
   h=v+j*8;w=u+j*(6-j*.36);hue=C(['ffe298','fcc051','d78020','ffcb4c'])
   e(w,h,4,10,'a96422',t=-36);e(w-1,h-2,3.7,9,hue,t=-36)
   l(w,h,w+9,h+16,'fff29d',.9,.84)
 for d in [-1,1]:
  poly([(0,-47),(d*40,-138),(d*113,-193),(d*49,-127)],C(['6c8831','dd9c32','bf9a2e']))
 end()
def egret(x,y,z):
 g(x,y,z)
 for q in [0,10]:l(q,0,q-5,-45,'543d32',2)
 p('-46,-60 Q-9,-59 15,-53 C40,-65 -8,-95 30,-105Q45,-108 45,-98 Q20,-99 25,-83Q57,-15 -11,-37Z','fffbe7')
 p('-44,-60Q1,-75 14,-49Q-16,-60 -31,-44Z','ede7cf')
 poly([(42,-104),(76,-100),(41,-97)],'dc8e28');e(36,-102,2,2,'3e3735');end()
def ring(x,y,w,h,c,sw):e(x,y,w,h,'-',s=c,sw=sw)
def basket(x,y,z):
 g(x,y,z);p('-124,-103Q-107,22 0,0Q103,19 124,-103','@wood')
 for j in range(10):
  w=120-j*j*.55;h=-102+j*10
  p(point(-w,h)+f'q{w},39 {2*w},0','-','e0a34f',4)
 for j in range(-10,11):l(j*11,-90,j*7,-5,'6d3f23',3,.68)
 e(0,-101,124,27,'573125',s='e8af61',sw=8);end()
def dragon(x,y,z=1):
 g(x,y,z,-22)
 for t in [-36,41,146,210]:
  g(0,0,1,t);e(38,0,39,9,'fffee5',.76,0,'d89f55',1)
  l(0,0,75,-3,'bd6937',1)
  for i in range(7):l(14+i*8,-3,21+i*8,7,'9b7151',.8,.64)
  end()
 l(0,0,0,71,'922d22',6);l(-1,0,-1,69,'ff8653',2);e(0,0,8,17,'c94728');e(0,-14,10,7,'842e25');end()
# Fields after flooding
start('天光盛满梯田','梯田 白鹭 日落 稻香',3,(1100,370,75))
ridge(600,213);birds(1360,256);distant(647);field(640,'@pond')
p('874,644Q1047,542 1227,467Q1407,414 1620,419V688H874','@grass')
for i in range(16):
 x=R(1120,1620);bush(x,424+((x-1510)/44)**2,39,29,k=13)
for j in range(8):
 t=[]
 for x in range(-10,1620,10):
  y=673+j*32-180*m.exp(-((x-1410+j*28)/352)**2)+S(x/170+j*.44)*24
  t.append((x,y))
 line(t,'664531',12+j*2);line([(x,y-6) for x,y in t],'84913e',7+j)
 line([(x,y-12) for x,y in t],'e2ca5d',3)
 for x,y in t[::2]:
  for i in [-1,0,1]:l(x,y+19,x+4*i,y+R(6,13),'4c6c42',1.6)
house(1400,465,.58);palm(1240,494,.6);palm(1190,507,.49);tree(1570,453,.95)
egret(914,805,1.18);egret(810,777,.78);grass(847,310);save()

start('稻穗低头的午后','稻香 蜻蜓 蝉鸣 夏天',1)
ridge(625,105);distant(698);house(624,695,.48);field(695);birds(1110,229)
hay='f6c458 e49d32 f7d877 df8a21 8f7427'.split()
grass(666,1050,hay)
for j in range(22):grain(R(-50,1650),R(873,960),round(R(.76,1.22),2),R(-27,7))
for x,z,t in [(960,1.8,3),(1250,2.1,-16),(1470,2.5,-12),(1650,2.3,-17)]:grain(x,925,z,t)
dragon(1080,330,.97);save()

def fruit(x,y,w,c='@fruit'):
 e(x,y,w,w*.93,c);e(x-w*.41,y-w*.48,w*.22,w*.1,'fffac2',.7,-29)
 l(x,y-w*.81,x-4,y-w*1.23,'513622',w*.12)
 e(x+w*.39,y-w*1.06,w*.61,w*.2,'5e8035',t=-29)
start('柿子晒成了秋天','果园 晒柿 秋天 外婆',1)
ridge(626,160);distant(697);field(690,'@grass');house(695,714,.58)
grad('fruit','ffe370','f77a22','b7351d')
p('1670,820Q1430,446 1428,214L1140,260L888,199L1140,220L1446,145L1480,-25L1547,-22L1511,182L1690,48Z','60422d')
for x,y in [(1130,211),(986,185),(1250,327),(1450,245),(1120,63),(1330,42),(1570,54)]:
 bush(x,y,123,93,'834622 b76523 c98c27 d6a735 e1c552'.split())
 for u in range(4):fruit(x+R(-95,95),y+R(8,103),R(21,38))
for j in range(8):
 b(-5,735+27*j,1620,26,'@wood')
 for _ in range(12):
  x=R(0,1570);h=R(740,754)+27*j;l(x,h,x+R(36,182),h,'542e26',1.3,.5)
for x,y,w in [(488,852,1.46),(1044,811,1.1),(1460,906,1.35)]:
 g(x,y,w);e(0,-18,202,53,'643123',s='e3a459',sw=10)
 for i in range(-1,2):
  for j in range(-3,4):
   u=j*(49-abs(i)*6);v=i*21-27
   e(u,v,21,13,'@fruit');ring(u,v-5,12,4,'e18131',1.4)
 end()
basket(1270,782,1.56)
for j in range(17):fruit(1270+R(-150,150),R(548,638),R(33,44))
save()

start('瓜棚下的冰凉一夏','西瓜 夏天 童年 田野',0)
ridge(640,140);distant(718);field(711,'@grass');palm(773,702,.43);palm(813,708,.51)
for X in [993,1501]:
 b(X,363,22,510,'@wood')
 for j in range(6):l(X-4,429+j*5,X+25,426+j*5,'e5b661',3)
for j in range(15):
 x=1082+j*25;u=865+j*61
 poly([(x,204),(x+25,204),(u+61,385),(u,385)],'ec6037' if j%2 else 'fff1b6')
 p(point(u,385)+'v19q30,47 61,0v-19','ad3926' if j%2 else 'f2d493')
line([(1082,204),(1457,204)],'884930',9)
for x in [961,1475]:b(x,644,39,302,'@wood')
for j in range(9):b(928,651+j*22,697,21,'@wood')
for x in [974,1030,1463]:e(x,861,11,11,'e3ad73')
grad('melon','a5c94b','51884a','204536')
for x,y,w in [(1080,624,82),(1490,635,96),(1350,593,106),(1210,652,89)]:
 e(x,y,w,w*.91,'@melon')
 for j in range(-3,4):
  p(point(x,y-w*.89)+'q'+point(j*w*.52,w*.76)+' '+point(0,w*1.78),'-','235838',7,.75)
for x,y,t in [(1362,704,9),(1071,734,-14)]:
 g(x,y,1,t)
 for w,c in [(122,'335e35'),(113,'fcf3bc'),(104,'ee463b')]:
  p(point(-w,0)+f'Q{-w*.7},{w*1.6} {0},{w}Q{w*.82},{w*.94} {w},0Z',c)
 for j in range(24):
  q=R(.2,2.87);d=R(45,89);e(d*K(q),d*S(q),2.8,5.1,'5e2521',t=q*57-90)
 end()
grass(824);save()

start('水牛走过浅滩','水牛 白鹭 河流 故乡',2)
ridge(606,130);distant(669);field(661,'@pond')
for j in range(3):
 e(1380,796+j*9,490-j*42,52-j*9,'799286',.22)
 ring(1236,788+j*9,273+j*69,24+j*14,'fff7cb',3)
g(1236,603,1.02);grad('ox','776655','413936','28292a')
for X in [-108,-63,128,157]:poly([(X-20,35),(X+28,32),(X+6,111),(X+12,181),(X-8,181),(X-15,118)],'352f30')
p('172,-39 C237,9 157,118 223,142','-','42382e',7);e(220,136,7,22,'332c27',t=-32)
p('-184,-54Q-143,-116 -45,-80Q135,-111 177,-54Q218,18 121,51Q27,131 -128,66L-206,43Z','@ox')
p('-113,-71Q0,-82 63,-81Q-51,-39 -113,-71','cfab7a',o=.37)
g(-199,22,1,-29)
p('-52,-32Q-161,-57 -136,-159 Q-159,-23 -36,-12L50,-14Q156,-41 125,-152Q174,-42 49,-40','cfb58a')
for d in [-1,1]:e(69*d,-11,44,13,'403836',t=-28*d)
p('-57,0Q-65,-66 0,-61Q62,-59 52,3L24,79L-29,80Z','@ox')
for d in [-1,1]:e(d*37,-1,6,5,'191c1d');e(d*37,-2,2,2,'fff8d1')
e(0,74,42,23,'927564')
for d in [-1,1]:e(d*21,73,6,5,'30292b')
p('-41,54Q0,69 42,54L132,-20','-','cc5428',5);end();end()
egret(1300,520,1.34);egret(834,735,.94)
for j in range(35):
 x=R(875,1470);y=R(777,814);l(x,y,x+R(15,81),y,'fdf2cc',R(1,5),.64)
for i in range(22):
 x=R(1284,1680);h=R(174,532)
 for j in range(35):
  y=j*h/35;u=x-53*S(y/189)
  e(u,y,15,4,C(leaf),t=R(74,132))
grass(832);save()

start('晒衣绳上的风','老家 屋顶 晴天 衣服 童年',0)
ridge(640,225);distant(722);field(714,'@grass')
tree(1559,628,2.15);house(1285,741,1.56)
l(631,789,659,557,'795338',11);p('651,579Q998,736 1492,468','-','5b4335',3)
for j,c in enumerate(['fff4d5','e4ac34','f5ede6','719fbd','f6eaca','d55739']):
 q=.15+j*.12;x=651*(1-q)**2+2*998*q*(1-q)+1492*q*q;y=579*(1-q)**2+2*736*q*(1-q)+468*q*q
 g(x,y,1,19-46*q)
 if j%3==0:p('-59,18L-34,0L-15,0Q0,18 14,0L33,0L64,20L50,50L32,39L17,116Q-14,125 -53,110L-31,40L-51,49Z',c)
 else:p('-41,0H39Q43,81 15,152Q-25,146 -64,151Z',c)
 for u in [-29,23]:
  b(u,-9,6,23,'905630');p(point(u,7)+'q3,75 -14,99','-','906c4f',6,.14)
 end()
for j in range(8):
 x=R(1248,1660);y=R(755,936)
 bush(x,y,79,k=28);bush(x,y-48,46,34,'44629e 7791bb a4c9e6 c5dbef ffeada'.split(),32)
grass(851,330);save()
start('穿过茶山的小火车','火车 梯田 茶园 爷爷泡的茶 旅行',2)
ridge(641,325,4);birds(1230,200,.85)
p('0,670Q883,667 1600,421V920H0Z','@grass')
for j in range(9):
 p(f'0,{679+j*33}Q952,{663+j*38} 1600,{426+j*46}','-','627c36',19)
 p(f'0,{672+j*33}Q952,{656+j*38} 1600,{419+j*46}','-','d5d966',7)
g(1004,572,.83,-10)
line([(-468,0),(734,0)],'57352d',15)
for i in range(3):
 g(271*i-255,0)
 for x in [31,206]:
  e(x,-12,15,15,'353b35');ring(x,-12,9,9,'bb835d',3)
 b(0,-119,251,99,'aa3928');b(0,-106,251,48,'ffdf97')
 b(0,-43,251,4,'f2b76c')
 for j in range(6):
  x=11+j*40;b(x,-100,30,36,'354750');b(x,-98,25,10,'bfcabb',.52)
  l(x+16,-100,x+16,-65,'916345',1.4)
 b(-6,-129,262,12,'594845')
 if i==2:
  b(241,-72,55,54,'bb432e');b(270,-108,13,38,'352f2c');e(289,-62,6,8,'ffdd89')
 end()
end()
for j in range(7):
 p(f'-40,{680+j*39}Q{841+j*75},{548+j*34} 1680,{655+j*86}','-','23483a',61)
 p(f'-40,{664+j*39}Q{841+j*75},{532+j*34} 1680,{639+j*86}','-',leaf[2],31)
 for i in range(83):
  u=i/82;x=-40*(1-u)**2+2*(841+j*75)*(1-u)*u+1680*u*u
  y=(664+j*39)*(1-u)**2+2*(532+j*34)*(1-u)*u+(639+j*86)*u*u
  for k in range(4):e(x+R(-19,19),y+R(-23,6),R(3,17),R(3,10),C(leaf[2:]),.92,R(-26,20))
tree(1656,695,.94);save()

start('风车守着第一颗星','风车 星空 田野 晚风',4)
e(1053,176,133,133,'@sun',.4);p('1076,128A51,51 0 1 0 1099,208A49,49 0 0 1 1076,128','fffbe1');ridge(632,88);distant(712);field(709,'@gold')
house(837,726,.45);tree(924,719,.54)
g(1298,326)
for j in range(6):
 w=27+13*j
 for d in [-1,1]:
  l(w*d,j*76,(w+13)*d,j*76+76,'2b2832',8)
  l(w*d,j*76,-(w+13)*d,j*76+76,'302b34',4)
  l(w*d,j*76,-w*d,j*76,'d58d56',2)
poly([(0,-4),(244,-40),(296,-94),(302,-10),(273,2)],'272632')
for j in range(18):
 g(0,0,1,20*j)
 poly([(4,48),(6,182),(54,173),(18,45)],'383039','d79e68',1.6)
 l(0,0,8,184,'282432',3)
 end()
for rad in (44,122,176):ring(0,0,rad,rad,'3c3134',4)
e(0,0,19,19,'d47543');end()
grass(701,960,['bf8646','715135','493635','302c34'])
for j in range(17):grain(R(-45,1700),R(940,1005),.82,R(-31,11))
save()

start('荷叶托住一滴夏天','荷塘 蜻蜓 夏天 雨后',2)
ridge(642,84);distant(717);field(712,'@pond')
grad('lotus','ed7791','ffe0d7','fff3d8');grad('pad','96bb61','477b54','195151')
for i in range(49):
 x=R(-8,1690);y=R(748,919);w=(y-682)*R(.34,.82)
 e(x,y,w,w*.18,'@pad',t=R(-6,6))
for x,y,w,t in [(1046,666,160,23),(1507,566,237,-27),(1414,866,289,-5),(615,869,183,6)]:
 l(x,y+55,x-77,918,'477248',10)
 g(x,y,round(w/180,2),t)
 p('0,0L87,-80Q178,-64 191,0Q155,95 37,74Q-75,113 -182,40Q-233,-27 -106,-70Q-49,-97 59,-80Z','@pad')
 for j in range(23):
  u=j*2*pi/23;p(f'0,0 Q{86*K(u):.1f},{32*S(u):.1f} {173*K(u):.1f},{75*S(u):.1f}','-','c8de86',1.4,.58)
 for i in range(10):
  u=R(-113,55);v=R(-43,52);q=R(2,12)
  e(u,v,q,q*.64,'d6f7ea',.73);e(u-q*.39,v-q*.24,q*.29,q*.19,'fffced')
 end()
for x,y,z in [(1220,520,1.29),(1546,365,.8),(880,762,.57)]:
 p(point(x,y)+'q35,200 -42,570','-','486433',9)
 g(x,y,z)
 for j in [0,-33,33,-64,62,-76,74,-48,41,-15,18]:
  g(0,0,round(R(.72,1.17),2),j)
  p('0,0Q-61,-27 -31,-95Q-8,-124 1,-156Q71,-63 23,-12Z','@lotus','e97683',1.5)
  for i in [-1,1]:p(f'0,0Q{28*i},-58 1,-145','-','d67386',1,.35)
  end()
 end()
dragon(1036,287,1.31);save()

start('小竹桥通往山那头','小溪 竹林 小桥 流水',2)
ridge(654,192);distant(680);field(678,'@pond')
for j in range(86):
 x=R(0,1670);y=R(700,920)
 p(point(x,y)+'q-36,11 -99,16','-','fff8d4',R(1,5),.61)
for j in range(18):
 x=R(1195,1757);y=R(610,728);w=R(8,35);q=R(-25,18)
 g(x,y,1,q)
 for i in range(11):
  b(0,-94*i,w,90,C(leaf[:3]));b(3,-94*i,w*.22,90,'e2d969',.4)
  l(-2,-94*i,w+2,-94*i,'466638',6)
  if i and r.random()<.41:
   g(0,-94*i,1,C([-1,1])*R(30,75))
   l(0,0,0,-185,'345947',2)
   for k in range(10):
    d=C([-1,1]);h=-R(15,168)
    p(point(0,h)+f'q{58*d},-36 {80*d},-8 q{-46*d},-7 {-80*d},8',C(leaf))
   end()
 end()
for j in range(21):
 x=R(1045,1696);bush(x,647,77,43,k=16)
for j in range(24):
 x=405+j*45;y=818-211*S(j*pi/44);w=50-j
 poly([(x,y),(x+w,y-13),(x+w+78,y+57),(x+61,y+68)],'@wood','5a3a26',2)
for j in range(6):
 x=430+j*209;y=819-211*S(j*pi/10)
 l(x,y,x-8,y-122,'61442c',14);l(x-4,y,x-12,y-122,'d39857',4)
 if j!=5:p(point(x-8,y-111)+f'q91,{48-65*K(j*pi/10)} 209,{-211*(S((j+1)*pi/10)-S(j*pi/10))}','-','6f422a',7)
for i in range(36):
 x=R(1048,1696);y=R(769,942);e(x,y,R(44,130),R(33,64),C(['4a6360','31494a','587166']))
p('0,835Q420,788 641,873L758,932H0Z','@grass')
p('1092,926Q1360,719 1378,692L1631,599V929Z','@grass')
for j in range(16):
 x=R(1458,1663);bush(x,694,63,56,k=19)
for j in range(14):
 x=R(22,626);bush(x,910,88,65,k=13)
grass(786,610,x0=1063);grass(826,169,x1=514);save()

start('橘子熟了的山坡','橘子 果园 秋日 梯子',1)
grad('fruit','ffdf65','ff9a21','d95315')
ridge(656,162);field(686,'@grass')
for j in range(12):tree(j*106+R(-28,13),R(702,742),round(.26+j*.035+R(-.07,.1),2))
tree(1351,817,2.68)
for i in range(16):
 x=R(1008,1712);y=R(110,558)
 bush(x,y,119,93,k=36)
 for j in range(4):fruit(x+R(-87,87),y+R(-32,88),R(17,35))
g(934,848,1,19)
for u in [0,113]:
 b(u,-489,15,500,'8b4828');b(u,-489,5,500,'d79a57')
for j in range(8):b(6,-46-j*59,118,15,'@wood')
end()
basket(1350,872,1.37)
for j in range(27):fruit(1354+R(-137,143),R(657,746),R(23,32))
grass(828);save()

start('萤火照亮旧秋千','萤火虫 秋千 夏夜 童年',5,(972,298,58))
ridge(642,152);distant(714);field(710,'@grass')
house(685,722,.51)
p('1700,868Q1484,746 1547,476L1554,226L1705,-58L1515,-30L1403,154L1159,228L818,135L1096,284L1425,252Q1481,745 1317,865','101d27')
for x,y,w in [(1535,95,275),(1120,63,166),(913,63,179),(1240,118,136),(1677,194,194)]:
 bush(x,y,w,k=142)
for x,h in [(1106,242),(1282,201)]:
 l(x,h,x-8,657,'bb9558',4)
 l(x-2,h,x-10,657,'eadf9b',1)
poly([(1067,659),(1301,646),(1328,668),(1086,681)],'935d37','d5a466',3)
grass(751,768)
grad('bug','fcff9ee1','e6fb5a61','c4f94700',rad=True)
for j in range(182):
 x=R(-5,1648);y=R(523 if x>900 else 659,929);q=R(1,4)
 e(x,y,7*q,7*q,'@bug',.71);e(x,y,q,q,'ffffab')
save()
start('风筝越过麦垛','风筝 麦芽糖 麦浪 童年',0)
ridge(625,156);distant(702);field(693);grass(691,916,hay)
p('696,823Q1194,486 1200,232','-','fffce3',2)
g(1200,229,1.23,18)
poly([(-89,0),(0,-68),(96,0),(0,113)],'c9482f')
poly([(-89,0),(0,-68),(0,0)],'ffe88b')
poly([(0,0),(96,0),(0,113)],'ffb53c')
l(0,-67,0,116,'944532',3);l(-86,0,92,0,'fff3ce',2)
p('0,110Q55,120 50,169T133,242Q221,252 210,339','-','ae4a2f',3)
for x,y,t in [(39,135,51),(53,195,51),(116,237,12),(189,267,36)]:
 g(x,y,1,t);poly([(-11,-7),(11,9),(11,-9),(-11,8)],'ea523b');end()
end()
def bale(x,y,z):
 g(x,y,z)
 e(26,-4,170,32,'7c5029',.45)
 p('0,-214L183,-193Q274,-143 195,-28L0,0Z','@gold')
 for j in range(130):
  v=R(0,1);u=R(1,165)+51*S(v*pi)
  l(u,-208+v*190,u+R(22,53),-205+v*187,C(hay),2,.63)
 for u in [75,154]:p(point(u,-202)+'q110,76 8,183','-','71432e',4)
 e(0,-107,96,108,'@gold',s='d39131',sw=5)
 for i in range(340):
  q=R(0,2*pi);z=R(5,98)
  l(.9*z*K(q),z*S(q)-107,.9*z*K(q+.33),z*S(q+.33)-107,C(hay),R(1,5))
 end()
bale(501,764,.42);bale(791,751,.31);bale(1313,766,.81);bale(1087,855,1.23)
grass(816,540,hay);save()

start('向日葵围着鸭塘','向日葵 鸭子 夏日 阳光',0)
ridge(641,174);distant(713);field(708,'@pond')
def duck(x,y,z):
 g(x,y,z)
 e(0,6,73,5,'eff4cf',.71)
 p('-42,0Q-53,-3 -48,-39 Q-54,-70 -30,-66Q-10,-62 -23,-31Q11,-44 47,-28L68,-34L46,-5Q11,7 -42,0','fff3d1')
 p('-21,-17Q3,-34 46,-21Q18,2 -21,-17','edc388')
 e(-41,-54,3,3,'543828');poly([(-53,-54),(-49,-44),(-74,-44)],'e87b2a');end()
for j in range(4):duck(480+j*129,788+j*13,1.22 if not j else .71)
grass(773,441,x0=862)
def sunfl(x,y,z,t):
 l(x,y,x+68,915,'4a682d',z*18)
 g(x,y,z,t)
 for v in [190,274]:
  d=1 if v==190 else -1
  g(0,v,1,37*d)
  p('0,0Q74,-102 188,-32Q151,-33 91,26Q38,53 0,0','548139')
  p('0,0Q84,-32 178,-35','-','9aaf51',4);end()
 for j in range(42):
  g(0,0,round(R(.78,1.15),2),j*360/42)
  p('0,-50Q-42,-107 2,-162Q32,-102 8,-48Z',C(['ffdc4c','ffc428','ef9920','ffe35d']))
  p('0,-39Q-9,-97 2,-144','-','ed982d',2)
  end()
 e(0,0,75,75,'6e3d1d')
 for j in range(510):
  q=j*2.4;v=j**.5*3.21;e(v*S(q),v*K(q),2.2,2.4,C(['ae7628','d99827','63351f']) if j>234 else C(['472a20','835423']))
 end()
for args in [(1390,386,1.45,-9),(1044,533,.96,12),(1582,669,.91,9),(1264,758,.71,-16),(926,808,.49,11)]:sunfl(*args)
save()

start('芭蕉树下的单车','单车 芭蕉 童年 回家 晴天',2)
ridge(616,156);distant(685);field(671,'@grass')
p('0,759Q659,779 1600,682V910H0Z','d1af75')
for j in range(350):
 x=R(-5,1606);y=R(770,914);e(x,y,R(1,9),R(1,3),C(['896947','f7d393']),.53)
for x,y in [(1455,737),(1620,762)]:
 g(x,y)
 poly([(-54,0),(-14,-426),(19,-412),(37,0)],'638042')
 for j in range(13):
  g(0,-361,round(R(.73,1.21),2),R(-201,32))
  p('0,0Q106,-155 240,-161Q377,-145 468,7Q369,-65 283,-37Q113,-3 0,0',C(leaf))
  p('0,0Q260,-201 451,-6','-','d4cd6d',4)
  for i in range(14):
   u=67+i*21;v=-90*S(pi*u/465)
   l(u,v,u+R(29,82),v+R(14,56),'dddb7c',1.6,.48)
  end()
 end()
for j in range(3):
 for i in range(6):
  g(1436+i*14,336+38*j,1,-19+i*7);p('0,0Q1,50 29,62Q-24,62 -14,0Z','eac43b','a49434',1.5);end()
g(1180,717)
e(0,118,350,21,'795b3f',.4)
for x in [-177,176]:
 for i in range(22):
  q=2*pi*i/22;l(x,0,x+108*S(q),108*K(q),'725b43',1.5)
 ring(x,0,113,113,'302e2b',12);ring(x,0,104,104,'eddaab',3)
 e(x,0,11,11,'594938')
line([(-177,0),(-69,-148),(116,-151),(0,0),(-177,0)],'a12d23',12)
line([(-81,-184),(0,0)],'ab3929',12);line([(176,0),(96,-224),(138,-249)],'374843',11)
l(140,-247,82,-237,'362d29',14);e(-81,-183,53,12,'463328',t=4)
ring(0,0,34,34,'4b3a32',6);l(-14,-30,13,37,'554837',6);l(2,38,37,38,'342c29',8)
basket(192,-135,.58)
for i in range(28):e(R(134,257),R(-243,-185),R(5,18),R(6,15),C(['efb340','c04434','ffefc4','739645']))
end()
grass(868);save()

start('溪畔木轮吱呀','水车 河流 村庄 乡愁',1)
ridge(606,207);distant(663);field(659,'@pond')
tree(1520,631,1.86);house(937,644,.62)
for j in range(35):
 x=R(820,1770);bush(x,652,62,42,k=15)
for X in [1237,1169]:
 g(X,542)
 for u in range(24):
  g(0,0,1,u*15)
  if X==1237:poly([(-4,-278),(46,-271),(36,-243),(-12,-245)],'@wood')
  l(0,-2,0,-251,'6a3a24',14);l(-3,-4,-3,-239,'d8995b',4)
  end()
 for v in [211,252]:
  ring(0,0,v,v,'663723',22);ring(0,0,v-7,v-7,'e2a664',5)
 e(0,0,48,48,'6b3c27',s='b36c3e',sw=7);end()
for i in range(24):
 q=i*pi/12;x=1169+260*K(q);y=542+260*S(q)
 l(x,y,x+68,y,'83482c',14);l(x,y-4,x+68,y-4,'e0a360',5)
for d in [-1,1]:
 l(1169,535,1169+d*142,828,'693c2a',32)
 l(1164,535,1164+d*142,828,'cd8d4d',7)
e(1169,542,27,27,'3c3930',s='e3b264',sw=4)
for j in range(410):
 x=R(876,1510);h=R(778,842)
 if x<1020:h-=R(1,148)
 e(x,h,R(1,12),R(1,6),'f6ffef',R(.31,.86))
for x in range(0,1800,90):bush(x,944,99,89,k=29)
save()

start('戴草帽的守望者','稻草人 草帽 麦浪 稻香',1,(995,345,72))
ridge(629,134);distant(719);field(708);grass(682,974,hay)
g(1242,492,1,7)
l(-303,-11,314,-11,'61422c',27);l(0,-105,0,423,'674832',31)
for d in [1,-1]:
 for j in range(46):l(197*d,-14,d*R(236,326),R(-41,46),C(hay),R(2,5))
p('-77,-58L76,-57L232,-51L255,45L79,39L133,232L-106,206L-67,45L-230,52L-236,-42Z','447782')
for j in range(-7,8):
 x=j*29;l(x,-39,x,183 if abs(j)<3 else 41,'bdd2b8',7,.34)
for j in range(-1,7):
 v=j*28;w=222 if j<2 else 79;l(-w,v,w,v+7,'e7debc',6,.44)
p('-97,-39Q33,-21 79,-51Q133,-109 188,-79L228,-90Q162,-96 155,-67Q59,4 -52,2Z','b33426')
e(0,-117,81,86,'e1b777')
for j in range(28):
 u=R(-48,45);v=R(-166,-71)
 l(u,v,u+R(8,16),v+R(-5,7),'906034',1.1,.41)
for u in [-38,31]:
 e(u,-132,7,8,'513028');e(u-2,-134,1.5,1.5,'ffd780')
p('-38,-96Q0,-68 31,-95','-','9d4021',4)
for i in range(6):l(-31+11*i,-95+9*S(i*.58),-28+11*i,-86+9*S(i*.58),'843c1b',2)
for i in range(53):
 u=R(-84,82);l(u,-170,u*1.49,-154+R(-5,42),'cb8b30',3)
g(-9,-188,1,-12);e(0,0,174,32,'bd7933');p('-99,0Q-77,-104 -23,-98Q68,-112 101,0Z','@gold')
for i in range(11):e(0,-6*i,94-i*3,16,'-',s='fbca62',sw=2)
p('-94,-22Q3,-1 89,-20','-','9f4027',15);end();end()
birds(1059,186,1.31)
for j in range(16):grain(R(-50,1700),R(925,973),round(R(.64,1.07),2),R(-19,19))
save()

start('灯笼点亮三合院','老家 晚餐 灯笼 团圆 外婆',4)
ridge(637,151);distant(710);field(701,'@grass')
p('0,871L923,667H1660V931H0Z','754734')
for j in range(230):
 x=R(-41,1615);y=R(730,912);l(x,y,x+R(26,133),y,'f9b55d',3,.19)
house(919,704,.83);house(1376,712,1.57)
tree(1591,657,2.32)
p('604,652Q1210,563 1696,-35','-','362527',5)
def lantern(x,y,z):
 g(x,y,z);e(0,0,216,216,'@light',.43)
 l(0,67,0,137,'e27f33',8);b(-32,-78,64,162,'5a2d1d');e(0,0,67,74,'d24724')
 for i in range(1,5):ring(0,0,16*i,72,'fdaa43',2)
 e(0,0,78,86,'@light');end()
for i in range(7):
 u=.14+i*.128;x=604*(1-u)**2+2420*u*(1-u)+1696*u*u;y=652*(1-u)**2+1126*u*(1-u)-35*u*u
 z=.31+u*1.1;l(x,y,x,y+93*z,'463225',3);lantern(x,y+137*z,z)
for x in [972,1339,1085,1192]:b(x,718,21,142,'512e23')
e(1163,737,252,58,'692e1b');e(1163,715,252,58,'bb6634',s='f2b054',sw=5)
for x,y in [(981,712),(1117,731),(1231,700),(1343,734),(1175,686)]:
 g(x,y,.87);p('-42,0Q-30,56 0,45Q28,56 42,0','ffdeab');e(0,0,41,12,'b76730');e(0,-3,32,12,'fff1c3')
 p('-11,-11Q-39,-42 -19,-64T-13,-113','-','fff9db',8,.23);end()
for x in range(80,960,162):bush(x,923,107,88,k=39)
grass(848,341);save()
(D/'index.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
