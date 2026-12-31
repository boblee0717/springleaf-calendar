"""Atmospheric panoramas, with hand drawn silhouettes and seeded brush marks."""
from pathlib import Path
from math import sin,cos,pi,sqrt,exp
from random import Random
import json
dst=Path('build/art/weather')
dst.mkdir(exist_ok=True,parents=True)
index=[]
def color(c):
    return 'url(#'+c[1:]+')' if c.startswith('@') else 'none' if c=='-' else '#'+c
def style(f,o,s,w):
    return f'fill="{color(f)}" opacity="{o:.3f}"'+(f' stroke="{color(s)}" stroke-width="{w:.2f}"' if s!='-' else '')
def path(d,f='-',o=1,s='-',w=1):
    add(f'<path d="{d}" {style(f,o,s,w)}/>')
def line(x,y,u,v,s,w=1,o=1):
    path(f'M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}','-',o,s,w)
def points(ps,f='-',o=1,s='-',w=1):
    path('M'+' '.join('%.1f %.1f'%p for p in ps),f,o,s,w)
def oval(x,y,a,b,f,o=1,rot=0,s='-',w=1):
    tr=f' transform="rotate({rot:.2f} {x:.1f} {y:.1f})"' if rot else ''
    add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}"{tr} {style(f,o,s,w)}/>')
def box(x,y,a,b,f,o=1):
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{a:.1f}" height="{b:.1f}" {style(f,o,"-",1)}/>')
def group(x=0,y=0,k=1,r=0,o=1):
    add(f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.3f}) rotate({r:.2f})" opacity="{o:.3f}">')
def end():add('</g>')
def grad(name,colors,axis='v'):
    tag='radialGradient' if axis=='r' else 'linearGradient'
    attrs={'v':'x2="0" y2="1"','h':'x2="1" y2="0"','r':'','d':'x2="1" y2="1"'}[axis]
    add(f'<defs><{tag} id="{name}" {attrs}>')
    for i,c in enumerate(colors.split()):
        add(f'<stop offset="{i/(len(colors.split())-1):.3f}" stop-color="#{c[:6]}" stop-opacity="{int(c[6:] or "ff",16)/255:.3f}"/>')
    add(f'</{tag}></defs>')
    return '@'+name
def start(title,tags,sky,dark=False):
    global data,add,R,C,rng
    rng=Random(24017+len(index))
    R,C=rng.uniform,rng.choice
    index.append(dict(title=title,tags=tags,tone='dark' if dark else 'light'))
    data=[]
    add=data.append
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round">')
    box(0,0,1600,900,grad('sky',sky))
    grad('gold','fffbcbff ffb35475 ffad4500','r')
    grad('ice','fffffff0 c6f0ff66 b0d0ff00','r')
    grad('mist','fffcefbe fffef600','r')
    grad('shadow','112935cb 12283900','r')
def finish():
    # Small broken pigment marks
    for c in ['fffdee','3b3950']:
        d=[]
        for i in range(3000):
            d.append('M%d %dl%.1f %.1f'%(R(0,1600),R(0,900),R(1,6),R(-2,1)))
        path(''.join(d),'-',.065,c,1.2)
    add('</svg>')
    (dst/f'{len(index)-1:02}.svg').write_text(''.join(data))
def peak(x,m,h,b,c):
    pts=[(x-b,h)]
    for i in range(1,101):
        t=i/50-1
        pts.append((x+t*b,m+(h-m)*abs(t)**.85+sin(t*30)*7+R(-8,8)))
    points(pts,c)
def hills(y,amp,c,o=1,rise=0):
    a,b,d=R(0,6),R(0,6),R(0,6)
    points([(x,y+amp*(sin(x*.008+a)*.52+.26*sin(x*.018+b)+.13*sin(x*.058+d)+R(-.09,.09))-rise*max(0,x-750)/850) for x in range(-10,1612,6)]+[(1610,910),(-10,910)],c,o)
def water(y,colors,palette,n=550):
    box(0,y,1600,900-y,grad('water',colors))
    for _ in range(n):
        a,b=R(-30,1600),R(y,902)
        oval(a,b,R(2,53),R(.3,1.9),C(palette),R(.08,.45))
def cloud(x,y,k,c='fffcef',o=.7):
    group(x,y,k,0,o)
    for i in range(62):
        a=R(-230,230); b=(1-abs(a)/230)
        oval(a,R(-100*b,10),R(33,130),R(6,22)+b*R(2,58),c,R(.12,.61))
    for i in range(43):
        a=R(-270,270)
        oval(a,R(8,41),R(10,147),R(1,6),c,R(.12,.5))
    end()
def rain(count=600,c='fff9dd',lean=-6):
    for i in range(count):
        x,y=R(-12,1620),R(0,920)
        k=R(.26,1.5)
        line(x,y,x+lean*k,y+R(13,39)*k,c,k,R(.08,.45))
def rings(x,y,k,col='ffffeb'):
    for j in range(3):
        oval(x,y,k*(j+1),k*(j+1)*.14,'-',.61-j*.13,0,col,R(.7,2))
def snow(n=600):
    for i in range(n):
        x,y,r=R(0,1600),R(0,900),R(.3,1)**3*5
        if r>3: oval(x,y,r*4,r*4,'@ice',.42)
        oval(x,y,r,r*1.18,'fffbf0',R(.33,.93),17)
def pine(x,y,h,c,frost=False):
    group(x,y,h/100)
    line(0,0,0,-91,c,3)
    for a in range(10):
        yy=-100+a*8.3
        for d in [-1,1]:
            w=(4+a*1.55)*d*R(.8,1.3)
            points([(0,yy),(w*.5,yy+9),(w,yy+18),(w*.48,yy+15),(w*.62,yy+19),(0,yy+15)],c)
            if frost:points([(0,yy),(w*.48,yy+8),(w,yy+17),(w*.46,yy+14),(0,yy+6)],'e4f1ed',.88)
    end()
def birds(x,y,k=1,c='3b535c',n=7):
    for i in range(n):
        group(x+R(-177,152)*k,y+R(-65,70)*k,k*R(.26,1.1),R(-23,20))
        path('M-23 -10Q-9 -11 0 -1Q9 -15 24 -14Q10 -10 0 5Q-8 -4 -23 -10',c)
        end()
def grass(y,colors,n=500,d=1,h=75):
    for i in range(n):
        a,b=R(-40,1615),R(y,920)
        u,v=R(-14,52)*d,R(11,h)
        path('M%d %dq%d %d %d %dq%d %d %d %d'%(a,b,u*.27,-v*.75,u,-v,-u*.64,v*.38,-u+R(2,6),v),C(colors),R(.47,.98))
def leaf(x,y,k,r,c,v='fffbce'):
    group(x,y,k,r)
    path('M0 0Q-26 -32 0 -70Q25 -37 0 0',c)
    path('M0 0Q-4 -28 0 -70Q25 -37 0 0',v,.19)
    line(0,0,0,-57,v,1,.55)
    end()
def balloon(x,y,k,c):
    group(x,y,k)
    path('M-9 0C-15 -24 -54 -48 -39 -82C-25 -119 25 -119 39 -82C54 -48 15 -24 9 0Z',c)
    for s in [-1,1]:
        group(0,0,1)
        add(f'<g transform="scale({s} 1)">')
        path('M4 0C21 -56 29 -88 0 -109C39 -98 39 -58 7 0Z','fff5cd',.87)
        end();end()
        line(s*8,0,s*5,14,'524b42',1)
    box(-6,13,12,10,'70433b')
    end()

# 00 | arcade and lamps
start('大稻埕的斜雨','台北 老街 红伞 雨天 屋檐 听见下雨的声音','bed7dc e4e9df fdf3d9 91abaf')
oval(927,472,525,488,'@mist')
for x in range(-30,1550,47):
    y=R(585,669)-max(0,x-820)*.24
    box(x,y,49,740-y,'699097',.25)
    for j in range(6):
        box(x+5+13*(j%3),y+10+19*(j//3),7,10,'ffe3a2',.48)
water(683,'e5e5d6 a5c0bf 54767d',['fdf6c8','628a90','f4d899'])
for i in range(2,15):
    t=(i/14)**2
    x=842+t*757; y=690+86*t; k=.07+1.1*t
    group(x,y,k)
    box(-95,-685,210,685,'835448')
    box(-95,-666,198,611,'b47656')
    for j in range(43):
        a,b=R(-95,82),R(-644,-300)
        box(a,b,18,6,C(['ebad81','442f32']),.32)
    for j in [-58,7]:
        box(j,-566,48,141,'37454a')
        for z in range(4):box(j+5+10*z,-551,7,100,'f7c079',R(.12,.84))
    box(-94,-410,209,23,'4b3d37')
    box(-90,-290,202,290,'282f34')
    for j in range(7):
        box(-76+23*j,-219,19,157,'ffc06e',R(.5,1))
    for j in [-92,76]:box(j,-349,17,349,'5b3933')
    for h in [-668,-313]:
        points([(-95,h-45),(99,h-75),(148,h),(-159,h+60)],'2c464b')
        for j in range(18):line(-95+11*j,h-45-j,-157+17*j,h+57-3*j,'79918c',4,.65)
        line(-158,h+62,147,h,'443939',13)
    line(-125,-256,-125,-190,'352d29',3)
    oval(-125,-190,114,112,'@gold')
    oval(-125,-190,31,43,'bc3928')
    oval(-126,-190,25,41,'fd7333')
    for rad in [11,21,29]:oval(-125,-190,rad,41,'-',.55,0,'8a341b',2)
    box(-138,-151,25,8,'563428')
    line(-125,-140,-125,-113,'c92d25',5)
    end()
    for j in range(29):
        oval(x-105*k+R(-41,41)*k,y+R(1,187)*k,R(3,41)*k,R(1,4),C(['ffcb6d','6b4a3f','f4723d']),.65)
for i in range(5):path(f'M842 546 Q1034 {394+i*19} 1613 {48*i-15}','-',.72,'33454a',1+i*.35)
for i in range(54):rings(R(0,1600),R(700,910),R(2,17))
group(1037,774)
oval(0,0,96,16,'@shadow')
for s in [-1,1]:
    line(s*9,-67,s*14,-10,'41393a',12)
    oval(s*14,-4,10,5,'26373b')
path('M-18 -165Q-43 -119 -36 -62Q-4 -54 37 -62L22 -144Z','304855')
path('M-11 -158L-7 -65L34 -64L16 -157Z','64777a')
oval(0,-169,24,31,'352e30')
line(2,-244,2,-135,'342f35',4)
path('M-105 -178Q-86 -236 0 -239Q81 -237 105 -178Q63 -186 44 -171Q3 -184 -44 -171Q-72 -186 -105 -178','bd2830')
path('M-44 -171Q-39 -219 0 -239Q40 -211 44 -171Q0 -184 -44 -171','fa5941')
path('M-105 -178Q-86 -236 0 -239Q-41 -219 -44 -171Q-82 -187 -105 -178','e64031')
end()
rain(1200)
finish()

# 01 | lotus
start('荷心的水珠','池塘 清晨 荷花 雨滴 露水 七里香','c2e2d6 f4f0cd c8dfbe 579d88')
water(585,'c5ddbe 508f84 18535d',['fffad2','4f8784','8fbfb2'])
for i in range(64):rings(R(0,1600),R(600,904),R(4,29))
for i in range(68):
    x,y=R(0,1600),R(600,905)
    oval(x,y,R(15,91),R(5,21),C(['286c5a','4b9076','92b85f']),.7,R(-8,8))
for i in range(130):
    x,y=R(550,1600),R(100,770)
    oval(x,y,R(2,28),R(2,28),'@mist',R(.3,1))
for x,y,k,r in [(1085,527,1,-14),(1401,454,.72,15)]:
    path(f'M{x} {y-27} Q{x+45} 631 {x-26} 916','-',1,'417459',11)
    group(x,y,k,r)
    for j in range(-5,6):
        group(0,0,R(.78,1),j*15)
        path('M0 0Q-98 -52 0 -196Q85 -57 0 0',grad('pet'+str(x)+'a'+str(j),C(['e0718c fff4d9','fa8d9f fff8de','da658a ffd5c4'])),1,'fff1da',2)
        for t in range(-3,4):path(f'M0 -5Q{t*23} -85 0 -193','-',.29,'b83e6d')
        end()
    oval(0,-12,45,17,'faba4d')
    for j in range(9):
        group(0,19,R(.9,1.37),j*22-87)
        path('M0 0Q-61 -28 0 -94Q58 -35 0 0','fff4db',1,'efa4a1',2)
        end()
    end()
for j,(x,y,k,r) in enumerate([(1690,707,1.18,28),(838,825,1.25,-9),(1283,770,.88,-15)]):
    group(x,y,k,r)
    fan=[(cos(i*.062)*R(280,302),sin(i*.062)*R(117,133)) for i in range(96)]
    points([(0,3)]+fan,grad('fan'+str(j),'9ec764 559759 166760'),1,'daeb95',3)
    for u,v in fan[::3]:
        path(f'M0 3 Q{u*.48} {v*.66+18} {u} {v}','-',.38,'d7e68e',2)
    for m in range(52):
        a,b=R(-220,85),R(-72,73)
        z=R(1.5,10)
        oval(a+2,b+3,z,z*.8,'0d423e',.53)
        oval(a,b,z,z*.83,'acdba5',.82)
        oval(a-z*.29,b-z*.38,z*.37,z*.19,'ffffee')
    end()
finish()
# 02 | rainbow and windmill
start('彩虹停在磨坊','彩虹 晴天 田野 风车 雨过天晴','b3dce5 cce8eb f7e8c7 f8dda4')
for j,c in enumerate('fc7261 f8983a fcec68 81d59a 35bac7 6b85ce b486ce'.split()):
    r=776-j*13
    path(f'M{1680-r} 750A{r} {r} 0 0 1 1680 {750-r}','-',.45,c,14)
cloud(1318,317,1.07)
cloud(800,534,1.13)
birds(1175,250,.62)
for j,c in enumerate(['acbeb2','82a395','60867e']):
    hills(637+42*j,61,c,1,100)
hills(744,38,grad('ground','b4c26a 8d9e46 395d3c'),1,100)
for j in range(47):
    x=R(869,1640)
    pine(x,716-x*.04,R(40,123),C(['426756','617848','6e8a52']))
group(1233,691)
path('M-92 0L-51 -257H55L97 0Z',grad('walls','b09071 fff4cf fcf1c7 d6b68a','h'))
path('M-71 -242Q-40 -357 26 -323L78 -242Z','8b4332')
line(-75,-241,76,-241,'5b4336',9)
for i in range(-182,0,74):
    box(-8,i,26,38,'4b493f')
    line(4,i,4,i+38,'faefc1',3)
for j in range(4):
    group(0,-234,1,23+j*90)
    box(-41,-208,41,159,'97603b')
    for a in range(9):box(-37,-204+17*a,34,13,'f8e7ba')
    line(0,0,0,-216,'58402f',7)
    end()
oval(0,-234,17,17,'5b4935')
end()
grass(746,['528045','90ae4e','f3cd67','e4ce61'],1200,1,78)
for i in range(248):
    a,b=R(1,1600),R(744,911)
    oval(a,b,R(2,9),R(2,6),C(['fffedd','fff8ac','ffb52c','ff8e45']),.94,R(-43,12))
finish()

# 03 | thunderstorm
start('海峡雷声','暴雨 灯塔 海浪 闪电 龙卷风 黑色幽默','101c30 20364d 466485 6d97aa',True)
for i in range(8):cloud(R(886,1624),R(74,305),R(.68,1.42),C(['23354b','132539']),.63)
oval(1020,390,386,396,'@ice',.56)
def bolt(x,y,k):
    pts=[(x,y)]
    for i in range(17):
        x+=R(-49,40)*k
        y+=R(5,50)*k
        if k>.75 and i in [3,9,12]:bolt(x,y,.32)
        pts.append((x,y))
    for w,o in [(16,.08),(7,.15),(2,.94)]:points(pts,'-',o,'f2ffff',w*k)
bolt(1023,112,1)
water(628,'648ca3 20415c 112637',['d6fdff','4c7995','182638'])
for i in range(85):
    x,y,k=R(-170,1575),R(644,909),R(.14,.74)
    group(x,y,k)
    path('M0 0Q42 13 111 -25Q149 -49 208 -24Q170 -25 174 -12Q235 20 300 11L300 21H0','254f69',.82)
    path('M58 -3Q145 -54 185 -32L168 -29L195 -12L161 -21L172 -13L116 -22Z','cde9e7',.72)
    end()
hills(934,104,'192636',1,259)
for i in range(114):
    x=R(990,1660)
    y=813-(x-987)*.27+R(-47,120)
    points([(x-59,y+31),(x-29,y-21),(x+33,y-28),(x+69,y+52)],C(['1b2532','0e1c2e','35404b']))
group(1338,690)
path('M-69 26L-33 -332L33 -332L69 26Z',grad('tower','617b85 d2d7c8 a1adab 3c4859','h'))
for i in [0,1]:
    y=-292+i*132; a=37+i*13
    points([(-a,y),(a,y),(a+6,y+63),(-a-6,y+63)],'aa3934',.84)
for y in range(-256,0,74):box(-24,y,14,24,'162536')
box(-51,-402,102,75,'172b3e')
for x in [-43,-12,16]:box(x,-391,26,53,'ffeda1')
box(-64,-343,128,16,'213046')
path('M-60 -403Q-44 -428 0 -441Q50 -430 60 -403Z','102137')
line(0,-441,0,-477,'162332',4)
points([(-11,-364),(-890,-224),(-947,-8)],grad('lamp','ffe8aa00 ffe8aa00 ffe6b54a ffe6b581','h'))
oval(-24,-366,196,154,'@gold')
end()
rain(1030,'bcdae9',-17)
finish()

# 04 | wet window
start('一杯等雨停','窗户 咖啡 雨滴 午后 安静 听见下雨的声音','bdcfd2 ebdfcc fce5c3 967850')
for i in range(148):
    a=R(842,1668); b=R(85,717); r=R(9,92)
    oval(a,b,r,r,C(['ffeed3','f7ad66','719d9a','5f818b','ffc173']),R(.045,.4))
for x in [920,1491]:
    box(x,0,36,790,grad('wood'+str(x),'714731 e1b680 997954 633c2d','h'))
for j in range(620):
    x,y,k=R(3,1590),R(3,726),R(.06,1)**2*1.6
    if 912<x<961 or 1486<x<1533:continue
    group(x,y,k,6,.16 if x<841 else .87)
    if j%6==0:path('M1 0Q-2 -24 3 -39T7 -115','-',.57,'fffde9',1.9)
    path('M0 -11C-1 -5 -10 6 0 8Q11 7 0 -11','566c71',.48,'fff9de',.85)
    oval(-1.2,4,2.7,1.8,'fffff1',.92)
    end()
box(0,729,1600,171,grad('sill','dca873 a56646 643622'))
for _ in range(200):
    x,y=R(-89,1600),R(738,907)
    line(x,y,x+R(18,327),y+R(0,4),C(['61332a','ffe298']),R(.6,4),.23)
oval(1236,799,343,61,'@shadow')
oval(1216,776,212,40,'92432c')
oval(1216,766,217,39,'ffdfb2')
oval(1218,771,167,31,'d59261')
path('M1350 586C1502 505 1480 733 1342 702','-',1,'eac99c',32)
path('M1356 588C1493 533 1472 713 1342 702','-',1,'ffedc6',13)
path('M1066 555Q1070 726 1112 759Q1226 792 1315 755Q1352 726 1359 555Z',grad('ceramic','984f3a ffd398 fff1c8 f4c294 8b523e','h'))
oval(1212,554,147,32,'fff5d7')
oval(1213,554,134,25,'c97e48')
oval(1213,559,128,18,'593321')
for j in range(24):
    oval(R(1117,1256),R(551,565),R(1,7),R(.6,2.3),'d79658',.89)
for i in range(8):
    v=R(1144,1225)
    path(f'M{v} 540q{R(-53,-20)} -50 23 -125t-25 -163q-48 -58 20 -84','-',.14,'fffef3',R(3,21))
finish()

# 05 | snowy hairpins
start('白山的回程','雪山 公路 车 旅途 一路向北','b5d6ea e2ebed fff4da f3deca')
cloud(667,530,1.6)
for a in [(677,571,801,490),(1562,147,795,604),(1211,113,799,600)]:
    x,y,h,w=a
    peak(*a,grad('mt'+str(x),'6b89aa a3bece ecebdc'))
    group(x,y,(h-y)/676)
    for j in range(68):
        t=R(-166,157)
        points([(0,-2),(t*.68,abs(t)*.94+8),(t,abs(t)*1.47+R(0,104)),(t*.65,abs(t)*1.43+19)],'fffdf1' if t<0 else 'd8ebf3',R(.46,.86))
    path('M0 0L-28 81L21 149L-2 103L45 144L7 73Z','7385a4',.77)
    end()
cloud(1238,535,1.68,'fff8ec',.87)
hills(688,68,'76929f')
for i in range(90):pine(R(0,1640),R(733,782),R(25,146),'375e6e')
hills(760,35,'e3f0f2',1,112)
path('M321 922C501 776 1471 799 1363 695Q1326 664 1016 659C1528 640 1581 724 1436 767C1314 803 961 870 899 920Z','5a6673')
path('M583 918C887 782 1468 797 1405 696Q1377 658 1023 659','-',1,'f4d49e',5)
for x in [24,132,308,283,1581,1511,1494,1622]:
    pine(x,R(793,900),R(155,361) if x<500 else R(248,554),'304957',True)
group(1179,765,.78,-8)
oval(0,4,124,17,'@shadow')
for a in [-54,53]:box(a-16,-24,29,42,'1e3145')
path('M-82 -7V-54L-55 -100Q0 -110 53 -100L74 -60L80 -6Z','d94f33')
path('M-64 -55L-47 -95H45L61 -55Z','344958')
path('M-49 -93H32L-33 -57H-59Z','a1c3ca')
line(-79,-8,71,-8,'dbd4bd',9)
for a in [-64,59]:
    oval(a,-33,35,33,'@gold')
    box(a-8,-39,19,15,'ffd290')
end()
snow(520)
finish()

# 06 | soaring
start('云隙上升','云海 飞翔 滑翔 风 晴天','9eccdf d6ebeb ffe9ca fbb887')
oval(1190,295,525,525,'@gold',.85)
oval(1190,295,84,84,'fff9d6')
for i in range(23):
    a=R(-840,532)
    points([(1190,290),(1190+a,900),(1234+a,900)],'fffbcb',.19)
for i in range(4):
    hills(694+i*98,95,['a0a6ac','86869a','576d85','344b6a'][i],1,i*90)
    for j in range(5):cloud(R(0,1689),R(630+i*76,697+i*78),R(.53,1.34),'ffeacf',.81)
for x,y,k,r in [(1414,269,.24,17),(1005,432,.39,-11),(1260,495,1.13,-13)]:
    group(x,y,k,r)
    for h in [-13,13]:
        for i in range(-4,5):
            line(h,115,35*i,-89+3.5*i*i,'333d4d',.9,.62)
    path('M-150 -21 C-135 -190 135 -190 150 -21 Q55 -115 -35 -85Q-117 -70 -150 -21','ba4638')
    for i in range(-6,6):
        a=i*22
        points([(a,-144+.004*a*a),(a+21,-144+.004*(a+21)**2),(a+21,-89+.003*(a+21)**2),(a,-89+.003*a*a)],C(['fc9e38','eb5934','f7bc4e','ffdd87']))
    oval(0,105,9,10,'2c3743')
    oval(-2,124,16,9,'253c4c',1,34)
    line(0,129,28,130,'273744',6)
    line(28,130,31,145,'273744',5)
    end()
finish()

# 07 | city clothes
start('风吹白衬衫','屋顶 衣架 风 晴天 夏天','a7dfea d3eff3 f9f0da ebcfa4')
cloud(1371,250,1.23)
cloud(910,513,.93)
birds(959,264,.6)
for j in range(3):
    for x in range(-20,1650,72+j*31):
        y=R(571,716)+j*73
        box(x,y,128,932-y,['afc5c2','7c9b9b','597886'][j])
        for r in range(3):
            for z in range(5):
                box(x+7+z*22,y+12+r*33,13,22,C(['557383','fff1c8','fbad6f']),.6)
line(1521,900,1483,68,'514947',24)
line(1504,236,1392,62,'665e54',11)
path('M-40 640Q900 683 1485 117L1610 163','-',1,'685546',4)
for x,y,k,r,c in [(914,491,.61,-16,'ea8768'),(1083,411,.86,-21,'80b1bf'),(1312,261,1.18,-27,'fffdec')]:
    group(x,y,k,r)
    path('M0 27C-29 -6 24 -14 7 12L3 31L-75 64L74 64L3 31','-',1,'795f56',4)
    path('M-35 37L-116 66L-113 215L-85 221L-61 112Q-49 187 -125 295Q-37 326 58 301L60 114L95 204L120 189L106 67L35 37Q0 71 -35 37',c,1,'ac9283',1.4)
    path('M-35 37L-15 91L2 64L25 86L35 37L0 52Z','c1b8a0',.65)
    path('M-61 102Q-39 194 -105 286L-68 267L-51 297Q-14 214 -23 89L-45 168Z','767a86',.23)
    path('M0 64Q0 182 -35 298','-',.51,'755442',1.6)
    for j in range(5):oval(-j*j*1.6,115+j*36,2,2,'b68862')
    end()
box(0,817,1600,88,'c28d6b')
box(0,802,1600,16,'ffe3af')
for i in range(49):leaf(R(1378,1620),R(872,966),R(1,3.4),R(-82,41),C(['4f9367','206957','74aa63']))
finish()

# 08 | bridge
start('柳桥一池雨','小桥 江南 水面 倒影 雨天 烟花易冷','caddd8 e7eddd fff9e5 b6ccbd')
for i in range(3):hills(627+25*i,51,['bed0c1','92b0a4','6c8a80'][i],1,140)
water(668,'9eb9a8 d5debf 819d91',['fbfcdb','64867b','ffc290'])
for sign in [1,-1]:
    add(f'<g transform="translate(0 671) scale(1 {sign})" opacity="{1 if sign==1 else .4}">')
    path('M557 5Q1173 -382 1655 -39V8H1456C1433 -201 1038 -218 946 5Z','5f6e6d')
    path('M579 -2Q1173 -396 1655 -53','-',1,'e6dabc',21)
    path('M944 1C1040 -232 1442 -207 1458 1','-',1,'b8ad95',15)
    for i in range(36):
        t=i/35;a=579*(1-t)**2+2346*t*(1-t)+1655*t*t;b=-2*(1-t)**2-792*t*(1-t)-53*t*t
        box(a,b-56,10,62,'aea88e')
        oval(a+5,b-56,7,8,'e2d9c2')
    path('M583 -46Q1173 -440 1655 -97','-',1,'bfb093',7)
    end()
for i in range(72):rings(R(-40,1633),R(679,905),R(6,32))
path('M1641 458Q1579 178 1385 111L1113 -36','-',1,'3c5140',38)
for i in range(46):
    x,y=R(962,1640),R(-203,40)
    h=R(150,531)
    path(f'M{x} {y}q-23 157 -99 {h}','-',.71,'547558',1.4)
    for j in range(24):
        t=j/24
        leaf(x-46*t-53*t*t,y+314*t*(1-t)+h*t*t,R(.19,.54),R(174,236),C(['5d8055','88a456','426249']))
rain(515)
finish()
# 09 | late afternoon thunderheads above a granary
start('麦浪里的阵雨','夏天 雷阵雨 麦田 晴天 稻香 云层','bbd4d4 f2e0bd ffe3ad c78345')
grad('cotton','fff9de fff1cf e9b590 918696','d')
for x,y,k in [(1272,290,1.31),(1076,436,1.19),(1479,437,1.27),(1090,536,1.4),(1391,567,1.76)]:
    for i in range(29):
        a=R(-90,90);h=R(41,86)
        oval(x+a*k,y+R(-55,55)*k,h*k,h*k,'@cotton',R(.41,1))
    cloud(x,y+62*k,k*.85,'867d90',.53)
for i in range(386):
    x=R(913,1670);y=R(494,611)
    line(x,y,x-50,y+153,'827885',R(1,5),.11)
hills(674,38,'998c80')
hills(706,52,'676455')
for x,y,k in [(1379,720,.7),(1291,721,1)]:
    group(x,y,k)
    box(-57,-203,114,202,grad('silo'+str(x),'8e7762 ffe6a8 b9a587 6a6160','h'))
    for i in range(11):line(-57,-200+i*19,57,-200+i*19,'493c3b',2,.72)
    path('M-64 -203Q-51 -258 0 -260Q47 -260 64 -203','695344')
    path('M-56 -207Q-51 -251 0 -257Q-20 -251 -16 -207','d5b990')
    for j in range(15):line(29,-208+j*14,43,-208+j*14,'4a3936',2)
    for j in [29,43]:line(j,-212,j,-11,'4a3936',3)
    end()
group(1089,727)
box(-86,-89,211,89,'9d4331')
for x in range(-85,126,9):box(x,-89,4,89,'ca6745')
path('M-95 -89L-18 -159L93 -159L139 -89Z','553c35')
path('M-85 -89L-18 -155L57 -89Z','a04d39')
path('M-90 -88L-18 -157L57 -89','-',1,'ffdc94',6)
box(-45,-64,59,63,'552f29')
box(-32,-118,31,24,'ffe291')
end()
hills(739,29,grad('earth','de9f45 b57634 744930'))
grass(715,['f2b448','ffdd7c','c67722','b5873d'],1464,-1,39)
for i in range(266):
    group(R(0,1615),R(828,960),R(.52,1.39),R(-80,-19))
    c=C(['f4ba57','e19835','ffdb81','aa6128'])
    line(0,0,0,-112,c,2.8)
    for j in range(7):
        for d in [-1,1]:
            oval(3*d,-77-j*6,2.7,6.7,c,1,d*29)
            line(5*d,-78-j*6,11*d,-97-j*6,c,.8)
    end()
finish()

# 10 | crimson gate
start('雪落石阶','山门 夜雪 石灯笼 寂静 枫','111d34 233759 466687 8dabc7',True)
oval(1256,257,468,460,'@ice',.55)
hills(691,65,'3c5066',1,146)
for i in range(53):
    x=R(-36,1680)
    h=R(90,189) if x<800 else R(176,468)
    pine(x,R(768,848),h,C(['192e47','29405a','40596f']))
hills(790,58,'bacddb',1,115)
for j in range(15):
    u=(j/14)**1.76
    x,y,w=1140-u*125,637+311*u,90+u*351
    box(x-w,y,w*2,85,'39516c')
    box(x-w-5,y,w*2+10,6+u*21,'d1e1e4')
    for t in range(12):oval(R(x-w,x+w),y,R(1,37),R(1,5),'d7e6ed',.83)
for x in [996,1318]:
    box(x-20,231,40,438,'953c32')
    box(x-15,247,13,391,'cf5d3e')
    box(x-23,596,46,73,'202e3c')
    oval(x,670,56,10,'d3e0ec')
box(924,319,464,26,'ab4b39')
box(1137,228,40,93,'862f29')
path('M878 185Q1167 248 1444 185L1418 238Q1167 283 902 238Z','ac4639')
path('M871 175Q1167 233 1453 175L1444 199Q1167 256 878 199Z','19273a')
path('M876 170Q1162 225 1444 168','-',1,'dbe6ec',16)
for x,y,k in [(902,699,.54),(1399,790,.91),(704,850,.91),(1540,913,1.18)]:
    group(x,y,k)
    box(-19,-153,38,153,'495866')
    box(-62,-146,124,22,'354454')
    box(-41,-221,82,76,'2a343f')
    for j in [-29,-8,13]:box(j,-213,17,59,'ffcd70')
    oval(0,-178,173,168,'@gold',.84)
    path('M-78 -223Q-35 -245 0 -276Q34 -245 78 -223Z','293a49')
    path('M-75 -229Q-33 -256 0 -272Q35 -247 75 -229','-',1,'e8f1ed',17)
    oval(0,-284,13,17,'3a4b56')
    oval(0,0,88,19,'ecf6f6')
    end()
snow(1166)
finish()

# 11 | windy coastal sunset
start('椰影追浪','海风 晚霞 冲浪 珊瑚海 夏天','efbeae f9d2ad ffe4a7 e68974')
cloud(1329,300,1.66,'e68375',.61)
oval(1092,514,347,341,'@gold')
oval(1092,512,107,107,'fff9d6')
birds(1031,341,.85,'764746')
water(604,'eb996a 9d7376 393f56',['ffceb4','ffe0aa','6a666f'])
for i in range(240):
    y=R(609,831)
    oval(1092+R(-123,123),y,R(6,93),R(.3,3.7),'fff4ba',R(.31,.84))
for i in range(5):path(f'M0 {730+i*10}Q577 {705+i*10} 897 {810+i*7}T1608 {815+i*11}','-',.81,'ffe4cd',R(.6,4))
path('M0 749Q366 766 683 840Q901 905 1600 777V923H0Z',grad('sand','ffcca3 af6d60 543d4c'))
for x,y,k,r in [(1517,844,1,-9),(1597,803,.76,16)]:
    group(x,y,k,r)
    path('M-32 20Q18 -286 -74 -601Q32 -366 29 20Z','463246')
    for i in range(28):
        t=i/28
        line(-24-52*t*t,-572*t,18-67*t*t,-572*t+6,'be7456',4,.36)
    for i in range(10):
        group(-75,-591,R(.86,1.3),i*31-155)
        path('M0 0Q138 -57 242 54Q135 -15 0 0','332f43')
        for j in range(25):
            t=j/25
            a,b=240*t,-84*t+130*t*t
            points([(a,b-11),(a+R(31,58),b+R(12,61)),(a+18,b+1)],'382f45')
        end()
    end()
for x,y,r,c in [(1323,852,13,'f89c57'),(1216,871,-11,'419a94')]:
    group(x,y,1,r)
    path('M0 6Q-46 5 -44 -161Q-36 -287 0 -314Q43 -278 44 -155Q47 -2 0 6',c,1,'fff1c9',5)
    line(0,-302,0,-3,'ffe8c5',3)
    for v in [-155,-135,-116]:line(-41,v,41,v+29,'fff4d4',7)
    end()
grass(875,['593443','383145','613f45'],495,-1,74)
finish()

# 12 | reflections, rubber boots
start('踩碎秋天的倒影','水洼 雨靴 落叶 秋天 雨后 枫','cfcdb9 e6d9bd f3e1c3 c88958')
for i in range(90):
    x,y=R(897,1616),R(-64,609)
    r=R(12,120)
    oval(x,y,r,r,C(['ffdc78','bb5333','fffddb','787354']),R(.05,.3))
water(588,'c0c1aa eadebb a29679',['fffde3','90674c','b5a37a'])
for x,y,k,r in [(1358,653,.78,7),(1149,699,1,-5)]:
    group(x,y,k,r)
    for sign in [1,-1]:
        add(f'<g transform="scale(1 {sign})" opacity="{1 if sign==1 else .26}">')
        path('M-84 -295L82 -295L55 -23Q52 10 -137 0Q-220 -7 -182 -54Q-166 -75 -104 -84Q-66 -96 -84 -295Z',grad(f'boot{x}_{sign}','ca6926 f6a51d ffd759 f1a01a bb6020','h'))
        oval(-1,-295,85,20,'e58225')
        oval(-1,-294,74,12,'733d2c')
        path('M-82 -264Q-21 -250 78 -264M-80 -253Q-21 -239 76 -253','-',1,'fff4cf',5)
        path('M-188 -27Q-103 -12 57 -31L55 -3H-4L-13 -11Q-158 11 -188 -14Z','673e33')
        path('M-55 -221Q-30 -106 -83 -72M-109 -65Q-156 -61 -166 -48','-',.59,'fffad2',9)
        for i in range(35):
            a,b=R(-55,49),R(-246,-49)
            oval(a,b,3,5,'be5921',.6)
            oval(a,b+2,2,1.6,'fffade')
        end()
    end()
    rings(x-57,y+15,76*k)
for i in range(49):rings(R(0,1600),R(612,910),R(6,32))
for i in range(69):
    x=R(6,1660); y=R(668,922)
    if i<10:x=R(903,1644);y=R(8,397)
    group(x,y,R(.21,1.34),R(0,360))
    add(f'<g transform="scale(1 {1 if i<10 else .5})">')
    path('M0 20L-35 18L-29 8L-56 -16L-22 -13L-27 -42L-10 -30L-1 -69L13 -30L28 -41L23 -10L51 -18L33 5L36 18Z',C(['d74c23','a6482c','ed9232','be6528']))
    line(0,39,0,-52,'9a4225',2)
    for d in [-1,1]:line(0,14,d*36,-9,'ffb450',1)
    end();end()
rain(380)
finish()

# 13 | starry night
start('雨霁的天文台','天文台 流星 星星 晴朗 星晴','10182d 152748 34567a e59f80',True)
oval(1281,293,428,481,'@ice',.19)
for i in range(1250):
    x,y=R(0,1610),R(0,662)
    k=R(.16,1.3)
    if 817<x<1580 and i%19==0:
        oval(x,y,23,23,'@ice',.75)
        line(x-6,y,x+6,y,'fff9d6',1)
        line(x,y-12,x,y+12,'fff9d6',1)
    oval(x,y,k,k,'fffbde',R(.35,1))
for x,y in [(985,255),(1208,180),(1476,298)]:
    points([(x,y),(x+192,y-116),(x+3,y+2)],grad('tail'+str(x),'fffbd2 ffffff00','h'))
    oval(x,y,17,17,'@ice')
cloud(917,647,1.92,'ebb093',.58)
hills(691,70,'425375')
hills(776,94,'203656',1,196)
hills(878,56,'0d1d34',1,301)
for i in range(45):pine(R(10,829),R(837,934),R(25,163),'111d31')
group(1269,646)
box(-169,-128,338,138,grad('domebase','182842 384567 7588a9 26304a','h'))
path('M-169 -128A169 169 0 0 1 169 -128Z',grad('dome','c1cdd6 6582aa 192541','d'))
path('M-135 -131Q-141 -299 2 -297Q-94 -271 -77 -131Z','18243d')
group(-93,-184,1,-55)
box(-26,-190,52,195,'a8c1d5')
box(-19,-184,34,184,'506380')
for y in [-201,-181,-33]:box(-32,y,64,17,'19263c')
end()
for i in range(19):line(-175+19*i,-109,-175+19*i,-156,'18253a',2)
for y in [-147,-157,-113]:line(-178,y,178,y,'162039',5)
for j in range(7):
    x=-151+45*j
    box(x,-82,19,37,'fcc279')
    oval(x+9,-65,49,57,'@gold',.64)
end()
hills(923,64,'08152a',1,351)
for i in range(17):pine(R(1432,1626),R(593,818),R(110,314),'07162a')
finish()
# 14 | viaduct
start('雾里开来的慢车','火车 山谷 晨雾 旅途 好久不见','bdcecf f9eed4 f6e3bf cfa47c')
oval(1123,359,435,428,'@gold')
oval(1123,359,77,77,'fffbd4')
for j in range(5):
    hills(653+j*55,68,['b4bfae','9eb2a8','799895','557373','274e57'][j],1,226)
    cloud(R(439,1018),686+j*58,1.72,'fcf3d8',.77)
for i in range(7):
    group(372+i*201,679-i*34,1+i*.07,-9.6)
    path('M0 366V0H211V366H151V101C151 34 31 34 31 101V366Z','555953')
    path('M31 310V101C31 34 151 34 151 101V310','-',.78,'c59c75',9)
    for j in range(20):line(0,j*14,23,j*14,'242f39',2,.41)
    end()
line(362,670,1627,456,'383f3f',17)
group(1283,515,1,-9.6)
for i in range(3):
    x=-212*i
    box(x,-124,205,109,'ab4034')
    box(x,-117,205,62,'ffe2a1')
    box(x-4,-129,214,10,'494e50')
    for j in range(6):
        box(x+9+32*j,-110,24,38,'334d55')
        line(x+11+32*j,-106,x+29+32*j,-106,'f6c167',5)
    for j in [29,162]:oval(x+j,-16,15,15,'282e31')
    line(x,-41,x+204,-41,'edb75f',6)
end()
for j in range(15):pine(R(0,427),R(829,973),R(94,285),'244750')
cloud(788,832,1.4,'ffedcc',.52)
birds(957,409,.93)
finish()

# 15 | glass wind chime
start('南风叩窗','风铃 盛夏 海边 南风 风 晴天','a8d9e9 c6ebed fffdcb 72a1ae')
cloud(1351,479,1.32)
cloud(950,578,1.2)
birds(988,388,.71)
water(627,'8bc3c9 62b6bb 2e7887',['fff9dd','f8e2a2','326f79'])
for i in range(111):
    a,b=R(809,1145),R(640,906)
    oval(a,b,R(1,19),R(1,2.8),'fffdeb',R(.46,.99))
for x,y,k in [(776,725,.64),(689,702,.29),(153,755,.54)]:
    group(x,y,k)
    points([(0,-163),(-67,-19),(0,-23)],'fff8d8')
    points([(6,-148),(11,-19),(62,-19)],'ebb16b')
    path('M-81 -12H83L53 5H-62Z','415664')
    end()
line(1306,-10,1306,197,'875645',4)
group(1306,201,1,15)
oval(0,0,17,22,'628d93')
path('M-118 180C-222 -58 221 -58 118 180Q-1 220 -118 180',grad('glass','5ea8ba9f ffffff8a d6eff044 59909fb1','h'),1,'f1fff7',6)
oval(0,182,121,26,'bdeae6',.58,0,'fffef1',6)
line(0,6,0,265,'c16548',3)
oval(0,179,21,21,'ac4432')
oval(-6,170,8,4,'ffac68')
for x,y,r in [(-58,93,-14),(34,140,16),(76,76,-12)]:
    group(x,y,.74,r)
    for i in range(5):
        group(0,0,1,i*72)
        oval(0,-19,10,19,'2477a0',.82)
        end()
    oval(0,0,7,7,'ffde88')
    end()
path('M-108 99Q-91 47 -51 37','-',.9,'fffef2',12)
path('M-47 256L41 256Q95 392 -81 572L-185 561Q-3 393 -47 256',grad('paper','eb6046 ef995c dd4135'))
for i in range(6):oval(-68+i*11,469-i*17,19,3,'fff6bd',.84,-33)
end()
for j in range(93):
    leaf(R(1467,1720),R(-14,327),R(.74,2.18),R(157,268),C(['174f4e','507d42','7dbd61']))
finish()

# 16 | greenhouse
start('等雨的玻璃花房','花房 雨季 花海 园林 午后','c9d5cf e8eddb f6f2d8 77a58d')
hills(695,86,'7da48e',1,230)
for i in range(91):
    x=R(736,1650)
    y=R(532,752)-max(0,x-817)*.39
    oval(x,y,R(23,95),R(41,157),C(['44685b','91a569','74996c','568579']),.49)
hills(773,52,'416e57')
group(1220,730)
path('M-310 16V-207L-176 -274Q-159 -473 0 -488Q159 -473 176 -274L310 -207V16Z',grad('panes','61a1a4 a1c9bb f5df96 ffaf5c'),1,'37555a',9)
for i in range(168):
    x=R(-310,303)
    h=R(76,324-abs(x)*.52)
    leaf(x,21,h/70,R(-23,21),C(['375c52','55815a','799c55','783c2d']))
for d in [-1,1]:
    add(f'<g transform="scale({d} 1)">')
    for j in range(1,5):
        a=j*44
        path(f'M0 -488Q{a} -461 {a} -274V6','-',1,'395857',6)
    for i in range(3):line(176+i*44,-268+i*22,176+i*44,0,'405e5b',5)
    for i in range(3):line(0,-276+30*i,176,-276+30*i,'305453',6)
    end()
for y in [-385,-343,-166,-77]:
    a=308 if y>-207 else 151 if y==-385 else 166
    line(-a,y,a,y,'38534e',5)
path('M-71 0V-143A71 71 0 0 1 71 -143V0Z','ffe199',1,'315356',9)
line(0,-199,0,0,'386258',6)
line(-69,-134,69,-134,'386258',7)
line(0,-489,0,-561,'3e5e5d',7)
oval(0,-560,14,14,'c58b48')
end()
path('M1172 730Q669 814 446 906H1455Q857 847 1284 730Z','acb6a0')
for i in range(258):
    x,y=R(4,1600),R(740,937)
    if 1160-(y-730)*4.2<x<1260+(y-730)*1.3:continue
    leaf(x,y,R(.54,1.42),R(-47,39),C(['275c46','609453','87ac52']))
    for j in range(7):oval(x+R(-25,26),y+R(-29,12),R(3,10),R(4,11),C(['ad89ae','f1bdc5','d5c7ef','755b89']))
rain(1024)
finish()

# 17 | winter finch
start('冬晴的红果','小鸟 白雪 冬日 红果 安静 晴天','b8d4df e7ebe9 fff2d7 c5d1d8')
oval(1096,328,394,396,'@gold',.81)
for i in range(109):
    x,y=R(0,1630),R(675,845)
    pine(x,y,R(36,116),C(['93b5bb','b3cfd0','8caaae']))
hills(746,42,'e0ebef')
hills(853,68,'fdfbef')
path('M1643 531Q1203 715 616 697Q1103 781 1653 642Z','533f3c')
path('M1636 537Q1195 698 663 700','-',1,'fcfcf7',43)
for x,y,k,r in [(1512,619,1.3,-39),(1324,683,1.4,38),(960,700,.89,-51),(827,696,.71,-42),(1590,566,1.68,-23)]:
    group(x,y,k,r)
    path('M0 0Q-53 -173 19 -278','-',1,'57403c',7)
    for i in range(22):
        a,b=R(-79,85),R(-317,-102)
        line(-13,b+83,a,b,'704332',2.4)
        oval(a,b,11,12,C(['be3528','ce4f2e','8b2722']))
        oval(a-3,b-6,3,2,'ffdc99')
        if i%3==0:oval(a,b-8,12,5,'fffef5')
    end()
group(1190,622)
for x in [-24,28]:
    line(x,21,x+9,-72,'453331',6)
    line(x,19,x-29,22,'453331',5)
path('M62 -94L253 -21L275 -14L244 -10L271 2L65 -35Z','3e4147')
path('M-97 -144C-121 -194 -45 -218 -14 -189Q47 -161 120 -59C58 -11 -30 27 -91 -43Q-119 -75 -97 -144Z',grad('plumage','4e4746 936445 e18a48 f6c191 ffe1b2'))
path('M-108 -151Q-90 -203 -42 -201Q-11 -201 16 -164L-23 -143Z','4c4542')
path('M-1 -146Q75 -165 159 -40Q74 -43 -4 -93Z','464446')
for i in range(9):
    group(1+i*5,-108-i*4,1,20+i*2)
    oval(58,0,59,7,C(['5d524d','807066','b49977','544944']))
    end()
path('M-99 -151L-144 -132L-95 -129Z','433837')
oval(-62,-153,13,13,'291e1b')
oval(-65,-157,4,4,'ffffef')
for i in range(153):
    a,b=R(-90,-6),R(-113,-42)
    line(a,b,a+R(1,6),b+R(2,9),C(['fff8df','ca5f31']),1.7,.48)
end()
snow(519)
finish()
assert len(index)==len(set(s['title'] for s in index))==18
(dst/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
