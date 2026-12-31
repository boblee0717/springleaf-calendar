"""Eighteen afternoons and evenings on an island campus."""
from random import Random
from math import sin,cos,pi
from pathlib import Path
import json
out=Path(__file__).resolve().parents[2]/'build/art/campus'
out.mkdir(parents=True,exist_ok=True)
index=[]
ink='283e53'; cream='fff8d9'; ice='fffefa'; gold='ffd581'
def n(x):return '%g'%round(x,1)
def c(a):return a if a=='none' else 'url(#'+a[1:]+')' if a[0]=='@' else '#'+a
def grad(k,colors,dir='v'):
    t='radialGradient' if dir=='r' else 'linearGradient'
    orient=' x2="0" y2="1"' if dir=='v' else ''
    colors=colors.split()
    d.append('<'+t+' id="'+k+'"'+orient+'>'+''.join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="#{x[:6]}" stop-opacity="{float(x[7:]) if len(x)>6 else 1}"/>' for i,x in enumerate(colors))+'</'+t+'>')
    return '@'+k
def put(t,f,a=1,s='none',w=1):
    b.append('<'+t+' fill="'+c(f)+'"'+(' opacity="'+n(a)+'"' if a!=1 else '')+(' stroke="'+c(s)+'" stroke-width="'+n(w)+'"' if s!='none' else '')+'/>')
def rect(x,y,w,h,f,a=1,r=0):put(f'rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{r}"',f,a)
def el(x,y,w,h,f,a=1,rot=0):put(f'ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w)}" ry="{n(h)}"'+(f' transform="rotate({n(rot)} {n(x)} {n(y)})"' if rot else ''),f,a)
def p(z,f,a=1,s='none',w=1):put('path d="M'+z+'"',f,a,s,w)
def l(z,s,w=1,a=1):p(z,'none',a,s,w)
def line(x,y,u,v,s,w=1,a=1):l(' '.join(map(n,[x,y,u,v])),s,w,a)
def g(x=0,y=0,t=1,r=0,extra='',a=1):b.append(f'<g transform="translate({n(x)} {n(y)}) rotate({n(r)}) scale({t}) {extra}" opacity="{a}">')
def end():b.append('</g>')
def start(title,tags,sky='b3dff6 fff7e4 fff1c2',dark=False):
    global b,d,R,U,C,night
    night=dark
    R=Random(2419+len(index));U=R.uniform;C=R.choice
    index.append(dict(title=title,tags=tags,tone='dark' if dark else 'light'))
    b=[];d=[]
    grad('sun','ffffee:1 ffe495:.5 ffd791:0','r')
    grad('glass','437791 87b1c2 cfe2d9')
    grad('metal','1d3746 5a8591 b0ccc2 466778 2c485d','h')
    grad('oak','f1c183 d48b51 a45939')
    grad('sea','4d94a1 86dbde 4092ae 215985')
    rect(0,0,1600,900,grad('sky',sky))
def save():
    # Dry flecks shared only within a single canvas.
    d.append('<pattern id="paper" width="167" height="153" patternUnits="userSpaceOnUse">'+''.join(f'<path d="M{n(U(0,167))} {n(U(0,153))}l{n(U(.2,4))} -.5" stroke="#{C((ice,ink))}" stroke-width="{n(U(.4,1.6))}" opacity=".075"/>' for i in range(1200))+'</pattern>')
    rect(0,0,1600,900,'@paper')
    assert b.count('</g>')==sum(x.startswith('<g ') for x in b)
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round"><defs>'+''.join(d)+'</defs>'+''.join(b)+'</svg>'
    (out/f'{len(index)-1:02}.svg').write_text(svg)
def flecks(x,y,w,h,k,palette=(ice,cream,gold),size=4):
    for i in range(k):
        t=U(.3,1)*size
        el(x+U(0,w),y+U(0,h),t,t*U(.3,1),C(palette),U(.2,.95),U(-64,64))
def cloud(x,y,t):
    g(x,y,t,a=.8)
    for j in range(16):
        a=U(-170,175);r=U(19,83)*(1-abs(a)/230)
        el(a,-r*.8,r*1.4,r,ice,.6)
        el(a+r*.3,-r*.6,r*1.1,r*.6,'ffd7c4' if sunset else 'c4e2ec',.4)
    for i in range(24):el(U(-205,210),U(-21,23),U(4,83),U(.4,6),ice,.6)
    end()
def birds(x,y,s=1):
    for i in range(6):
        g(x+U(-100,200),y+U(-50,65),s*U(.4,1),U(-20,25))
        p('-29 -13Q-10 -12 0 0Q11 -17 28 -15Q11 -10 2 6L-3 9Q-6 -5 -29 -13',ink,.7);end()
def leaf(x,y,r,pal):
    for i in range(23):
        h=U(0,6.28);q=r*U(.1,1);a=x+cos(h)*q;v=y+sin(h)*q*.71
        el(a,v,r*U(.14,.34),r*U(.11,.26),C(pal[:3] if v>y else pal[1:]),.9,U(-48,48))
    for i in range(47):
        h=U(0,6.28);q=r*U(.3,1.24)
        el(x+cos(h)*q,y+sin(h)*q*.75,r*U(.04,.15),r*.05,C(pal),U(.6,1),U(-66,66))
green='214957 346861 588952 91b64e d2d96a'.split()
blossom='945878 d0818a f59991 ffb8ad ffe4c4'.split()
lilac='584568 82649a a68dd6 d4aded fbd1ea'.split()
def tree(x,y,t=1,pal=green):
    g(x,y,t)
    p('-60 12Q-14 -40 -21 -226L-61 -355L-16 -282L5 -410L20 -258L97 -341Q7 -227 19 -157Q19 -23 53 12','443f49')
    l('-23 -12Q-3 -141 -9 -264L-34 -305','967753',7)
    l('2 -23Q-8 -113 7 -223L67 -308','665453',10)
    for i in range(15):
        a=U(-188,182);h=U(-476,-350)+abs(a)*.35
        l(f'0 -180 Q{a*.4:.1f} {h*.81:.1f} {a:.1f} {h:.1f}','493e41',U(5,12))
        leaf(a,h,U(67,114),pal)
    for i in range(6):leaf(U(-143,147),U(-506,-415),74,pal[1:]+[pal[-1]])
    end()
def school(x,y,t=1,k=7,m=3,angle=0,lit=False):
    g(x,y,t,extra=f'skewY({angle})')
    w=k*106
    rect(0,-m*86,w,m*86,'42556a' if lit else 'eeddb8')
    for j in range(m):
        g(0,-86*(j+1))
        rect(0,6,w,69,'202b45' if lit else '607880')
        for i in range(k):
            u=i*106
            rect(u+9,13,90,54,C(['ffd99b','253c57','eb9d5b']) if lit else '@glass')
            for r in range(4):rect(u+9+r*29,13,3,57,'33546c')
            rect(u+9,27,90,3,ink)
            p(f'{u+8} 12h90l-10 10h-80',ink,.4)
            rect(u,0,10,85,'76788a' if lit else 'fff0cb')
            rect(u+9,0,4,77,'496275',.8)
        for v,h,z in [(0,7,ink),(56,2,cream),(71,14,'ad7665'),(70,4,cream),(81,4,'8d5250')]:rect(-4,v,w+8,h,z)
        end()
    rect(-12,-86*m-13,w+24,16,'38516a')
    rect(-12,-86*m-13,w+24,6,'cc8661')
    rect(22,-86*m-30,w*.22,17,'eee2c3')
    end()
def vista(h=635,build=True,warm=False):
    global sunset
    sunset=warm
    for i in range(8):cloud(U(0,1570),h-U(44,96),U(.22,.63))
    for i in range(4):cloud(U(1050,1600),U(145,h-130),U(.47,1.3))
    for j,color in enumerate(('a9c8cf','7ea9b5','558997') if not warm else ('d7a09a','ac8192','71658c')):
        z='-10 900V'+str(h)
        for x in range(-10,1640,24):
            z+=f'L{x} {h-23+20*j+round(21*sin(x*.014+j*3)+17*cos(x*.006)+U(-8,8))}'
        p(z+'V900Z',color,.7)
    if build:school(U(50,400),h+43,.37,12)
    for x in range(-20,1650,38):
        leaf(x,h+13,U(27,53),green[1:]+['98b194'] if not warm else ['454967','655574','927080','f1a173'])
def floor(h=655,colors='f3c788 eeb575 b2674b',van=720):
    rect(0,h,1600,900-h,grad('ground',colors))
    for u in range(-1700,3001,226):line(van+(u-van)*.13,h,u,912,ink,2,.35)
    for a in [5,17,44,95,188]:line(0,h+a,1600,h+a,ink,2,.3)
    for i in range(320):el(U(0,1600),U(h,900),U(2,66),U(.5,2.8),C([ink,cream]),.2)
def wind(x,y,t=1):
    g(x,y,t)
    for i in range(25):
        g(U(-253,296),U(-195,272),U(.3,1.4),U(-93,88))
        p('-16 1Q-7 -10 15 0Q-7 10 -16 1',C(('ffdd8c','f39062','da875e','f9f8ca','9db952')),.9);end()
    end()
def fence(y,h,color=ink):
    for i in range(-400,1700,47):
        for a in [-1,1]:line(i,y,i+h*.64*a,y-h,color,1.2,.56)
    for i in range(0,1720,243):rect(i,y-h,9,h,'@metal')
    for j in [0,h]:rect(0,y-j,1600,7,color)
def shadow(x,y,w,h):el(x,y,w,h,ink,.3)
def rails(x,y,w,h):
    for i in range(x,x+w,34):rect(i,y,5,h,ink)
    for j in [0,18,h]:
        rect(x,y+j,w,9,'35536a');rect(x,y+j,w,3,'bce1dc')
def window(x,y,w,h):
    rect(x-15,y-15,w+30,h+30,'754943')
    rect(x,y,w,h,grad('pane','93cee1 fff7d2 fffde7'))
    d.append(f'<clipPath id="sill"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
    b.append('<g clip-path="url(#sill)">')
    for i in range(8):
        a=x+w*i/7
        line(a-32,y+h,a,y+h-124,'814c43',6)
        leaf(a,y+h-U(46,130),U(78,118),green[1:]+['ffdd8e'])
    end()
    for i in range(3):rect(x+i*w/2,y,11,h,'8d5a47')
    for i in [0,.33,.8,1]:rect(x,y+h*i,w,11,'975f44')
    rect(x-26,y+h,w+52,19,'e5af6a')
    el(x+105,y+h*.33,405,407,'@sun',.8)
def book(x,y,w,h,color,angle=0):
    g(x,y,1,angle)
    rect(0,0,w,h,color,1,6);rect(15,4,w-15,h-8,'f8e3ba')
    rect(11,1,8,h-2,ink,.3)
    for j in range(8):rect(21,U(5,h-5),U(3,w-23),1,'af855e',.6)
    p(f'0 0l38 -15h{w-4}l-34 15Z',color);end()
def plane(x,y,t,r):
    g(x,y,t,r)
    p('-214 -53L214 -13L-95 96L-113 26Z','819ab7',1,'658ca7',1)
    p('-214 -53L214 -13L-108 25Z',ice)
    p('-95 96L214 -13L-52 47Z','507995')
    p('-53 45L214 -13L-20 114Z','fff6d8')
    l('-210 -52L214 -13L-20 114',ice,3);end()

# Late monsoon, looking up from the painted baseline
start('雨停在罚球线','晴天 篮球 篮架 球场 雨后 夕阳 青春')
vista(634,False)
school(352,682,.46,14,3,-1)
floor(651,'9ecfd0 d7ede0 78b5c5 457b99')
for x in range(0,1600,66):
    el(x,U(695,756),U(18,56),U(13,68),'fff5ce',.35)
for i in range(430):
    el(U(300,1500),U(664,850),U(1,76),U(1,3),C([ice,'538496','ffd699']),.45)
l('0 868L1043 702H1600M672 902Q875 762 1600 749',ice,7)
p('787 767L1185 698H1600V767Z','da8055',.6)
fence(657,76)
tree(1539,697,1.48)
shadow(1246,712,317,14)
p('1348 704V180L1167 329V365L1310 263V704Z','325166')
rect(1311,242,32,460,'@metal')
l('1334 345L1176 245M1320 407L1194 279M1330 185L1183 101','41556a',12)
p('1030 186L1223 93V291L1030 358Z','d6eef2',.91,'395262',9)
l('1041 191L1215 108V282L1041 344Z',ice,4)
p('1064 253L1141 220V303L1064 329Z','f5fcf6',.72,'b5513b',6)
for i in range(13):
    a=pi*2*i/13
    for q in [-1,1]:
        l(f'{1080+45*cos(a)} {325+9*sin(a)}Q{1080+24*cos(a)} 351 {1080+22*cos(a+q*1.7)} {391+6*sin(a+q*1.7)}','64778b',3)
        l(f'{1080+45*cos(a)} {324+9*sin(a)}Q{1080+24*cos(a)} 350 {1080+22*cos(a+q*1.7)} {390+6*sin(a+q*1.7)}',ice,2)
put('ellipse cx="1080" cy="325" rx="48" ry="10"','none',1,'bd4723',7)
rect(1113,313,23,9,'e35b2b')
shadow(1032,807,100,17)
el(1043,758,51,51,grad('ball','ffc063 e4793e 9f432d','r'))
l('998 733Q1056 745 1091 776M1017 800Q1039 784 1066 713M1002 784Q1060 793 1087 732M1031 709Q1003 765 1061 805','5a3434',4)
el(1026,735,21,13,'ffce79',.6,-30)
el(1375,111,213,225,'@sun',.9);flecks(1000,50,580,630,94);save()

# Race day
start('弯道尽头的校庆','运动会 阳光宅男 奔跑 接力 跑道 彩旗 校庆')
vista(626,False)
p('0 632L1600 604V900H0','92bf5c')
p('-25 810Q777 588 1620 626V900H0',grad('run','ffa566 d66f54 a94d48'))
p('0 900V844Q485 659 970 672Q543 697 298 900Z','c8d679')
for j in range(7):
    l(f'{-65+j*341} 934Q{318+j*142} {646+j*3} 1630 {629+j*4}',cream,5)
for j in range(8):
    line(106+j*196,821+j*6,186+j*196,821+j*6,ice,12)
g(906,454,1,-1)
for j in range(11):
    rect(75-j*13,35+j*11,719,13,'36596c')
    rect(76-j*13,35+j*11,719,4,'ffeece')
    for i in range(37):rect(80-j*13+i*20,29+j*11,15,8,C(['de8061','4aa0a8','ffd692','ddd8bd']),1,2)
for i in range(5):
    x=i*162+53
    line(x,138,x+60,-77,ink,12);line(x+33,14,x-21,-87,ink,7)
p('-80 -115L688 -173V-44L-48 -59Z','405d72')
p('-80 -115L688 -173V-137L-48 -82Z','ffd7a6')
for i in range(18):line(-48+i*42,-83-i*3,-26+i*42,-59+i*.7,'7899a7',4)
end()
l('810 -55Q1290 454 1630 74',ink,3)
for j in range(17):
    a=(j+1)/18;x=810*(1-a)**2+2580*a*(1-a)+1630*a*a;y=-55*(1-a)**2+908*a*(1-a)+74*a*a
    g(x,y,1,53-104*a)
    p('-18 -2H18L7 60Z',C(['e06655','f9c748','3492b7','fff4d6','46ab8d']));end()
for x,y,t in [(1420,815,1.2),(1204,746,.84),(1088,700,.6)]:
    g(x,y,t)
    shadow(-23,0,97,9)
    p('-38 1L-9 -125H9L38 1Z','e85f3d');p('-20 -68H21L27 -44H-27Z',cream);p('7 -123L37 1H16Z',ink,.32)
    rect(-50,-9,102,12,'923e37',1,4);end()
wind(1187,385);save()

# Breeze from an open classroom window
start('靠窗第三排','等你下课 教室 课桌 窗帘 风 晴天','f4dfc0 fff5cd e5b373')
rect(0,578,1600,205,'ac754a')
for i in range(60):rect(i*30,578,3,192,'81523d')
rect(0,572,1600,15,'92533e')
floor(728)
window(992,-85,655,578)
for j in range(7):
    p(f'{1080+j*42} 120l32 28l-678 742h-106Z',cream,.12)
grad('drape','fffcf2 d9eef0 ffffe9 fce8c7 fffefd','h')
p('1007 -22C1028 128 1008 312 772 516Q802 569 867 534Q940 622 1032 500Q1121 463 1114 328Q1092 139 1164 -17Z','@drape',.96)
for i in range(6):
    l(f'{1017+i*23} -20C{1020+i*10} 172 {1026+i*10} 355 {790+i*46} {528+22*sin(i)}','bcad9b',4,.44)
def desk(x,y,t):
    g(x,y,t)
    for a in [5,60,221,274]:
        line(a,6,a-12,194,'455663',12);line(a-3,8,a-16,181,'adc1b4',3)
    p('-9 0L42 -40H292L245 0Z','fbd384',1,'a7693c',3)
    rect(-9,0,254,53,'@oak');p('245 0L292 -40V15L245 53Z','99543c')
    rect(-80,-25,13,229,'@metal');rect(54,-25,13,229,'@metal')
    rect(-98,-40,187,72,'@oak',1,11)
    for a in [-74,60]:
        el(a,-11,5,5,ink);el(a,-12,3,2,ice)
    p('-96 91H73L126 65H-33Z','d18b4f')
    rect(-96,91,169,12,'854033')
    end()
for x in [151,529,905,1276,1623]:desk(x,628,.83)
for x in [-140,343,821,1321]:desk(x,748,1.22)
book(969,720,123,13,'77aaad')
book(1411,720,172,21,'b14a3d')
plane(1126,659,.32,4)
flecks(744,205,753,611,153);save()

# Launch from the roof
start('纸翼越过顶楼','纸飞机 童年 蒲公英的约定 天台 屋顶 自由','97d2ec d6f1fa fff7df')
vista(720,False)
for i in range(36):
    x=U(-100,1500);y=U(633,729)
    school(x,y+75,.21,R.randint(3,7),R.randint(3,7))
    rect(x+12,y+53,14,23,'c4b5a7')
g(-12,726,1,-4)
rails(0,0,1660,214);rect(0,205,1660,110,'5a626a');end()
l('1478 776V247M1444 288H1512M1428 269H1495M1522 735V413M1493 440H1585M1507 452H1573',ink,4)
birds(1310,425,.79)
l('75 666Q905 524 1034 406C1235 214 663 388 1220 240',ice,2,.72)
plane(1188,246,1.15,-19)
el(972,235,156,151,'@sun',.7);wind(1200,435,.6);save()

# Botany homework
start('课本里的凤凰花','课本 书桌 书签 花瓣 手写的从前 留念','fff3d3 fbe2b4 f4c281')
rect(0,562,1600,360,grad('table','fbd59c f7cc83 d78b50 b56739'))
for i in range(360):
    el(U(0,1600),U(562,900),U(1,153),U(.5,2),C(['fff6c8','ab582e']),.25)
for i in range(6):book(1408+i*6,592-i*40,245,39,C(['773e44','243948','577870','e89e47']))
g(1047,615,1,-14)
p('-313 -166L258 -193L392 225L-285 236Z',ink,.4)
p('-325 -183L271 -199L369 214L-321 234Z','287676')
for i in range(8):
    g(0,-i*3)
    p('-314 -148Q-91 -187 -7 -153L12 233Q-98 183 -305 224Z','fff7dc',1,'cdac79',1.5)
    p('-7 -153Q139 -212 260 -180L352 207Q135 172 12 233Z','fff9e7',1,'c9a577',1.5)
    end()
p('-12 -174Q38 -200 77 -202L43 199L13 213Z',ink,.08)
for j in range(19):
    h=-133+j*16;l(f'-282 {h}q181 -22 241 4','b8cac2',1.2)
p('131 -188L152 -194L213 239L197 224L186 243Z','ce6154')
g(-245,123,1,-47)
for z in range(6):
    rect(0,-13+z*5,289,5,C(['477688','284260','a5e2df']))
p('288 -13L330 2L288 17Z','e0b581');p('318 -2L330 2L318 6Z',ink);rect(16,-13,18,30,'@metal');end()
l('82 137Q111 8 221 -103','596d46',4)
for j in range(6):
    g(85+j*16,119-j*34,.91,(-53 if j%2 else 63))
    l('0 0V-91','648047',2)
    for i in range(9):
        for a in [-1,1]:el(a*13,-6-i*10,16-i*.7,4,C(green[2:]),1,-a*31)
    end()
for x,y in [(198,-98),(93,23),(-198,-99),(377,117)]:
    g(x,y)
    for i in range(5):
        g(0,0,1,i*72)
        p('0 0C-5 -36 -57 -32 -27 -68Q-12 -87 21 -75C52 -41 3 -39 0 0Z',C(['f77143','ec5135','e54229','ffae50']),.94)
        for j in range(4):line(0,0,U(-15,16),U(-45,-21),gold,1)
        end()
    flecks(-11,-10,25,21,18,size=4)
    end()
end()
flecks(881,110,696,734,140);save()

# Stacks
start('闭馆前的斜阳','图书馆 书架 午后 阅读 等你下课','f5daa8 ffeab4 d6a178')
window(843,30,448,588)
floor(697,'efb263 bc7345 77413b')
for z in [0,1,2]:
    g(1168+z*189,-15-z*80,1+z*.12,extra='skewY(-9)')
    rect(0,0,222,863,'4a2a32')
    for a in range(7):
        y=a*124+104
        for i in range(11):
            t=U(63,104);x=10+i*17
            rect(x,y-t,16,t,C('cc6146 db9654 4e8273 417487 973c40 704749 ddbd7f'.split()),1,3)
            rect(x+1,y-t+1,2,t-3,'ffe8a7',.35)
            for j in [8,14,t-15]:rect(x+2,y-t+j,12,2,'ffe9a4',.75)
        rect(-6,y,231,14,'b37144');rect(-5,y,231,3,'ffcb7c');rect(0,y+14,222,11,ink,.4)
    rect(-7,-20,17,897,'764235')
    end()
for i in range(7):
    p(f'{912+i*42} 47l35 28l-643 850h-135Z',ice,.13)
g(1004,832,1,14)
for j in range(7):rect(0,-66-93*j,147,18,'@oak')
for j in [0,139]:
    rect(j,-702,19,715,'804737',1,7);rect(j,-702,7,705,'efb15f')
    for i in range(7):el(j+10,-56-93*i,4,4,ink)
end()
for i in range(4):book(690+U(-15,15),854-i*36,211,36,C(['973d3a','e8a653','356460']))
el(1043,261,375,374,'@sun',.51);flecks(720,70,776,754,227);save()

# A bicycle on the slope from school
start('凤凰木下的单车','单车 放学 花树 斜坡 回家 晴天 台湾')
vista(634,False)
school(851,696,.69,9,4,-4)
floor(676,'ffe5a2 d7ae72 9c6653',566)
p('0 672H1600V900H1190Z','bea885',.63)
rails(24,595,1218,97)
for j in range(5):tree(626+j*180,650+j*16,.26+j*.11)
tree(1434,719,1.36,blossom)
for j in range(280):
    el(U(688,1670),U(711,923),U(5,50),U(1,9),C(['593f4d','fff8ae','ffd991']),.36,-9)
g(1160,658,1.02,-2)
for x in [-137,137]:
    shadow(x-24,141,187,11)
    put(f'ellipse cx="{x}" cy="34" rx="104" ry="104"','none',1,ink,11)
    put(f'ellipse cx="{x}" cy="34" rx="97" ry="97"','none',1,'d7d2b6',5)
    for i in range(30):
        a=i*pi/15;line(x,34,x+94*sin(a),34+94*cos(a),'fff2c3',1.4)
    el(x,34,10,10,ink)
l('-137 34L-62 -78L-7 62L-137 34L-62 -78L98 -99L-7 62M137 34L92 -153','2f6e75',11)
l('-63 -82L-80 -121M96 -129L83 -162Q78 -177 121 -158M-27 34L4 85',ink,8)
el(-83,-119,42,11,'4b3737',1,-5)
l('-137 34L-8 42Q27 59 0 80L-137 42Z','6b5944',4)
el(-7,62,18,18,ink)
p('95 -142H205L192 -70H113Z','b37845')
for j in range(9):line(97+j*13,-141,114+j*9,-71,'774c35',3)
for j in range(7):line(99+j*2,-141+j*10,203-j*2,-141+j*10,'f8cb7c',4)
leaf(143,-166,42,green);flecks(93,-205,101,52,48,(ice,gold,'e25a3d'),10)
end()
wind(1124,421);el(996,144,303,260,'@sun',.84);save()

# Swimming club
start('夏天的第五泳道','泳池 游泳 清凉 夏天 阳光宅男 蓝色')
vista(627,False)
school(167,664,.4,14,3)
rails(0,582,1620,73)
for x in [1133,1256]:
    rect(x,163,17,484,'@metal')
    for j in range(6):rect(1137,232+j*50,132,7,'@metal')
for x,y,w in [(982,169,356),(1048,323,290),(1107,476,231)]:
    p(f'{x} {y}h{w}v23h-58l-50 63h-28l-40 -63h-{w-176}Z','376780')
    rect(x-5,y-6,w+12,16,'9dd8d0');rect(x-5,y-6,w+12,5,ice)
    rails(x+163,y-68,w-161,67)
rect(0,644,1600,256,'@sea')
for i in range(920):
    x=U(0,1600);y=U(646,900)
    el(x,y,U(2,56),U(.5,3.4),C(['b1f8df',ice,'175279','60b8cf']),U(.15,.75))
for j in range(6):
    for i in range(43):
        t=(i/43)**2
        x=766+j*107+(j-2)*t*590;y=647+266*t
        el(x,y,6+t*26,2+t*10,'e55837' if i%8<4 else cream,1,8 if j>2 else -8)
p('1432 644H1600V900H1139Z','ffedb6')
for i in range(9):line(1428-i*33,647+i*29,1600,647+i*29,'ab876a',2)
for x in [1250,1387]:
    l(f'{x} 835v-177c0 -87 98 -97 98 -13v93',ink,22)
    l(f'{x-2} 835v-177c0 -87 98 -97 98 -13v93','d0e7dd',12)
    l(f'{x-5} 830v-177c0 -87 98 -97 98 -13',ice,4)
flecks(0,689,1555,221,270);birds(1045,95);save()

def stars():
    for i in range(850):
        x=U(0,1600);h=U(0,650);r=U(.4,2.1)
        el(x,h,r,r,ice,U(.2,.98))
        if i%31==0:el(x,h,10,10,'@sun',.7)
    for i in range(280):
        x=U(870,1600);h=(1600-x)*.84+U(-110,120)
        el(x,h,U(5,74),U(5,42),'d8ceed',.074)
def skyline(y):
    for j in range(62):
        x=U(-95,1600);h=U(16,162);w=U(26,105)
        rect(x,y-h,w,h+95,C(['252942','414261','282d49','484161']))
        for v in range(12,int(h),13):
            for k in range(6,int(w)-9,13):
                if U(0,1)>.52:rect(x+k,y-v,7,5,C([gold,cream,'6baed1']),U(.33,.9))
# Stargazing
start('天文社的屋顶','星晴 天文社 望远镜 屋顶 星星 流星 夜景','101831 283269 786795 f9a573',True)
stars()
for x,y,t in [(1061,174,1),(972,319,.42),(1422,347,.7)]:
    g(x,y,t,-35);p('0 0L318 -1L0 4Z','c8f6ff',.9);el(0,0,25,25,'@sun');end()
skyline(725)
floor(754,'635479 393556 242638')
rails(0,596,1600,162)
g(1177,503)
for x in [-183,7,198]:
    line(0,-14,x,345,ink,19);line(1,-16,x+4,343,'a4afbe',3)
    line(x*.55,173,0,201,ink,11)
rect(-25,-127,53,151,'202438')
el(-1,-43,44,41,'394864');el(-1,-43,22,22,'8c8bab')
g(0,-114,1,-35)
rect(-184,-42,399,84,grad('scope','d1eff2 889db9 4c5773'))
for x in [-196,-108,46,194]:
    rect(x,-48,21,96,'181d33');rect(x+3,-48,4,96,'677e93')
rect(-245,-13,59,27,'718eae')
rect(-258,-19,24,36,'151831')
rect(-97,-58,23,23,'262944');rect(-130,-72,121,19,'7694aa')
el(216,0,13,48,'171837');el(218,0,10,40,'356687')
end();end()
book(1346,845,145,25,'635b7b');book(1330,818,164,26,'be8257');el(1342,798,123,116,'@sun',.64);save()

# Guitar practice
start('音乐教室的木吉他','吉他 音乐教室 彩虹 安静 搁浅 午后','eed2aa fff3c8 c48255')
window(923,-132,688,728)
floor(645,'ffd993 cc8049 853c31')
for i in range(4):
    p(f'{947+i*144} 231l117 9l-632 628h-327Z',cream,.22)
for v in [967,1445]:
    for x in [-91,91]:line(v+x,636,v+x*1.37,864,'59352d',24)
    rect(v-130,606,266,36,'764334',1,10)
    el(v,608,133,18,'dda467')
shadow(1154,863,266,26)
g(1154,637,1,12)
body='0 -193C160 -205 134 -98 107 -59C64 11 183 33 156 141C137 249 -136 254 -156 142C-183 37 -68 7 -107 -61C-143 -116 -141 -198 0 -193Z'
g(23,0);p(body,'782f27',1,'532f30',7);end()
p(body,grad('honey','d08337 ffc26b d47a32'),1,'743e28',6)
for x in range(-77,84,6):line(x,-168,x,193,'66361e',1,.12)
for r,f in [(68,'5a3223'),(63,'f4ba6d'),(59,'663128'),(56,'edab55'),(51,'281c25')]:el(0,-32,r,r,f)
p('-27 -136L-19 -470H19L27 -136Z','583433')
rect(-66,110,132,29,'59312b',1,6)
rect(-34,-543,68,113,'753a25',1,13)
for i in range(18):
    y=-432+i*21-i*i*.23
    line(-21,y,21,y,'ecba80',3)
for i in range(6):
    x=i*6-15
    line(x,-445,x*1.76,122,cream,1.2)
    a=(-1 if i<3 else 1);y=-521+i%3*33
    line(x,-445,a*22,y,cream,1.4);line(a*19,y,a*48,y,'b5a498',7)
    el(a*48,y,9,13,cream)
end()
flecks(819,192,756,664,202);el(1445,304,199,199,'@sun');save()

# Bat and ball resting in the dugout
start('第九局的长椅','棒球 球棒 操场 夏日 约定 青春','bedfed fff6cc ffb976')
vista(629)
rect(0,654,1600,175,'86ab67')
p('0 808L478 669H867L1600 788L1600 861H0Z','d9935a')
l('94 781L675 661L1430 808',cream,8)
tree(1591,713,1.14)
fence(750,154,'486676')
for i in range(4):
    y=719+i*46
    p(f'0 {y}L1600 {y-36}V{y+6}L0 {y+47}Z','@oak')
    line(0,y+46,1600,y+7,'683e32',5)
for x in [233,727,1358,1402]:
    for i in range(3):el(x,737+i*46-x*.023,6,4,'654438')
shadow(1222,794,216,20)
g(1017,773,1,29)
p('-23 0L-18 -241Q-19 -330 -41 -432L-46 -651Q-46 -711 0 -711Q46 -711 46 -651L41 -432Q19 -330 18 -241L23 0Z',grad('bat','91462c e79c4e ffc880 b86b3d','h'),1,'7c4e3a',3)
for i in range(17):
    line(-18,-218+i*12,18,-205+i*12,'402f34',15);line(-17,-216+i*12,17,-203+i*12,'816059',3)
rect(-34,-15,68,25,'8b5031',1,9)
for i in range(6):l(f'{-25+i*9} -654q-16 114 0 277','70472d',1,.31)
end()
shadow(1286,808,108,14)
g(1285,726,1,-20)
el(0,0,86,86,grad('hide','fffceb f4deb1 b88870'),1)
for k in [-1,1]:
    z=[]
    for i in range(21):
        y=-67+i*6.7;x=k*(29+y*y/180)
        z.append(f'{x} {y}');line(x-6,y-5,x+6,y+4,'ae3429',3.5)
    l(' '.join(z),'b63322',2)
end()
wind(1200,354);save()

# School bell
start('钟楼下的蓝花楹','校园 钟楼 花海 旧时光 回忆 蓝花楹','d5e7fa fff5e8 ffbda8')
vista(657,False)
school(169,799,.71,18,3,-4)
floor(764,'ffe7bb e3a579 855758')
g(1169,746)
rect(-110,-462,222,492,'b66e53')
for i in range(34):
    y=-462+i*14
    line(-110,y,111,y,'edb189',1)
    for j in range(6):rect(-109+j*34+i%2*17,y,1,14,'e3a988')
p('111 30V-462L194 -417V19Z','824a46')
for y in [-461,-264,26]:
    rect(-125,y,248,18,'f8d7a0');p(f'123 {y}l82 18v19l-82 -19Z','b37355')
for j in [-98,83]:rect(j,-452,16,472,'f1bf8d')
for x in [-62,0,62]:
    g(x,0)
    p('-22 25V-181A22 22 0 1 1 22 -181V25Z','334456',1,'f6c69a',7)
    for y in range(-161,10,21):rect(-19,y,38,3,'bb9874')
    end()
p('-143 -461L-18 -590L103 -590L210 -428L121 -461Z','4b7880')
p('103 -590L210 -428L121 -461L15 -590Z','335269')
for i in range(9):line(-129+i*29,-463,-18+i*4,-590,'a5c1b1',3)
l('4 -585V-652','494957',5);el(4,-653,8,8,gold)
for r,f in [(85,'804537'),(78,cream),(73,'524438'),(68,'fff1c5')]:el(0,-360,r,r,f)
for i in range(12):
    g(0,-360,1,i*30);rect(-2,-64,4,10,'9a6449');end()
l('-31 -391L0 -360L44 -377',ink,6);el(0,-360,7,7,'9a5536');end()
for x,y,t in [(1570,772,1.22),(821,779,.56),(421,776,.36),(77,788,.38)]:tree(x,y,t,lilac)
birds(969,207,.8)
flecks(0,757,1600,143,380,lilac[1:],8);wind(1086,425,.54);save()

# Rowing practice
start('划船队的晚霞','河堤 社团 划船 夕阳 橘子汽水 晚风','f2c2ac ffe3ae ff9875')
vista(641,False,True)
el(1032,498,285,280,'@sun')
el(1032,498,69,69,'fffdd5')
birds(1157,395,.9)
rect(0,640,1600,260,grad('river','ac7290 ffaa7e 835778 443c60'))
for i in range(1200):
    x=U(0,1600);y=U(641,900)
    a=U(.2,.9)
    el(x,y,U(2,68),U(.6,3),C([gold,cream,ice]) if abs(x-1032)<U(3,192) else C(['ffad84','f9c68b','663d66']),a)
g(1444,618,1,-4)
rect(-185,-187,405,224,'6f4250');rect(-134,-153,257,185,'382d44')
for x in [-177,141]:rect(x,-182,29,234,'c4795b')
p('-233 -180L-31 -325L220 -190L220 -164L-31 -289L-233 -163Z','43283b')
p('-193 -183L-31 -290L187 -183Z','bf7053')
for i in range(6):rect(-123,-119+i*24,244,11,C(['fdc45c','cd7659','c54341','f2975d']),1,6)
for i in range(3):
    g(-34+i*45,-217,.28,30)
    p('-14 -45Q0 -74 14 -45V41L5 84H-5L-14 41Z',cream)
    rect(-3,51,6,186,cream);end()
end()
for x,y,t,r in [(742,788,.73,2),(1097,838,1.16,-7)]:
    g(x,y,t,r)
    shadow(22,16,370,21)
    p('-343 -45Q-215 -3 310 -42L366 -77Q326 31 172 29H-215Q-318 23 -343 -45Z','933033')
    p('-343 -45Q-114 -114 366 -77Q121 -4 -343 -45Z','482c44',1,'ffcc83',7)
    for i in range(6):line(-237+i*87,-37-i*2,-218+i*87,-64-i*3,'ba714e',12)
    for i in [0,1]:
        g(-85+i*127,-44,1,-43)
        rect(-14,-214,28,87,'ffb336',1,11);rect(-4,-134,8,233,'623750')
        end()
    end()
for j in range(12):
    x=1310+j*32
    p(f'{x} 900l112 -172h33l-107 172Z','71424b',1,'302940',3)
for x,y in [(1456,757),(1377,871)]:
    rect(x,y-108,32,133,'432b3d');el(x+16,y-106,16,6,'c08268')
save()

# Commuter train
start('放学经过平交道','列车 放学 铁路 黄昏 回家 等你下课','eabcc5 ffd3b5 ffd880')
vista(639,False,True)
school(444,691,.46,10,3,-3)
for j in range(4):
    y=665+j*57
    rect(0,y,1600,82,'70556a')
    for i in range(42):el(U(0,1600),y+U(0,55),U(2,11),U(1,4),'453952')
    rect(0,y,1600,11,ink);rect(0,y,1600,4,'fdd398')
g(29,597,.63)
for j in range(4):
    g(j*703,0)
    for x in [74,167,525,622]:el(x,92,31,31,'312636')
    rect(0,-103,695,182,'eee0b8',1,18)
    rect(0,24,694,34,'c95a49')
    rect(0,-118,695,29,'60556b',1,16)
    for x in [17,250,481]:
        rect(x,-87,67,151,'cfb9a5',1,7)
        rect(x+9,-68,48,72,'513d54',1,5)
        rect(x+85,-69,116,77,'503f5b',1,6)
        rect(x+88,-66,110,65,'fcb06b',1,4)
        for j in range(3):rect(x+91+j*35,-68,6,74,'534151')
    end()
end()
for j in range(3):l(f'0 {183+j*63}Q611 {422+j*30} 1211 {198+j*52}L1600 {289+j*58}','634756',2,.36)
rect(1192,143,27,701,'@metal')
for t in [45,-45]:
    g(1206,188,1,t)
    rect(-193,-25,386,50,'f5b43e',1,4)
    for x in [-166,-80,39,123]:rect(x,-25,39,50,'312a37')
    end()
for x in [1137,1275]:
    el(x,353,73,73,'2f293a')
    el(x,353,53,53,'672d3e')
    if x==1137:
        el(x,353,44,44,'ff5435')
        el(x,353,83,83,'@sun',.7)
        for i in range(80):el(x+U(-29,29),353+U(-29,29),2,2,'ffc449')
rect(1146,669,112,172,'3e3849',1,7)
rect(0,680,1204,31,'f7c351')
for x in range(0,1196,97):p(f'{x} 680h47l18 31h-47Z',ink)
for x in range(0,1654,112):leaf(x,908,U(64,124),['252c43','3c3648','646144','b89555'])
birds(966,174,.7);save()

# Hydrangeas in laboratory glassware
start('实验室里的绣球花','实验室 花瓶 烧瓶 绣球花 蓝色 夏天','d3e9e8 fcf4d5 fff4d2')
window(1018,-106,628,678)
rect(0,615,1600,285,grad('stone','f7dbab fff1c7 bea591'))
for i in range(145):el(U(0,1600),U(615,911),U(4,112),U(1,2),C([ice,'b2896b']),.32)
for x in [847]:
    rect(x,562,10,146,'@metal')
for j in range(6):
    g(731+j*48,688,.68)
    p('-19 -211V-14A19 19 0 0 0 19 -14V-211Z','bce7ee',.5,'4b8a9c',4)
    p('-14 -95V-14A14 14 0 0 0 14 -14V-95Z',C(['d58e7f','74afba','fff3ab']),.7)
    l('-20 -211H21M-10 -198V-23',ice,5);end()
for y in [567,686]:rect(678,y,356,16,'a46843',1,6)
for x in [696,1000]:rect(x,569,19,152,'794638')
def flask(x,y,t):
    g(x,y,t)
    shadow(17,7,204,28)
    p('-45 -362V-245L-153 -57Q-193 2 -96 4H110Q179 4 151 -57L45 -245V-362Z','c5e8e4',.59,'437892',5)
    p('-100 -139L-150 -47Q-171 -2 -93 -3H110Q164 -6 146 -47L98 -139Z','529fb0',.7)
    el(0,-139,99,16,'a8e7dd')
    el(0,-361,58,13,'9bc6ca');el(0,-362,45,8,'41758a')
    l('-36 -340V-245L-137 -65M130 -67L70 -183',ice,10,.8)
    for i in range(6):line(58+i*8,-184+i*22,84+i*10,-184+i*22,ice,4)
    flecks(-91,-128,180,100,44);end()
flask(1212,812,1);flask(1486,856,.55)
for x,y,r in [(1033,258,127),(1419,218,130),(1218,151,155),(1270,311,113)]:
    l(f'1184 699Q1220 501 1207 433L{x} {y}','436d56',7,.8)
    leaf(x,y+44,r*1.2,green)
    for i in range(112):
        a=U(0,2*pi);v=U(.1,1)*r
        g(x+v*sin(a),y+v*cos(a),U(.6,1.6),U(0,70))
        f=C(['526bb2','94afe3','b9d8f2','8ca4e1','c4b8ef','f0e5ff'])
        for j in range(4):
            el(10*cos(j*pi/2),10*sin(j*pi/2),12,8,f,.98,j*90)
        el(0,0,3,3,cream);end()
flecks(909,38,660,814,173);save()

# Floodlights after evening practice
start('夜训后的球门','夜空 足球 球场 星晴 练习 同伴','10243b 1d4162 856392 ffc588',True)
stars()
skyline(738)
school(206,691,.38,13,3,0,True)
for x,y,t in [(259,589,.28),(1412,166,1),(855,482,.45)]:
    g(x,y,t)
    rect(-15,0,30,575,'@metal')
    rect(-115,-48,230,96,'17243d',1,8)
    for j in range(3):
        for i in range(7):
            el(i*32-96,j*30-30,12,11,cream)
            el(i*32-96,j*30-30,24,21,'@sun')
    el(0,0,286,214,'@sun',.6)
    p('-109 34L-516 620H268L105 35Z','defae2',.075)
    end()
rect(0,698,1600,202,grad('field','619484 365472 142d3b'))
for i in range(1800):
    x=U(0,1600);y=U(705,901)
    line(x,y,x+U(-4,3),y+U(-2,9),C(['9eda94','c9cd75','4bc7bc']),1,.42)
l('0 890L850 746H1600M0 801L793 712H1600M521 903L1372 747',ice,5,.8)
g(935,497,1,-3)
l('0 240V0H458V240M458 0L561 226H458M0 0L109 224H560',ice,11)
for j in range(26):line(j*18,0,106+j*18,224,'c0e0d4',1.7)
for j in range(14):line(7*j,16*j,458+j*7,16*j,'bdded8',1.7)
end()
shadow(1081,863,179,17)
g(1171,788)
el(0,0,73,73,grad('leather','f3fff4 c0d4c3 698398'))
for i in range(5):
    g(0,0,1,i*72)
    p('-22 -65L-19 -53L2 -44L20 -57L20 -68Q2 -78 -22 -65',ink)
    l('2 -44L-4 -17M20 -57L43 -52',ink,2)
    end()
p('-24 -8L-4 -23L21 -13L19 14L-9 23Z',ink);end();save()

# Graduation
start('把方帽抛向夏天','毕业季 毕业典礼 帽子 凤凰花 再见 祝福','b0e3f4 fff9e1 ffc786')
vista(668,False)
school(110,935,.87,17,4,-3)
for x,y,s in [(1544,814,1.33),(87,941,.47),(765,924,.45)]:
    g(x,y,s)
    p('-20 0Q12 -279 -34 -477H-2Q28 -273 22 0Z','755143')
    for j in range(24):line(-16,-j*18,12,-j*18-6,'b87e55',4)
    for j in range(13):
        g(-15,-458,U(.6,1.23),U(-100,114))
        p('0 0Q73 -178 217 -135Q116 -147 0 0','54834d')
        for i in range(24):
            a=i/24
            g(2*a*(1-a)*76+217*a*a,-355*a*(1-a)-135*a*a,1-a*.63,-32+a*65)
            p('0 0Q-17 -78 31 -108Q7 -56 12 -4Z',C(green[1:]));end()
        end()
    end()
for x,y,t,r in [(1316,448,.54,30),(923,523,.4,-31),(1085,268,1.03,-17),(1488,74,.35,22)]:
    g(x,y,t,r)
    p('-98 0V83Q0 149 98 83V0Z',grad('cap'+str(x),'121f35 425673 203047','h'))
    p('-203 -32L5 -102L202 -19L-6 51Z','273957',1,'10243b',7)
    p('-202 -31L0 -100L85 -65L-119 -1Z','5f7796',.42)
    l('0 -29L137 -5Q191 4 175 138',gold,5)
    p('175 105L145 176L184 186L184 113Z','e0a039')
    for i in range(7):line(175+i,108,148+i*6,182,'ffd067',2)
    el(0,-28,10,7,gold);end()
for i in range(155):
    g(U(864,1617),U(0,818),U(.4,1.4),U(-170,170))
    p('0 0Q4 -10 15 -11L18 -4L4 7Z',C(['e76756','ffd878','ef987c','fff5bc','38afbd']))
    end()
for x in range(0,1630,65):leaf(x,900,U(63,113),blossom)
el(908,181,205,183,'@sun',.8);save()

# Last bus
start('校门口的末班车','雨天 站台 放学 候车 听见下雨的声音 雨伞','122e45 304c66 607987 a8aab2',True)
skyline(764)
rect(0,715,1600,185,grad('wet','42616c 17354d 4c7883'))
for i in range(880):
    x=U(0,1600);y=U(717,898)
    el(x,y,U(3,76),U(.5,3.8),C([gold,cream,'ef8155'] if x>900 else ['a9ccce','678aa4','112f43']),U(.12,.75))
g(919,215)
rect(0,0,680,508,'223d53')
rect(21,37,637,413,grad('light','ffe5a0 98887b 41565c'))
for i in range(4):rect(23+i*209,0,14,477,'334659')
for j in range(3):
    rect(39+j*209,38,179,11,cream)
    el(129+j*209,43,154,132,'@sun',.87)
p('-82 -12L712 -49V16L-82 49Z','132737')
l('-78 -11L709 -48','548484',10)
for x in [1,622]:
    rect(x,27,34,516,'@metal')
for a in [95,515]:rect(a,393,23,116,'202839')
for i in range(5):
    rect(63,294+i*24,525,22,'935033',1,6)
    rect(63,294+i*24,525,4,'e09954')
end()
shadow(1212,745,242,19)
g(1222,552,1.02,13)
l('0 -230V128Q0 194 -51 189Q-82 187 -80 145','312738',12)
p('-263 -16Q-208 -170 0 -207Q204 -173 263 -16Q184 -60 125 -14Q63 -63 0 -13Q-68 -58 -131 -15Q-198 -49 -263 -16Z','ce423b')
p('-131 -15Q-126 -142 0 -207Q-22 -94 0 -13Q-68 -58 -131 -15','fd8852')
p('0 -207Q145 -134 125 -14Q184 -60 263 -16Q204 -173 0 -207','f46d49')
l('-263 -16Q-208 -170 0 -207Q204 -173 263 -16','ffb876',4)
for x in [-263,-131,0,125,263]:el(x,-12,4,6,'ffdd9a')
end()
for i in range(1260):
    x=U(0,1635);y=U(0,940)
    line(x,y,x+6,y-21,'c6edf4',U(.6,1.9),U(.1,.36))
for i in range(61):
    x=U(0,1600);y=U(767,905)
    l(f'{x} {y}q19 11 45 0q-18 -9 -45 0','b7dad6',1,.65)
save()
(out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
