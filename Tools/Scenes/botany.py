"""Eighteen small landscapes for flowers, painted as layered vector washes."""
import math, json, random
from pathlib import Path
out=Path("build/art/botany")
out.mkdir(exist_ok=True,parents=True)
book=[]
R=random.uniform
I=random.randint
C=random.choice
def f(x):return str(round(x,2))
def pt(x,y):return f(x)+' '+f(y)
def c(col):return col if col=='none' else ('url(#'+col[1:]+')' if col.startswith('@') else '#'+col)
def add(t): art.append(t)
def g(x=0,y=0,a=0,s=1,t=None,o=1):
    add(f'<g transform="translate({pt(x,y)}) rotate({f(a)}) scale({pt(s,s if t==None else t)})" opacity="{f(o)}">')
def end():add('</g>')
def grad(k,colors,r=False,side=False):
    tag='radialGradient' if r else 'linearGradient'
    v='' if r else (' x2="100%" y2="0%"' if side else ' x2="0%" y2="100%"')
    colors=colors.split()
    defs.append('<'+tag+' id="'+k+'"'+v+'>'+''.join(f'<stop offset="{i/(len(colors)-1)}" stop-color="#{b.split("/")[0]}" stop-opacity="{b.split("/")[-1] if "/" in b else 1}"/>' for i,b in enumerate(colors))+'</'+tag+'>')
    return '@'+k
def wash(colors,r=False,side=False):
    if (colors,r,side) not in cache:cache[colors,r,side]=grad('w'+str(len(cache)),colors,r,side)
    return cache[colors,r,side]
def p(d,b,o=1,l='none',w=1):add(f'<path d="{d}" fill="{c(b)}" stroke="{c(l)}" stroke-width="{f(w)}" opacity="{f(o)}"/>')
def line(d,b,w=1,o=1): p(d,'none',o,b,w)
def e(x,y,r,h,b,o=1,a=0):
    t=f' transform="rotate({f(a)} {pt(x,y)})"' if a else ''
    add(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r)}" ry="{f(h)}" fill="{c(b)}" opacity="{f(o)}"{t}/>')
def rect(x,y,w,h,b,o=1):add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{c(b)}" opacity="{f(o)}"/>')
def dot(x,y,r,b,o=1):e(x,y,r,r,b,o)
def glow(x,y,r,b,opacity=.7):dot(x,y,r,wash(b+' '+b+'/0',True),opacity)
def start(title,tags,colors,night=False):
    global art,defs,cache,nighttime
    art=[];defs=[];cache={};nighttime=night
    random.seed(779+len(book))
    book.append(dict(title=title,tags=tags,tone='dark' if night else 'light'))
    rect(0,0,1600,900,wash(colors))
    if night:
        for _ in range(145):
            x=R(0,1600);dot(x,R(10,565),R(.4,2.1),'fff9cb',R(.07,.22 if x<850 else .82))
    else:
        glow(1130,295,580,'fffadc')
        for i in range(65):
            x=R(760,1690);y=R(-20,530)
            e(x,y,R(10,190),R(1,11),'fffefa',R(.05,.22),-18)
def finish():
    # paper flecks, airborne pollen and glints
    for _ in range(1050):
        x=R(0,1600); y=R(0,900)
        e(x,y,R(1,4),R(.4,1.2),C(['fffef8','423a4b']),R(.02,.105),-23)
    for _ in range(70):
        x=R(0,1600);y=R(330 if x>880 else 590,910)
        dot(x,y,R(1,5),'fffcc6',R(.22,.82))
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round"><defs>'+''.join(defs)+'</defs>'+''.join(art)+'</svg>'
    (out/('%02d.svg'%(len(book)-1))).write_text(svg)
def ridge(y,b,amp=50,slope=0,rough=7):
    h=lambda x:y+amp*(math.sin(x/178+1)*.37+math.cos(x/314)*.48+math.sin(x/61)*.15)-slope*x/1600
    pts=[pt(x,h(x)+R(-rough,rough)) for x in range(-12,1620,12)]
    p('M'+' L'.join(pts)+' V920 H-12 Z',b)
def mist(y=615):
    ridge(y,'cec4bd',52,85);ridge(y+44,'9fb8b2',65,110);ridge(y+68,'759b94',53,64)
    rect(0,y-140,1600,240,wash('ffeedb/0 ffeedb/.8'))
def water(y,b='fef4cf 9ccfce 438d99',flash='fffbca'):
    rect(0,y,1600,940-y,wash(b))
    for _ in range(205):
        x=R(-80,1660); v=R(y,910)
        e(x,v,R(4,85),R(.45,2),flash,R(.09,.73)*(1 if abs(x-1090)<130 else .47))
def foliage(x,y,w,h,palette='315c51 57805e 749653 a6b560',n=80):
    colors=palette.split()
    e(x,y,w,h,wash(' '.join(colors[::-1])))
    for _ in range(n):
        a=R(0,6.28); r=R(.2,1.07);t=math.sin(a)*r
        e(x+math.cos(a)*r*w,y+t*h,w*R(.028,.14),w*R(.02,.075),colors[max(0,min(len(colors)-1,int((.55-t*.4+R(-.23,.23))*len(colors))))],R(.55,1),R(-60,65))
def leaf(x,y,a,s,b='204f42 5b8952 9fae5d',fat=1):
    g(x,y,a,s*fat,s)
    p('M0 0 C-11 -28 -44 -49 8 -103 C1 -83 52 -41 0 0',wash(' '.join(b.split()[::-1])))
    p('M0 0 Q-5 -49 8 -103 C1 -83 52 -41 0 0','163f44',.24)
    line('M-1 7 Q0 -55 7 -91 M1 -26 l-15 -19 M2 -42 l17 -19 M3 -55 l-11 -15','ede6ac',1.4,.5)
    end()
def stem(x,y,bx,by,w=5,l='47683d',leaves=2,color='214637 588047 a9b661'):
    dx=bx-x;dy=by-y;bow=R(-.27,.27)*dy
    d='M'+pt(x,y)+' q'+pt(dx*.5+bow,dy*.5)+' '+pt(dx,dy)
    line(d,l,w);line(d,'ffffd6',w*.28,.4)
    for j in range(leaves):
        t=(j+1)/(leaves+1)
        leaf(x+t*dx+2*bow*t*(1-t),y+t*dy,(-1)**j*R(37,81),min(1.56,w*.15,dy/160)*R(.7,1.35),color)
cream='fffff6 fff9d9 bfa879';pink='fff4e5 fea1aa de5375';red='ffc38a e94646 8a1943';gold='fff39d ffb62c d96b13';lilac='f6ddff b99aea 674ba0'
def bloom(x,y,r,pal=cream,n=9,k=1,a=0,typ='round',core='ffdf5e b87213 9f521d'):
    g(x,y,a,r/100,r/100*k)
    W=R(225,285)/n
    for i in range(n):
        g(0,0,i*360/n+R(-5,5),W/30*R(.8,1.18),R(.8,1.07))
        d={'round':'M0 5 C-17 -20 -53 -96 -9 -99 Q1 -89 8 -101 C54 -102 25 -14 0 5','sharp':'M0 7 C-19 -9 -41 -52 9 -108 C8 -75 54 -41 0 7','silk':'M0 3 C-10 -19 -48 -50 -31 -80 Q-35 -95 -20 -93 Q-11 -106 -1 -98 Q19 -109 21 -96 Q40 -98 29 -77 Q33 -41 0 3'}[typ]
        p(d,wash(pal),.96)
        p('M0 0 Q-26 -52 -14 -87 Q-14 -53 0 0 M2 2 Q24 -49 12 -82 Q27 -36 2 2','ffffff',.37)
        line('M0 -10 Q1 -37 -3 -73 M-2 -11 Q-20 -46 -18 -58 M8 -31 Q15 -46 13 -61',pal.split()[-1],1,.37)
        end()
    if core:
        dot(0,0,20,wash(core,True))
        for j in range(19):
            t=j*2.4;l=math.sqrt(j)*4.8
            dot(math.sin(t)*l,math.cos(t)*l,R(1.5,3.9),C(core.split()))
    end()
def butterfly(x,y,s,a=0,b='ffcc66 da5d30'):
    g(x,y,a,s)
    for side in [-1,1]:
        g(0,0,0,side,1)
        p('M0 0 C13 -39 58 -59 47 -23 Q44 -5 26 0 C45 13 25 41 10 25 Q4 22 0 0',wash(b),1,'533b43',3)
        line('M0 0 L44 -39 M0 0 L44 -19 M0 0 L25 1 M0 0 L22 27 M0 -9 Q3 -23 10 -26','553738',1.3)
        for i in range(5):dot(42-i*3,-30+6*i,1.8,'fff5ce')
        end()
    e(0,2,3,16,'392c32');end()
def meadow(y,b='aec76b 6b994f 264e47',colors='fff0ac fffedc eeb969',n=360):
    ridge(y,wash(b),26,20,3)
    for _ in range(n):
        x=R(-6,1610);v=R(y-2,925);h=R(.12,.34)*(v-y+45)
        dx=R(-.55,.55)*h
        p('M'+pt(x,v)+' q'+pt(dx*.7,-h*.7)+' '+pt(dx,-h)+' l'+pt(-dx+R(1,10),h),C(b.split()),.6)
        if R(0,1)>.42:e(x+dx,v-h,R(2,6)+h*.047,R(1,4)+h*.03,C(colors.split()),R(.52,1),R(-30,30))
def cottage(x,y,s):
    g(x,y,0,s)
    rect(-60,-70,120,70,'fff1c5')
    p('M-70 -69 L-36 -115 H45 L75 -69Z','a24e3f')
    p('M-61 0 V-70 L-32 -108 L-1 -70 V0Z','ebc897')
    rect(-40,-44,19,44,'754939')
    for x in [8,39]:rect(x,-49,14,22,'4f655a')
    rect(22,-133,12,29,'a7674c');end()
# 00
start('春樱过桥','樱花 河畔 春天 花海 浪漫','fae7e3 fff5dc fbc79d')
mist();water(648)
p('M566 710 Q975 465 1506 653 L1506 750 Q1007 508 566 758Z','996456')
for i in range(29):
    x=566+33*i;t=i/28;y=710-473*t+415*t*t
    line('M'+pt(x,y)+'v-33','803f36',6)
line('M566 679 Q975 434 1506 622','b14d3b',10)
foliage(1458,616,230,114)
p("M-3 671Q200 693 468 682Q627 678 726 753Q398 756 142 793L-3 801Z",wash("b0bc6a 6e9b6d 42665b"))
for x in range(0,608,86):foliage(x,699,88,32,"537651 7a9961 a6bc6d b8c97b",26)
for x in (729,1300):line("M"+str(x)+" 662v83","984e3c",17)
meadow(852)
p('M1640 -25 Q1388 113 1263 123 L1050 107 L1245 142 Q1094 239 890 287 Q1145 239 1315 152 Q1488 141 1620 88Z','5c3947')
for i in range(14):
    x=R(982,1630);y=151+(1350-x)*.41+R(-95,85)
    line('M'+pt(x,y)+'q68 -55 191 -66','6c464c',R(3,8))
    for _ in range(9):
        bloom(x+R(-72,73),y+R(-65,65),R(11,43),C([pink,'fffaf4 ffdfe6 c76c83']),5,R(.55,1),R(0,180))
for _ in range(70):
    x=R(0,1600);e(x,R(620 if x<840 else 321,913),R(4,14),4,'ffc2c8',.92,R(-40,45))
finish()
# 01
start('雨停在绣球径','绣球花 篱笆 雨后 园游会','d6e9e3 f3f5df b3ccb7')
mist();meadow(692)
p('M705 688 L925 688 Q701 772 1217 900 H265 Q271 820 705 688',wash('dacbb0 f8e5bd'))
for y in [570,698]:rect(850,y,760,28,'b9a587')
for i in range(9):
    x=848+98*i
    p(f'M{x} 800v-300l31 -34l31 34v300Z',wash('fff7dd d4c5a3 837f67'),1,'fffce8',4)
foliage(1342,840,403,260)
for j in range(22):leaf(R(945,1599),R(760,995),R(-90,90),R(.8,2.4),'0c4140 1d6b60 82a262',1.4)
for x,y,r,col in [(1338,365,168,'edf6fe 8999d4 514592'),(1554,570,121,lilac),(1060,551,145,'ebfffd 78b5d3 36589e'),(1322,661,135,'ffeefc dca0c8 884e94')]:
    dot(x,y,r,wash(col,True))
    for i in reversed(range(58)):
        t=i*2.4;l=math.sqrt(i/58)*r;xx=x+math.cos(t)*l;yy=y+math.sin(t)*l
        bloom(xx,yy,R(.14,.24)*r,col,4,R(.69,1),t*57)
        if i%5==0:dot(xx+10,yy+8,4,'ffffff',.88)
butterfly(1026,306,.74,-24,'fff6b3 fff4e8')
finish()
# 02
start('雏菊野餐篮','雏菊 野餐 晴天 草原','c6e5ec fff6de ffecb3')
mist();meadow(712)
p('M-10 790L1184 705L1711 886V901H0Z','fff4de')
for i in range(20):line('M'+pt(i*78,790-i*5)+'l180 180','cb7265',24,.42)
for i in range(3):line('M0 '+str(815+48*i)+'l1280 -88','d46a5d',20,.45)
e(1190,825,350,54,'724033',.18)
d='M1008 578 C900 16 1472 38 1426 577'
line(d,'88512f',32);line(d,'edb35c',19);line(d,'fff2af',4)
for _ in range(32):leaf(R(1010,1399),R(501,645),R(-94,94),R(.9,2.2))
for i in range(26):
    x=R(940,1490);y=R(344,563)
    stem(x,y,1204,661,4,leaves=0)
    bloom(x,y,R(33,77),cream,I(11,16),R(.54,1),R(-35,35))
p('M946 550Q1194 605 1474 550L1410 794Q1222 865 1015 794Z',wash('976035 dc9f50 f6d994 d9a558 9a572e',side=True))
for i in range(16):line('M'+pt(964+i*33,566)+' L'+pt(1017+i*26,797),'724022',7,.6)
for i in range(15):
    y=553+16*i;d='M'+pt(951+i*4,y)+' q'+pt(259-i*4,69)+' '+pt(518-i*8,0)
    line(d,'814e33',11,.78);line(d,'ffdb92',6,.85)
line('M944 549 Q1210 615 1475 549','b27338',31);line('M944 543 Q1210 609 1475 543','ffde91',9)
butterfly(891,387,.75,-18)
finish()
# 03
def seed(x,y,a,s,floss='ffffee',d='775437'):
    g(x,y,a,s)
    line('M0 3 Q4 -26 0 -71',floss,1.8,.85)
    e(0,1,2,8,d,.91,10)
    for j in range(-7,8):line('M0 -67 Q'+pt(j,-69)+' '+pt(j*2.8,-81+.3*j*j),floss,R(.7,1.65),.92)
    end()
start('风把约定吹远','蒲公英的约定 山谷 晚霞 希望','ffe3ca fff1cb f1ac76 af7479')
glow(1030,465,398,'fffdb5')
dot(1030,465,103,'fff9d6')
ridge(633,'deb294',55,87);ridge(711,'bd8780',92,101);ridge(781,'896879',67,107)
meadow(854,'bc865e 765760 443a52','ffc287 fff5bf',430)
for x,y,w in [(1128,488,1.42),(1457,647,1.02),(956,747,.76)]:
    stem(x,y,x+78,946,w*7,'66404c',0)
    glow(x,y,156*w,'fffbe3',.48)
    dot(x,y,16*w,'8e594a')
    for j in range(103):
        a=j*2.4
        g(x,y,a*57.295)
        seed(0,R(-15,-3),R(-4,4),(.2+.83*math.sqrt(j/103))*w)
        end()
for i in range(19):seed(R(891,1602),R(47,345),R(-80,50),R(.4,.93),'fffefa','9b6657')
for i in range(70):
    x=R(5,1668);y=R(783,949)
    g(x,y,R(-57,-20),R(.46,.89));line('M0 0V156','71454c',3)
    for t in range(8):e((-1)**t*4,8*t-38,4,11,C(['b77251','eebb7b','ffdb92']),1,(-1)**t*28)
    end()
finish()
# 04
def rose(x,y,r,col=red,a=0):
    g(x,y,a,r/100)
    dot(0,0,78,col.split()[-1])
    for j in range(18):
        g(0,0,j*138,1-j*.049)
        p('M-79 38 C-132 -45 -58 -103 -21 -93 Q3 -112 47 -93 Q112 -66 68 10 Q57 -70 -26 -58 Q-78 -43 -79 38',wash(col))
        line('M-86 -40 Q-54 -89 -21 -89 Q20 -105 59 -79',col.split()[0],4,.76)
        end()
    end()
start('蔷薇门后的午后','玫瑰花 蔷薇 庭院 浪漫 园游会','fff1cf ffe9c5 bfc579')
mist(635);meadow(711)
cottage(1198,697,1.3)
p('M1164 693Q1331 740 546 915H1274Q1150 859 1243 693Z',wash('eed98f fff2d1'))
for x in range(0,1000,97):foliage(x,739,98,69,'627849 96ab54 bac56a d8d877',48)
for w,d in [(57,'704e40'),(38,'dfb072'),(20,'ffe1a2')]:line('M918 810V439C918 58 1488 58 1488 439V861',d,w)
roses=[]
for shift in [-1,1]:
    for i in range(19):
        if i<10:x,y=1203+285*shift,835-i*44
        else:
            a=(i-9)*.18;x,y=1203+shift*285*math.cos(a),439-285*math.sin(a)
        foliage(x,y,70,63,'153f39 32614c 6f9351 a1b75c',22)
        for j in range(4):leaf(x,y,R(-178,180),R(.39,1.13))
        for j in range(2):roses.append((x+R(-75,75),y+R(-51,51),R(18,51),C([pink,red,'fff4e8 fbc6ba dc545a']),R(0,180)))
for pos in roses:rose(*pos)
for i in range(23):rose(R(0,571),R(717,775),R(12,24),C([pink,red]))
butterfly(1092,444,.63,-32)
finish()
# 05
def moon(x,y,r):
    glow(x,y,r*3.5,'fff8da',.35)
    dot(x,y,r,wash('fffef0 ffe6b9'))
    for i in range(13):e(x+R(-.56,.56)*r,y+R(-.52,.52)*r,R(2,.26*r),R(2,.1*r),'ebbc9c',.135)
def pad(x,y,s):
    g(x,y,0,s,s*.4)
    p('M0 0L139 -23 A141 102 0 1 0 130 39Z',wash('58998a 285959 0c393d'),1,'699b78',2)
    for a in range(40,337,26):line('M0 0Q'+pt(math.cos(a/57)*50,math.sin(a/57)*30)+' '+pt(math.cos(a/57)*135,math.sin(a/57)*94),'a9c186',1.7,.35)
    for i in range(4):
        x=R(-99,0);y=R(-53,53);dot(x,y,R(3,7),'b9e9d0',.51);dot(x-1,y-2,2,'fffff7')
    end()
def lotus(x,y,s,pal='fffdf6 f8acb9 8b5488'):
    g(x,y,0,s)
    for j in [0,-23,23,-49,49,-70,70,-83,83,-41,41,-16,16]:
        g(0,0,j,.89,.73 if abs(j) in [41,16] else 1)
        p('M0 0C-64 -16 -49 -89 3 -153Q7 -140 26 -115Q83 -26 0 0',wash(pal),.97,'fff3da',1.13)
        for k in range(5):line(f'M0 -4Q{(k-2)*25} -61 3 -149',pal.split()[1],1,.66)
        end()
    e(0,0,83,10,'fdedda',.23)
    end()
start('荷塘落月','夜曲 荷花 月光 宁静 青花瓷','0b1836 20305a 485487 7194aa',True)
moon(1240,240,108)
ridge(639,'202c50',56,92);ridge(651,'162842',49,49)
water(645,'445e84 234361 0c2438')
for _ in range(66):e(R(1185,1285),R(646,786),R(3,88),2,'f8e9bf',R(.2,.83))
for i in range(22):pad(R(-100,1650),R(724,956),R(.41,1.55))
for x,y,s in [(1438,573,1.03),(1028,746,1.66),(689,843,.62)]:
    stem(x,y,x+4,y+219,8,'4e7463',0)
    lotus(x,y,s)
for i in range(36):
    x=R(0,1600);y=R(450 if x>875 else 674,916);glow(x,y,26,'e9ee77',.53);dot(x,y,3,'fffddb')
finish()
# 06
def sunflower(x,y,s,a):
    stem(x,y,x-27,949,18*s,'4e6432',3)
    bloom(x,y,177*s,gold,28,.83,a,'sharp',None)
    bloom(x,y,147*s,'fff655 ffc926 cb5d1e',21,.85,a+6,'sharp',None)
    g(x,y,a,s,s*.86)
    dot(0,0,78,wash('512c2d 7d4024 9e5119 663224',True))
    for j in range(435):
        a=j*2.399;t=3.56*math.sqrt(j);e(t*math.cos(a),t*math.sin(a),1.9,3,C(['ffc351','482729','e89421']),R(.45,.92),a*57)
    end()
start('向日葵的早班车','向日葵 夏天 火车 稻香 远行','bce0eb f7f5cd f4cf69')
mist(625);meadow(699,'e3cc60 738b37 52613b','ffcc1e ffc853 e2a026')
line('M-10 730L980 655','64554b',17)
g(-4,710,-4.4)
for i in range(5):
    x=i*169
    rect(x,-69,163,72,'a33f32')
    rect(x,-70,163,45,'fff5cf')
    rect(x,-73,163,7,'685043')
    for j in range(6):rect(x+6+26*j,-61,19,27,'4b6a69')
    for j in (28,134):dot(x+j,8,11,'3a3230')
end()
for i in range(114):
    x=R(-40,1680);y=R(765,919);r=R(5,17)
    dot(x,y,r,'ffcd26');dot(x,y,r*.51,'7c4e1f')
for x,y,s,a in [(1512,506,.87,-32),(1170,334,1.28,13),(950,697,.7,-29),(1354,781,.89,31)]:
    sunflower(x,y,s,a)
butterfly(934,382,.68,-13,'fffbd2 fffff0')
finish()
# 07
def tulip(x,y,a,s,pal):
    g(x,y,a,s)
    p('M0 3C-68 0 -46 -90 -56 -131Q-10 -124 18 -65L49 -114Q72 -10 0 3',wash(pal))
    p('M0 0Q-58 -24 -17 -144Q81 -52 0 0',wash(pal),.99)
    p('M0 0Q-81 -5 -50 -129Q1 -81 0 0',wash(pal),.89)
    p('M-2 0Q57 1 54 -134Q0 -102 -2 0',wash(pal))
    line('M1 -14Q14 -86 48 -120M-2 -15Q-7 -83 -47 -123','fff8c8',3,.52)
    end()
start('窗前的郁金香','花束 阳光 窗台 可爱女人','fff1d6 fbf5e3 e5b577')
rect(860,0,740,760,wash('9dd7dc fdfacf'))
rect(860,573,740,169,"94a856")
for x in range(899,1730,93):foliage(x,544,130,140,'94a856 b3b863 dddf85 eaea97',33)
for x in [850,1312,1586]:
    rect(x,0,31,746,'bd936a');rect(x+10,0,33,746,'fff9de')
rect(884,288,734,42,'fff1d7')
p('M868 0H1092Q1018 77 1047 206Q1036 565 738 760H0V0Z',wash('fff4dd fff9ec f4ddc6'),.85)
for i in range(6):line(f'M{900+i*36} 0Q{842+i*38} 525 {579+i*36} 766','fffafa',19,.29)
rect(0,733,1600,168,wash('e1a673 f6c896'))
for i in range(26):e(R(0,1600),R(748,912),R(27,163),1,'a27451',.27)
e(1158,828,344,32,'8a492d',.23,-4)
for x,y,a in [(999,425,-43),(1471,458,38),(1257,292,7),(1373,345,23),(1107,316,-16),(1205,470,-8),(1329,490,9)]:
    stem(x,y,1244,629,8)
    tulip(x,y,a,R(.81,1.16),C([red,pink,'fff8bc ffc359 f18e39']))
for a in [-87,-60,-33,31,57,79]:leaf(1244,604,a,2.13,'275749 609347 acbd56',.66)
p('M1166 509Q1175 571 1123 656Q1048 783 1155 827Q1259 848 1334 824Q1423 769 1370 667Q1318 567 1328 509Z',wash('225950 98c7aa e8f4cf 8ac7b8 4f9993 325f62',side=True))
e(1249,509,84,9,'a9e0c3',.73)
line('M1145 676Q1104 781 1173 798','fffce0',15,.67)
g(741,805,-83,.72)
line('M0 1Q-66 128 7 439','52793c',8)
leaf(-23,157,-132,1.74)
tulip(0,0,-5,1,red)
end()
finish()
# 08
def lamp(x,y,s):
    g(x,y,0,s)
    glow(0,0,204,'ffc673',.47)
    line('M0 -75V-460','3a253b',4)
    e(0,0,58,83,wash('ffeba5 ffc073 dd5335',True))
    for i in range(-4,5):
        line(f'M{i*5} -79Q{i*23} 0 {i*5} 79','882d38',2,.55)
    for t in (-86,76):rect(-26,t,52,12,'51283a')
    line('M0 88v69','df6b43',6)
    end()
start('藤萝廊下灯','紫藤 灯笼 夜色 烟花易冷 夏夜','11172f 27224d 523354 9d5274',True)
ridge(682,'231e3a',42,56)
water(720,'522d4d 211c39 151630','ffc177')
for i in range(54):e(R(830,1394),R(747,911),R(3,33),1.5,'f79862',R(.11,.49))
for x in (955,1512):
    rect(x,126,49,796,wash('120f26 482943 774348',side=True))
    line(f'M{x+18} 348l{170 if x<1100 else -180} -206','291c32',32)
rect(871,117,756,56,'392036')
rect(844,99,805,17,'643145')
lamp(1103,571,.63);lamp(1395,491,1.1)
for i in range(31):
    x=900+i*24;length=R(148,537)
    line('M'+pt(x,50)+'v'+f(length),'4d4569',2)
    for j in range(28):
        k=1-j/38
        xx=x+R(-29,29)*k; yy=50+j*length/27
        e(xx,yy,k*13,k*21,wash(C(['7d64ad 462a82','e9b1ec 805bb4','a783d6 6e4bad'])),.91,R(-38,38))
        e(xx+4,yy-6,k*7,k*9,'ffe0e9',.36)
for j in range(83):leaf(R(892,1610),R(-17,109),R(62,290),R(.47,1.23),'202443 26444e 427a69')
for j in range(72):
    x=R(0,1600);y=R(560 if x>860 else 667,910);glow(x,y,19,'ffbe65',.39);dot(x,y,R(1,3),'ffeaa2')
finish()
# 09
start('高原的虞美人','雪山 虞美人 花海 晴天','d6eced fffddd e3e6a5')
p('M0 648L202 564L390 650L741 559L834 586L940 433L1018 469L1200 237L1378 437L1486 371L1600 452V900H0Z',wash('8b909f b8bbc4 f9e7cb'))
p('M886 509L940 433L1018 469L1200 237L1378 437L1486 371L1600 452L1488 406L1400 487L1348 445L1312 493L1254 394L1267 462L1198 326L1171 385L1148 355L1108 446L1125 397L1032 528L949 466Z','fffff4')
ridge(690,'83917d',65,59);meadow(727,'c4b659 798642 365040','db352d ff7052 ffce64',582)
for i in range(57):
    x=R(-20,1600);y=R(751,942)
    bloom(x,y,R(11,34),'ffb167 f15a30 c72e25',5,R(.37,.82),R(-13,17),'silk','f9d34c 532033 301a24')
for x,y,s in [(1428,375,132),(1037,572,104),(1241,695,153),(1491,744,81),(710,815,66),(1572,533,74),(160,813,72)]:
    stem(x,y,x+R(-100,78),944,6,'41563b',1)
    bloom(x,y,s,'ffac77 f04532 b92032',6,.8,R(-28,28),'silk','ffe58a 522234 1f1426')
    for j in range(19):
        t=6.28*j/19;dot(x+s*.25*math.cos(t),y+s*.19*math.sin(t),s*.031,'371929')
butterfly(1147,455,.86,-14,'fffad6 f4cd80')
finish()
# 10
def branch(d,w):
    line(d,'49323a',w)
    line(d,'976453',w*.37,.52)
start('檐雪照红梅','冬天 梅花 雪 白色风车 发如雪','c3d8e2 f3f3eb fbe4dd')
mist(645)
p('M0 724L1600 438V900H0Z',wash('904545 be6557 dd8666'))
for i in [0,99,330,754,1430]:
    line(f'M{i} {735-int(i*.178)}v268','923d3f',23,.49)
for w,y,b in [(48,705,'444350'),(19,679,'798396'),(17,663,'fffef7')]:line(f'M0 {y}l1600 -286',b,w)
for x in range(0,1630,27):e(x,705-x*.179,11,13,'8c8185')
ridge(862,'fff7f3',28,39)
p('M1650 909L1397 564L1304 371L1124 254L1227 344L1131 343L1253 380L1325 452L1377 604L1272 562L1070 570L1225 588L1397 679L1548 910Z','493740')
for x,y,xx,yy in [(1333,430,922,302),(1402,626,979,516),(1260,350,1203,92),(1432,645,1477,218),(1147,343,893,185),(1524,804,1257,668)]:
    branch('M'+pt(x,y)+'L'+pt(xx,yy),9)
    for i in range(6):
        t=R(.15,1);u=x+(xx-x)*t;v=y+(yy-y)*t
        a=R(-93,58);b=R(-84,34)
        branch('M'+pt(u,v)+'l'+pt(a,b),4)
        for j in range(3):bloom(u+a+R(-29,21),v+b+R(-17,15),R(11,33),'ffb9af e23d49 9f1642',5,R(.69,1),R(0,90))
        e(u+a,v+b-24,23,6,'fffcf7',.92,-8)
for i in range(155):dot(R(0,1600),R(0,900),R(1,6),'fffefa',R(.4,1))
finish()
# 11
start('玉兰枝头的信使','木兰 花鸟 月亮 安静','101832 23395b 496c89 92b1b0',True)
moon(1288,315,193)
ridge(731,'354556',82,45)
ridge(864,'1c2b3c',98,51)
p('M1620 905L1412 571L1227 503L953 493L1214 533L1397 612L1517 910Z','302738')
for x,y,xx,yy in [(1473,729,1011,732),(1426,645,1527,349),(1105,513,917,380),(1554,856,1224,824),(1516,456,1462,191),(1546,896,1450,729)]:
    branch('M'+pt(x,y)+'L'+pt(xx,yy),14)
    for j in range(3):
        u=xx+R(-60,65);v=yy+R(-44,40)
        branch('M'+pt(xx,yy)+'L'+pt(u,v),7)
        leaf(u,v,R(-90,80),R(.56,1.23),'2d3c3c 57705b 959254')
        g(u,v,R(-67,65),R(.4,.81));lotus(0,0,.86,'fffaec fce7d9 c87e93');end()
# songbird
g(1190,434,7)
line('M-24 31l-11 49M10 31l-6 51','433043',5)
p('M-43 16L-185 72L-174 86L-26 49Z','172334')
e(0,0,86,56,wash('473343 d68d57 f9deb4'),1,-27)
dot(51,-54,46,'1b273a')
p('M81 -65L139 -57L82 -46Z','d5874b')
e(56,-58,6,6,'fff5d2');dot(56,-58,4,'251930')
p('M16 -18Q-64 -37 -141 51Q-7 57 16 -18','223047')
p('M1 -5Q-31 -4 -77 28L-32 21Z','eee2c8')
end()
finish()
# 12
start('薰衣草与石屋','薰衣草 田野 浪漫 回忆','ffe0cd fff3cc e8ac84')
mist(620)
ridge(649,"9a9552",22,70);cottage(1234,601,1.79)
for x,y,s in [(934,596,.83),(976,594,1.31),(1421,584,1.4),(1503,604,.95),(1552,605,.77)]:
    rect(x-5,y-63,10,78,'504536')
    foliage(x,y-117*s,33*s,140*s,'253b38 415632 617239 818748')
rect(0,606,1600,299,"898753")
for i in range(-6,5):
    x=1205+i*97;dx=272*i
    p('M'+pt(x,606)+' q'+pt(dx*.66,87)+' '+pt(dx-141,357)+'h350 Q'+pt(x+40+dx*.7,653)+' '+pt(x+67,606)+'Z',wash('97749d 7c5382 423454'))
    for j in range(123):
        t=R(0,1);xx=x+dx*(1.32*t-.32*t*t)+R(-137,137)*t;yy=610+t*310
        if -45<xx<1660:
            e(xx,yy,R(1,6)+6*t,4+12*t,C(['bf94d4','9b74b5','725692','ded1fa','8264a0']),.79,R(-28,28))
for i in range(75):
    x=R(0,1600);y=R(791,950)
    g(x,y,R(-37,30),R(.36,1))
    line('M0 -55V406','606545',4)
    for j in range(13):
        e((-1)**j*6,j*8-63,6,12,C(['977bd1','644787','ceace6','ad80ce']),.97,(-1)**j*24)
    end()
finish()
# 13
start('山茶初沏','山茶花 下午茶 爷爷泡的茶 茶壶','f3ddd0 fff1d8 f7c99e')
for i in range(33):
    x=R(890,1710);y=R(20,622)
    dot(x,y,R(12,86),'fffde2',.27)
rect(0,691,1600,209,wash('c18762 96563e 844533'))
for i in range(47):e(R(0,1600),R(691,910),R(10,260),R(.6,4),'ffce9a',.2)
camellias=[]
for x,y,a in [(963,405,-58),(1111,288,-29),(1242,228,-18),(1445,363,39),(1489,288,48),(1314,381,3)]:
    stem(x,y,1259,634,9,'623939',0)
    for i in range(3):leaf(x+R(-30,33),y+R(20,89),a+R(-79,99),R(.8,1.61),'153833 356451 618e56')
    camellias.append((x,y))
for x,y in camellias:
    for r,j in [(91,9),(68,8),(44,7)]:bloom(x,y,r,C([red,'ffaf89 f14e44 aa2435']),j,.85,R(-48,48),'silk')
    dot(x,y,14,'e7be5b')
clay=wash('355874 72a6ac d3ede0 b7daca 618994 2a5162',side=True)
e(1239,798,275,36,'622d32',.45)
for w,b in [(48,'284359'),(40,'92c7bb'),(14,'d7e8d0')]:line('M1412 560C1661 396 1596 757 1400 744',b,w)
p('M1127 625Q984 666 932 521L862 511Q901 704 1099 731Z',clay)
p('M1094 506 Q1124 549 1075 595C967 706 1101 807 1195 812H1349C1483 792 1546 673 1436 585Q1392 552 1428 506Z',clay)
e(1261,506,168,19,'537679')
line('M1094 510Q1242 548 1428 510M1082 597Q1242 654 1443 597M1105 778Q1242 825 1426 778','e7bf76',7)
for x in range(1120,1441,40):line(f'M{x} 652q-26 34 0 67q25 -34 0 -67','37717a',4,.7)
e(771,841,214,32,'ecdbc0');e(771,833,169,23,'79989b')
p('M633 727Q654 845 725 845H804Q871 820 898 727Z',clay)
e(765,727,133,21,'dbe6d7');e(765,732,116,16,'9f5326')
for i in range(3):line(f'M{732+32*i} 707q-29 -53 8 -103q29 -35 -16 -98','fffce1',9,.44)
finish()
# 14
start('风中的白百合','海岸 灯塔 白百合 珊瑚海 花海','bfdee8 fff6e3 9ccdd8')
water(584,'8dbfce 76b5bc 397a87')
dot(1335,251,95,'fff6db')
p('M567 707Q995 607 1033 512L1320 520L1600 410V910H1128Z',wash('92a578 635943 4d4242'))
for i in range(20):
    x=R(910,1622);y=596+max(0,1010-x)*.6
    p("M"+pt(x,y)+"l-25 36 21 95 56 -87Z",C(["6f634d","453b3a","988569"]),.54)
for i in range(15):foliage(1020+i*46,555-i*2,53,23,"525637 727c45 9f9f58 b4b350",22)
g(1136,539)
p('M-71 0L-36 -258H36L71 0Z',wash('fff9de f9e1bc b8a79a',side=True))
p('M-56 -92L-45 -174H45L56 -92Z','b84936')
rect(-48,-323,96,74,'3a4d53')
rect(-33,-315,66,51,'ffde89')
rect(-58,-261,116,16,'873b32')
p('M-63 -323L0 -370L63 -323Z','ae4834')
rect(-13,-59,26,59,'48363b')
for x in [-31,-10,10,31]:rect(x,-317,3,60,'42383a')
end()
for x,y,s in [(946,291,.8),(907,360,.5),(1437,144,1)]:
    g(x,y,-13,s);p('M-55 -27Q-11 -16 0 2Q21 -36 61 -31Q25 -34 0 -13Q-11 -29 -55 -27','526265');end()
meadow(839,'8da345 5f7740 234839')
for i in range(27):leaf(R(888,1640),R(879,990),R(-78,81),R(1.4,3.1),'255044 608b52 adae47',.56)
for x,y,s in [(1410,465,1.47),(1150,676,1.31),(1520,768,1.05),(843,826,.82)]:
    stem(x,y,x+36,970,8,leaves=1)
    bloom(x,y,145*s,'fffffd fffef0 eaefae 9dab54',6,.91,R(-41,41),'sharp',None)
    for j in range(6):
        d=R(-46,46)*s;h=R(-61,-13)*s
        line('M'+pt(x,y)+'q'+pt(d*.3,h*1.2)+' '+pt(d,h),'b49743',3)
        e(x+d,y+h,4*s,10*s,'aa5321',1,R(8,55))
finish()
# 15
start('蓝鸢尾与木舟','鸢尾 湖边 小船 江南 青花瓷','e0e9de fff3d4 93b8aa')
mist(599);water(629,'ebdfbe 95bcb9 628d8c')
for i in range(21):
    x=R(1038,1680);l=R(97,498);d='M'+pt(x,-5)+'q'+pt(-88,l/2)+' '+pt(-36,l)
    line(d,'628968',3)
    for j in range(17):
        a=j/17
        e(x-176*a*(1-a)-36*a*a,l*a,5,28,C(['78965b','a0ad68','617f52']),.89,R(-44,41))
g(772,716,-4)
e(0,25,241,15,'334d53',.39)
p('M-232 -58Q0 -3 216 -56Q198 4 125 20H-134Z','714532')
e(0,-46,220,14,'472e29')
line('M-230 -56Q0 -29 216 -55','bd925f',7)
p('M-112 -55Q-91 -158 -16 -158H118Q166 -141 157 -55Z',wash('b8905f 82543b 493031'))
for i in range(6):line(f'M{17+i*24} -153q-59 18 -55 100','654537',4)
p('M-116 -55Q-63 -227 -16 -55Z','412b29')
line('M87 -94l-316 182','673e29',8)
end()
for i in range(60):
    x=R(-80,1684)
    leaf(x,990,R(-43,38),R(1.15,4.4 if x>1010 else 2.1),'163936 316253 7f964a',.23)
for x,y,s in [(1409,364,1.04),(1123,569,1.2),(1520,655,.85),(978,776,.67)]:
    stem(x,y,x+18,966,9,leaves=1)
    g(x,y,0,s)
    for a in [-49,51,4,123,-127,173]:
        g(0,0,a,.93,1.1 if abs(a)<90 else .91)
        p('M0 0C-24 -43 -96 -87 -54 -129Q-56 -151 -17 -143Q22 -162 30 -137Q88 -121 57 -82Q36 -70 0 0',wash('c6c6ff 7266c0 5744a3 37367b' if abs(a)<90 else '78519f 594298 5059b7 e4e0ff'))
        for j in range(-3,4):line(f'M0 -8Q{j*12} -79 {j*16} -114','ebe4ff',2,.32)
        if abs(a)>90:p('M-4 -4Q-26 -29 4 -89Q28 -35 -4 -4','ffc852')
        end()
    end()
finish()
# 16
def wheel(x,y):
    g(x,y)
    for i in range(28):
        a=i*6.283/28;line('M0 0L'+pt(127*math.cos(a),127*math.sin(a)),'5d625b',1.5)
    for r,b in [(143,'423d3b'),(131,'f5ebcb'),(124,'727579')]:
        line(f'M-{r} 0a{r} {r} 0 1 0 {r*2} 0a{r} {r} 0 1 0 -{r*2} 0',b,7)
    dot(0,0,12,'876142')
    end()
def glory(x,y,s,a):
    g(x,y,a,s,s*.91)
    for i in range(5):
        g(0,0,i*72)
        p('M0 4L-53 -67Q-26 -106 1 -96Q24 -103 51 -67Z',wash('585ab7 8485d9 b3dfff fffff2'))
        p('M0 0L-43 -71Q-15 -45 1 -2L44 -71L5 -2Z','f6fbff',.61)
        end()
    dot(0,0,11,'fff9c3')
    end()
start('单车停在牵牛花下','单车 牵牛花 校园 简单爱 晴天','ffebc8 fff1d8 fcd597')
ridge(669,'b3bd80',47,38);ridge(729,'90a25a',47,25)
for x in range(0,1600,126):rect(x,643,14,215,'906b4a')
for y in [685,756]:rect(0,y,1600,26,'d5aa74')
meadow(820)
rect(0,851,1600,50,'dca772')
e(1150,869,434,17,'754632',.41)
wheel(954,709);wheel(1393,709)
frame='M954 709L1098 476L1163 702L954 709 M1163 702L1331 470L1098 476 M1393 709L1308 389 M1098 476L1072 414'
line(frame,'164644',18);line(frame,'2e7972',12);line(frame,'88af89',4)
line('M1308 389h79q85 4 21 65','583d32',14)
p('M1019 405Q1065 383 1140 408L1112 425H1029Z','653c2d')
dot(1163,702,41,'4a4b42')
dot(1163,702,30,'e3cba4')
line('M1163 702l20 45h29','69493b',8)
for x in [1290,1494]:
    branch(f'M{x} 846q-73 -268 25 -506q66 -127 -46 -359',10)
    for y in range(20,476,56):
        leaf(x+R(-15,41),y,R(-91,87),R(.73,1.64))
        glory(x+R(-68,68),y+R(-42,46),R(.37,.82),R(-102,103))
for i in range(17):
    x=R(-18,762);y=R(725,886)
    line("M"+pt(x,y)+"q-42 54 20 134","315740",5)
    leaf(x,y,R(-99,99),.95)
    glory(x,y,R(.19,.46),R(-46,46))
finish()
# 17
start('温室里的昙花','昙花 星空 夜曲 许愿','08182a 122d40 225461 32645e',True)
glow(1238,443,443,'87ccaf',.48)
for x in range(920,1680,188):
    line('M'+pt(x,900)+'V329Q'+pt(x+33,77)+' '+pt(x+497,-55),'102539',18)
    line('M'+pt(x+6,900)+'V329Q'+pt(x+39,77)+' '+pt(x+503,-55),'4f837e',3)
for y in [307,648]:line('M920 '+str(y)+'H1677','102539',16)
for j in range(67):
    x=R(939,1600);y=R(0,730)
    e(x,y,R(2,10),R(4,14),'ecfff9',.08)
for j in range(16):foliage(j*111,914,150,R(62,196),'081f2a 11353c 14434a 215751',47)
for j in range(23):
    g(R(871,1690),942,R(-44,53),R(.66,1.28))
    p('M0 0Q-129 -148 -43 -203Q-123 -271 -33 -340Q-78 -422 0 -496Q91 -418 30 -353Q92 -276 44 -216Q114 -155 0 0',wash('6b9268 206259 0a2e3d'))
    line('M0 0Q16 -267 0 -487','b6c177',2,.49)
    end()
for x,y,s in [(1211,391,1.64),(1503,665,.95),(902,756,.64)]:
    glow(x,y,213*s,'d1ffdd',.42)
    for a,n,b in [(150,17,'e1f1c1 b7ceb3 587d72'),(124,14,'ffffff fffff1 b6d7bc'),(84,9,'ffffff fffddd f2c37e')]:bloom(x,y,a*s,b,n,.93,26,'sharp',None)
    for j in range(41):
        a=R(0,6.29);d=R(.3,1)*s;u=45*math.sin(a)*d;v=44*math.cos(a)*d
        line('M'+pt(x,y)+'q'+pt(u*.9,v*.3)+' '+pt(u,v),'eabf6f',2)
        e(x+u,y+v,3,6,'ffeeac',1,57*a)
for i in range(52):
    x=R(0,1620);y=R(320 if x>910 else 655,900)
    glow(x,y,24,'fff49b',.52);dot(x,y,R(1,3),'fffbcb')
finish()
assert len(book)==18
(out/'index.json').write_text(json.dumps(book,ensure_ascii=False,indent=2)+'\n')
