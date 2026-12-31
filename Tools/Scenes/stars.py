"""Eighteen nights. All shapes are drawn in SVG user coordinates."""
import json, random
from math import sin, cos, pi, exp
from pathlib import Path

out = Path('build/art/stars')
out.mkdir(parents=True,exist_ok=True)
index = []
dark='080f25'
gold='ffdf97'
white='fff4d7'
R=random.uniform
pick=random.choice

def col(c):
    return c if c.startswith('url') or c=='none' else '#'+c
def grad(colors,rad=False,axis='x1="0" y1="0" x2="0" y2="1"'):
    id='g'+str(len(defs))
    tag='radialGradient' if rad else 'linearGradient'
    items=colors.split()
    stops=''
    for i,v in enumerate(items):
        c,_,alpha=v.partition('/')
        stops+=f'<stop offset="{i/(len(items)-1):.4f}" stop-color="{col(c)}" stop-opacity="{alpha or 1}"/>'
    defs.append(f'<{tag} id="{id}" {"" if rad else axis}>{stops}</{tag}>')
    return f'url(#{id})'
def horiz(colors):
    return grad(colors,False,'x1="0" y1="0" x2="1" y2="0"')
def part(shape,c,o=1,s='none',w=1):
    a=(f' opacity="{o:.3f}"' if o!=1 else '')+(f' stroke="{col(s)}" stroke-width="{w}"' if s!='none' else '')
    svg.append('<'+shape+' fill="'+col(c)+'"'+a+'/>')
def ell(x,y,a,b,c,o=1,s='none',w=1):
    part(f'ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{a:.2f}" ry="{b:.2f}"',c,o,s,w)
def dot(x,y,r,c,o=1):
    part(f'circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}"',c,o)
def rect(x,y,w,h,c,o=1):
    part(f'rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"',c,o)
def p(d,c,o=1,s='none',w=1):
    part(f'path d="{d}"',c,o,s,w)
def line(d,c,w=1,o=1):
    p(d,'none',o,c,w)
def pts(ps):
    return 'M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in ps)
def group(x=0,y=0,a=0,k=1):
    svg.append(f'<g transform="translate({x} {y}) rotate({a}) scale({k})">')
def end():
    svg.append('</g>')
def clip(d):
    name='c'+str(len(defs))
    defs.append(f'<clipPath id="{name}"><path d="{d}"/></clipPath>')
    svg.append(f'<g clip-path="url(#{name})">')
glows={}
def glow(x,y,r,c,o=.8,h=None):
    if c not in glows:
        glows[c]=grad(f'{c} {c}/.55 {c}/.20 {c}/.05 {c}/0',True)
    ell(x,y,r,h or r,glows[c],o)
def spark(x,y,r,c=white,o=1):
    glow(x,y,r*8,c,o*.6)
    p(pts([(x-r*3,y),(x-.46*r,y-r*.4),(x,y-4*r),(x+r*.46,y-r*.4),(x+r*3,y),(x+r*.46,y+r*.4),(x,y+4*r),(x-r*.46,y+r*.4)]),c,o)
    dot(x,y,r*.75,white,o)
def begin(title,tags,colors,n=760):
    global svg,defs,glows
    index.append(dict(title=title,tone='dark',tags=tags))
    random.seed(1500+len(index))
    svg=[]; defs=[]; glows={}
    rect(0,0,1600,900,grad(colors))
    for _ in range(n):
        x=R(0,1600); y=R(0,770)
        o=R(.18,.96)*(.31 if x<845 and y<580 else 1)
        r=.28+R(0,1)**4*1.4
        if r>1.58 and x>870: spark(x,y,r*1.32,pick([white,'bfefff','ffd5ba']),o)
        else: dot(x,y,r,pick(['c4ebff',white,'f9d4fb']),o)
def save():
    (out/f'{len(index)-1:02d}.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round"><defs>'+''.join(defs)+'</defs>'+''.join(svg)+'</svg>')
def ridge(y,amp,c,phase=0,rough=4):
    ps=[(x,y+amp*(.44*sin(x/155+phase)+.36*sin(x/84+phase*2)+.13*sin(x/43+phase)+.08*sin(x/18)+.035*sin(x/9))+R(-rough,rough)) for x in range(-10,1615,5)]
    p(pts(ps)+'V930H-10Z',c)
    return ps
def water(y,colors,light=gold,cx=1230):
    rect(0,y,1600,920-y,grad(colors))
    glow(cx,y,390,light,.23,460)
    for _ in range(720):
        v=R(0,1); yy=y+(900-y)*v
        x=R(0,1600) if _<460 else random.gauss(cx,24+115*v)
        w=R(2,24)*(1+v*1.45)
        ell(x,yy,w,R(.3,1.5),pick([light,white]) if _>460 else pick([dark,'7aa8cc']),R(.08,.60 if _>460 else .28))
def moon(x,y,r,c='ffe19d'):
    glow(x,y,3.5*r,c,.63);glow(x,y,1.45*r,c,.6)
    dot(x,y,r,grad(white+' '+c+' ffa276'))
    for _ in range(55):
        a=R(0,pi*2); b=R(.2,.90)*r
        dot(x+b*cos(a),y+b*sin(a),R(.007,.084)*r,'c87e69',R(.03,.11))
def meteor(x,y,l,a=-30,c='ffbb9a'):
    group(x,y,a)
    p(f'M0 -2 L{l} 0 L0 2Z',horiz(white+' '+c+' '+c+'/0'))
    glow(28,0,l*.64,c,.38,10)
    spark(0,0,3,c)
    end()
def pine(x,y,h,c=dark):
    group(x,y,0,h/100)
    p('M-2 0L0 -100L2 0Z',c)
    for k in range(12):
        w=4+1.42*k;b=-94+k*6.4
        for sign in [-1,1]:
            p(pts([(0,b-6),(sign*w*.57,b+3),(sign*w*R(.85,1.23),b+R(8,15)),(sign*w*.57,b+9),(sign*w*.75,b+13),(0,b+7)]),c)
    end()
def person(x,y,k=1,c=dark,scarf='ed815b'):
    group(x,y,0,k)
    dot(0,-67,8,c);p('M-5 -61Q-13 -56 -13 -42L-18 -23Q0 -18 16 -24L11 -51Q10 -60 4 -61Z',c)
    line('M-6 -26L-7 -3H-11M5 -26L8 -3H12',c,6)
    p('M-9 -59L8 -60Q22 -55 31 -63Q45 -70 58 -63Q48 -65 40 -62Q23 -50 -9 -55Z',scarf)
    end()
def lamps(y,n=130,x1=0,x2=1600):
    for i in range(n):
        x=R(x1,x2);yy=y+R(-14,17);r=R(.45,2.4)
        glow(x,yy,8*r,'ff9b4a',.54);dot(x,yy,r,gold)
def birds(x,y):
    for i in range(8):
        group(x+R(-113,95),y+R(-45,46),R(-24,21),R(.32,1.12))
        p('M-15 -7Q-8 -8 0 -1Q4 -8 16 -9Q6 -6 0 3Q-8 -5 -15 -7',dark)
        end()

begin('极光划过冰湾','极光 北欧 皮艇 幻想 冰川 爱在西元前','050e25 0a233f 11707d 5fe8cf')
def aur(x):
    return 240+115*sin(x/176+1.7)+70*sin(x/105+3)+22*sin(x/53)
for j in range(2):
    ps=[(x,aur(x)+j*88) for x in range(718,1730,3)]
    for x,y in ps:
        t=min(1,(x-718)/300)
        h=R(185,420)
        glow(x,y-h*.19,48,'4efbbe' if j else '2ac5e8',t*.046,h*.8)
        p(f'M{x} {y}l{h*.25} {-h}l{-h*.25+3.5} {h}Z',grad('41bde4/0 42e4cc/.36 b0ffae'),t*R(.15,.53))
    line(pts(ps),'a3ffcd',2,.16)
glow(1160,530,500,'89ffce',.5,164)
ridge(584,78,'286380',1)
for x,y,w in [(980,501,223),(1140,411,318),(1432,365,318),(1556,410,180),(356,591,155)]:
    p(f'M{x-w} 663L{x} {y}L{x+w} 663Z','123453')
    group(x,y,0,w/318)
    p('M0 0L-20 52L-38 58L-26 84L-94 110L-72 118L-208 164L-151 124Z','6eb4c5')
    p('M0 0L48 36L58 63L119 93L43 70L17 46L15 81Z','336381')
    end()
ridge(619,40,'112944',3)
water(638,'308a95 175476 07182e','7cfdd0',1100)
p('M0 620L162 649L434 667L251 682L0 684ZM1600 595L1444 648L1342 655L1600 670Z','091c34')
for x in range(0,330,7): pine(x,644+x*.08,R(19,77)*(1-x/340),'091c34')
group(1125,756)
ell(0,5,122,5,'040d26',.7)
p('M-96 -9Q10 -3 97 -15L73 0Q5 7 -69 1Z','f96c38')
p('M-16 -9Q-14 -43 2 -40Q16 -40 18 -9Z','ffb132')
dot(1,-41,9,dark);line('M-37 -58L60 3',dark,3)
ell(-42,-61,11,5,dark);ell(59,3,12,4,dark)
end()
save()

begin('守灯人的满月','灯塔 月光 海浪 浪漫 珊瑚海','110f27 2b264a 744565 ee9581')
moon(1150,342,192,'ffd3a5')
for i in range(24):
    ell(R(925,1580),R(405,568),R(45,290),R(1,7),'d77579',R(.12,.46))
birds(995,386)
ridge(604,43,'563958',2);water(623,'99596b 422e55 161b3d','ffb691',1148)
p('M1600 556L1512 592L1353 594L1283 631L1254 674L1130 684L1070 736L829 814L653 900H1600Z',grad('362641 090e21'))
for i in range(120):
    x=R(791,1610);y=660+max(0,1335-x)*.43+R(-43,116)
    p(pts([(x,y),(x+21,y-22),(x+68,y-31),(x+29,y-15)]),'cf757c',R(.06,.29))
group(1372,600)
p('M-56 0L-31 -245H31L57 0Z',horiz('ffcc98 bc7579 553450 291c38'))
for y in [-185,-85]:
    w=56+y*.1;p(f'M{-w} {y}h{w*2}l4 40h{-w*2-8}Z',horiz('fd8353 b13343 4f203d 2d1c30'))
    rect(-21,y+10,10,19,dark)
rect(-44,-256,88,11,dark)
rect(-29,-315,58,59,'ffdc87')
p('M-46 -315L0 -349L46 -315Z',dark)
line('M0 -335V-366M-29 -314V-254M29 -314V-254M-13 -314V-254M13 -314V-254',dark,4)
line('M-42 -255V-279H42V-255',dark,3)
p('M0 -289L-590 -415V-313L0 -279Z',horiz('ffc885/0 ffc885/.2 fff7ab/.8'))
glow(-3,-291,101,'ffc76d');spark(-5,-290,10)
p('M36 2V-53H141V4Z','7f4962');p('M25 -53L77 -96H121L158 -53Z',dark)
for x in [62,95]:
    rect(x,-39,16,21,gold);glow(x,-30,30,gold,.5)
end()
save()

begin('圆顶上的星轨','天文台 星轨 山顶 夜曲 星晴','070d28 152853 454885 d6949b')
for i in range(195):
    r=R(65,630);a=R(-1.4,4.8); b=a+R(.13,1.35)
    line(f'M{1225+r*cos(a)} {190+r*sin(a)}A{r} {r} 0 0 1 {1225+r*cos(b)} {190+r*sin(b)}',pick(['8ac7ef','ddc7ef',white]),R(.35,1.65),R(.06,.38)*min(1,370/r))
spark(1225,190,6)
ridge(633,69,'444676',4);ridge(688,65,'2e355e',1);lamps(703,240)
ridge(767,65,'131e39',3)
p('M660 900Q1049 629 1220 669L1600 701V900Z',grad('252c48 0a1025'))
group(1234,660)
rect(-164,-137,328,149,horiz('8ca7c2 394e7a 182442 0f1e3b'))
for x in range(-142,158,36):
    rect(x,-114,16,53,'0c1630')
    rect(x+2,-111,12,45,pick([gold,'80c0e6','345079']))
    line(f'M{x} -90h16',dark,3)
p('M-178 -141A178 178 0 0 1 178 -141Z',horiz('bfd9e2 919ec4 4a6590 1b2f57 0f1c3d'))
for x in range(-162,163,27):
    line(f'M{x} -141Q{x*.91} -312 0 -319','0f1f44',1.4,.55)
p('M-129 -141Q-120 -293 0 -319Q-94 -294 -56 -141Z',dark)
line('M-173 -226H155M-175 -190H171','16223f',2,.7)
rect(-186,-153,372,15,dark)
group(-97,-221,-52)
rect(-35,-133,69,163,horiz('bddce1 7084a4 172443'))
for y in [-142,-114,-35]: rect(-42,y,84,14,dark)
end()
rect(-185,0,370,20,dark);glow(-115,-76,85,gold,.35)
end()
for x in list(range(65,899,27))+list(range(1490,1630,16)):pine(x,821,R(99,248))
ridge(788,31,'080e22')
save()

def crescent(x,y,r,a=-25):
    group(x,y,a,r/100); glow(0,0,214,'ffe6ad',.32)
    p('M-31 -95A100 100 0 1 0 100 0A85 85 0 1 1 -31 -95Z',grad('fffce9 ffd681'))
    end()
begin('屋脊等风来','猫 弯月 紫藤花 夜色 屋顶 浪漫花海','101532 262b61 67549d f4aa98')
crescent(1081,258,111,7)
glow(1219,700,683,'ff8b73',.58,283)
for j in range(3):
    y0=663+j*51
    for x in range(-50,1640,66):
        y=y0+R(-41,36);c=['594778','362c5a','1e1d40'][j]
        rect(x,y,71,230,c)
        p(f'M{x-11} {y}l45 -37l48 37Z',c)
        for b in range(3):
            rect(x+9+b*18,y+14,10,18,pick(['ffa973','ffc17e',c,c,c]))
p('M323 900L935 692L1382 656L1620 742V900Z','0b1029')
for i in range(14):
    x=947-54*i;y=683+18*i
    p(f'M{x} {y}l438 -31l226 87l-230 -77Z','585482')
line('M520 835L938 686L1386 650L1610 735','eaa0a2',5)
for x,y,k,a in [(1170,666,1,-1),(1300,653,.73,1)]:
    group(x,y,0,k)
    p('M-50 0Q-70 -31 -33 -100L-28 -123Q-62 -131 -46 -176L-47 -209L-16 -188Q-5 -194 16 -191L41 -213L42 -173Q53 -131 28 -119Q32 -89 45 -62Q71 -9 46 0Z','090e25')
    line('M-45 -15Q-110 -24 -95 40T-148 114','090e25',17)
    line('M-48 -207L-14 -187M-46 -168Q-57 -136 -32 -122Q-37 -90 -54 -62','ef9d96',3)
    end()
p('M1600 -6H1097Q1265 28 1360 41Q1500 68 1600 156Z',dark)
for x in range(1180,1650,29):
    length=R(87,330)*(x-1080)/510
    line(f'M{x} 0q-14 64 0 {length}',dark,1)
    for i in range(24):
        v=R(0,1);y=v*length
        group(x+R(-25,25)*(1-v),y,R(-53,51))
        ell(0,0,(1-v)*12+3,R(8,22),pick(['292044','473977','59458b','7a5ca9'] if v<.8 else ['ac7ecb','8665ae']),.89)
        end()
for i in range(46):
    group(R(857,1600),R(165,626),R(-80,80))
    ell(0,0,R(2,5),9,'d597d4',.72);end()
save()

def cloudbank(y,c,sun,rad=110):
    for _ in range(58):
        x=R(-94,1690);r=R(.41,1)*rad
        yy=y+R(-25,22)+sin(x/267)*36
        ell(x,yy,r*1.35,r*.89,sun,.52);ell(x,yy+4,r*1.35,r*.89,c)
        rect(x-r,yy+6,r*2,420,c)
begin('倒数之后的海岸','火箭 发射 太空 远航 梦想 超人不会飞','120f2c 252657 754572 c87479')
glow(1196,572,562,'ff793d',.59)
ridge(661,40,'442443',3)
rect(0,671,1600,230,'2d2442');lamps(665,104)
for x in [894,1039,1387]:
    for i in range(7):
        y=653-i*24
        line(f'M{x} {y}l23 -24h-23l23 24h-23v-24M{x+23} {y}v-24',dark,3)
    line(f'M{x+11} 486v-47',dark,3);spark(x+11,439,2,'ff7866')
group(1210,269,8)
p('M-28 79L-88 363L9 503L74 386L29 79Z',grad('ffffe4 ffe88e f59838 ff6b34/0'))
glow(0,263,164,'ffbb51',.92,394)
p('M-19 65L0 345L18 65Z','fffacc')
for i in range(156):ell(random.gauss(0,38),R(85,405),R(.27,1.3),R(1,9),gold,.74)
p('M-24 68V-70Q-22 -103 0 -142Q23 -107 24 -69V68Z',horiz('f7fff5 f8f5eb d3ab9a 665072'))
p('M-23 -79Q-13 -122 0 -142Q15 -111 23 -79Z','de473b')
for i in [-1,1]:
    p(f'M{i*21} 14l{i*28} 39v31l{-i*26} -15Z','d94c44')
rect(-24,36,48,11,'c94738');rect(-26,66,52,14,dark)
dot(0,-38,11,dark);dot(-2,-39,7,'64c7dc')
glow(0,90,92,'fff688')
end()
for j in range(3):
    for i in range(95):
        x=R(522,1718);y=659+70*j+R(-57,37)-132*exp(-((x-1165)/137)**2)
        r=R(18,92)
        dot(x,y,r+1,['ffac63','f48152','ab5163'][j])
        dot(x,y+3,r,['e97948','983951','441e43'][j])
glow(1150,554,305,'ffe36b',.91)
ridge(805,30,'171735',3);lamps(817,153)
ridge(864,33,dark)
save()

begin('土星的第二个夏天','星环 行星 旅人 沙漠 梦境 反方向的钟','0d0b29 2a1949 61366d e17b73')
group(1260,337,-23)
glow(0,0,500,'ff9976',.63)
def rings(front):
    for i in range(146):
        r=R(278,485)
        if 335<r<363 or 403<r<412:continue
        line(f'M{-r} 0A{r} {r*.186} 0 0 {int(not front)} {r} 0',pick([gold,'df8c88','ffd8b9','cf7191']),R(.4,3),R(.12,.74))
rings(False)
dot(0,0,236,grad('fff1b8 f4966a b74e68 622558 341849'))
clip('M-236 0A236 236 0 1 1 236 0A236 236 0 1 1 -236 0')
for i in range(130):
    y=R(-269,226)
    line(f'M-320 {y}Q-22 {y+R(55,64)} 324 {y}',pick([white,'b44450','4d224f']),R(.3,12),R(.02,.16))
dot(118,109,305,'33103c',.27)
end()
rings(True);end()
dot(944,147,25,grad('ffdeaa d37282 582658'))
ridge(647,73,'a54569',2)
for i,(c1,c2) in enumerate([('ee8062','8b375d'),('bd505a','451847'),('6d2450','1d1339')]):
    y=639+i*94
    p(f'M0 {y}Q313 {y-51} 798 {y+39}T1600 {y-60}V920H0Z',grad(c1+' '+c2))
    p(f'M0 {y}Q350 {y-43} 798 {y+39}T1600 {y-60}Q1503 {y+140} 999 {y+106}T0 {y+78}Z',c2,.64)
p('M570 900Q869 797 1153 708Q1330 683 1600 833V900Z',grad('612244 13102a'))
line('M741 841Q940 778 1153 708Q1330 683 1600 833','ff9561',3)
person(1208,702,1.04,'160e2c','f75f40')
for i in range(19):ell(1191-9*i,704+i**1.53,2+i*.24,1+i*.11,dark,.77)
save()

def grass(y,h=90):
    for i in range(740):
        x=R(0,1600);yy=y+R(0,128);l=R(9,h)
        p(f'M{x} {yy}q-1 {-l*.64} {l*.29} {-l}q{-l*.18} {l*.51} {-l*.29+5} {l}Z',pick(['0e1c2b','182e3b','1e4349','386060']),R(.18,.86))
begin('夏夜流星雨','流星 约会 夏天 草地 蝉鸣 星晴 轨迹','050b25 092049 204882 dd9477',1550)
for x,y,l in [(1080,294,348),(936,488,136),(1218,112,174),(1214,412,220),(845,248,76),(1294,312,370),(1408,436,169)]:
    meteor(x,y,l,-37)
ridge(649,43,'2e415d',4);ridge(692,56,'192e48',1)
lamps(690,142);ridge(759,62,'102535',2)
p('M0 803Q315 747 689 778Q1218 667 1600 690V910H0Z',grad('20454b 071323'))
p('M1420 736Q1547 614 1482 417Q1427 324 1285 283Q1430 312 1456 346Q1404 266 1393 194Q1424 291 1505 340Q1528 313 1576 163Q1571 286 1543 352Q1554 556 1600 588V701Z',dark)
for j in range(194):
    x=R(1310,1655); y=R(-65,245)+(x-1330)*.20
    r=R(15,89)
    dot(x,y,r,pick(['0c1930','0d2138','0a1429','132a3d']))
    for i in range(5):
        ell(x+R(-r,r),y+R(0,r),R(6,16),R(4,12),'0b182b')
p('M879 757L1195 709L1350 736L1107 789Z','9b4a50')
for x,y,k in [(1086,738,1.2),(1158,736,1)]:
    group(x,y,0,k)
    dot(0,-79,17,dark)
    p('M-29 -2Q-19 -69 -6 -66H9Q24 -66 27 -6L52 -1Q33 11 -44 5Z',dark)
    line('M-17 -49L-37 -7L-52 0',dark,9)
    end()
p('M1131 690Q1131 630 1165 643Q1181 647 1185 716Z',dark)
grass(832,53)
for i in range(95):
    x=R(0,1580);y=R(548,900);r=R(.5,2.7)
    glow(x,y,9*r,'edff6f',.53);dot(x,y,r,'fffca0')
save()

def horizon(c1,c2,c3,y=668):
    d=f'M-100 {y+349}Q790 {y-219} 1730 {y}V1150H-100Z'
    line(d,c1,61,.07);line(d,c1,25,.20);line(d,white,9,.83)
    clip(d)
    rect(-10,400,1640,650,grad(c1+' '+c2+' '+c3))
    for i in range(620):
        x=R(0,1600);yy=R(y-120,940);w=R(4,128)
        p(f'M{x} {yy}q{w*.4} {-w*.12} {w} {-w*.09}q{-w*.5} {R(4,23)} {-w} {w*.09}',pick([white,c1,c3]),R(.04,.29))
    end()
begin('漫步在地球背面','宇航员 太空 城市 地球 星球 梦想','030919 0b152a 122f57 2b79a5',1320)
glow(1508,514,436,'85e6fc');horizon('76f5ff','146db0','081d4c',611)
line('M1670 245C1291 -11 1613 827 1214 463','e5cbb2',9)
line('M1670 243C1291 -13 1613 825 1214 461','ffffff',3)
group(1177,368,29)
suit=horiz('818eab b9c4d1 fff3dc d7bdaf')
rect(-65,-72,166,207,horiz('71819f f0ddbf 8192ab'))
for d in ['M-38 61L-62 151L-134 212','M40 72L48 169L15 265','M-62 -25L-138 17L-212 -27','M61 -38L137 -55L156 -146']:
    line(d,'586b82',67);line(d,'f5e6d6',63)
for x,y,a in [(-103,186,54),(30,222,20),(-178,-5,-59),(148,-95,12)]:
    group(x,y,a)
    for i in range(6):rect(-31,-19+7*i,62,3,'acb0b4')
    rect(-32,-8,64,11,'eb6236')
    end()
for x,y,a in [(-146,225,45),(11,277,9)]:
    group(x,y,a);rect(-37,-21,74,48,'a4b2c4');rect(-49,9,88,23,'303d55');end()
for x,y in [(-223,-37),(161,-164)]:
    dot(x,y,26,suit)
    for k in range(4):line(f'M{x-18+k*11} {y}l-5 {-R(23,41)}','efe8dd',10)
rect(-76,-51,152,168,suit);rect(-61,90,130,15,'62768e')
rect(-62,-20,117,75,'586675');rect(-55,-14,101,61,'e0e4df')
for i in range(4):rect(-44+i*22,0,14,24,['35698a','ee7239','677479','334459'][i])
dot(-7,-105,90,suit)
ell(-21,-106,75,69,'26324b');ell(-21,-106,70,64,grad('251c2a 9e5333 f4b24f 703322'))
p('M-88 -100Q-42 -132 47 -135Q41 -165 -10 -169Q-81 -172 -88 -100','101627')
line('M-84 -99Q-49 -128 45 -130','ffdf85',4);spark(16,-129,7)
rect(61,-122,29,45,'c8d3d9')
end();save()

def galaxy(x,y,a):
    group(x,y,a)
    for i in range(97):
        x=R(-654,670);yy=R(-66,63)
        glow(x,yy,R(30,175),pick(['ffa981','a770ed','598bf9','ffbbdf']),R(.035,.18))
    for i in range(1720):
        x=R(-691,687);yy=random.gauss(sin(x/52)*12,39)
        dot(x,yy,R(.21,1.56),pick([white,'bdbefa','fec69f']),R(.15,.81))
    end()

begin('银河末班车','列车 银河 铁轨 星光 蒸汽火车 一路向北','090e2e 191c46 473677 a95f82')
galaxy(1246,286,-57)
ridge(646,86,'4b3768',1)
ridge(714,102,'241e48',5)
lamps(726);ridge(828,63,'141832',1)
group(0,786,-9)
for x in range(0,1701,198):
    p(f'M{x} 0h198v397h-21V127a78 78 0 0 0 -156 0v270h-21Z','080e23')
    line(f'M{x+19} 320V129a80 80 0 0 1 160 0V341','58304d',4)
rect(0,-12,1750,28,dark);rect(0,-16,1750,4,'de846d')
for x in range(-180,1190,189):
    rect(x,-121,180,94,grad('822e42 3f1736 190f26'))
    rect(x-4,-128,188,12,dark)
    for i in range(6):
        xx=x+9+28*i
        rect(xx,-105,19,46,grad('ffae55 fffcb5'));glow(xx+10,-80,44,'ffac3e',.53)
        line(f'M{xx} -85h20',dark,3)
    for dx in [22,45,138,159]:dot(x+dx,-26,12,dark)
rect(0,-42,1380,16,dark)
rect(1352,-115,167,68,grad('6f4951 232136 100f22'))
rect(1336,-151,82,103,'7c2835');rect(1328,-158,97,12,dark)
rect(1355,-133,40,48,gold);glow(1370,-114,68,'ff9d46',.63)
p('M1474 -105L1464 -161H1506L1499 -105Z',dark)
for x in [1357,1415,1474]:
    dot(x,-42,28,dark)
    ell(x,-42,23,23,'311939',1,'d05146',4)
    dot(x,-42,5,gold)
line('M1357 -42H1474','e39a70',6)
p('M1510 -90L1822 -180V-27L1510 -71Z',horiz('fff6b9 ffee9c/0'))
spark(1515,-84,7)
for i in range(137):
    v=R(0,1);x=1487-549*v;y=-172-207*v+R(-47,39)*v*2
    dot(x,y,R(7,21)+v*44,pick(['fba889','ffdcbe','e0ceea']),R(.078,.46)*(1-v*.96))
end()
save()

begin('河灯向着星河','祈愿 天灯 江南 拱桥 灯火 烟花易冷','160e29 341534 672641 e26352')
water(664,'993643 321433 190e28','ff9948',1118)
for i in range(43):
    x=i*39; y=R(588,635);rect(x,y,42,665-y,'1b1430')
    p(f'M{x-9} {y}q14 4 30 -18q14 22 32 18Z',dark)
    rect(x+11,y+11,12,16,pick([gold,'ad3c35',dark]))
p('M603 680Q1060 392 1600 610V724H1334Q1117 415 905 724H603Z',grad('442136 140e21'))
line('M604 658Q1060 371 1600 592','160d22',9)
line('M906 725Q1117 413 1334 725','ea7850',6)
for j in range(31):
    t=j/30;x=603+914*t+83*t*t;y=678-576*t+508*t*t
    line(f'M{x} {y}v-37',dark,7)
    dot(x,y-37,5,gold)
def lantern(x,y,k,a):
    group(x,y,a,k)
    glow(0,1,150,'ff7633',.52)
    p('M-31 42Q-59 -17 -45 -69Q0 -86 45 -69Q60 -27 31 42Q0 57 -31 42Z',grad('ed4226 ff792e ffc759 fff599'))
    p('M-17 -76Q-31 -13 -16 48L-30 43Q-56 -18 -44 -69Z','9b1d2d',.29)
    line('M23 -74Q35 -18 19 44','f56523',2,.48)
    ell(0,42,31,8,'c14421');ell(0,42,25,5,gold)
    p('M-7 43Q-9 37 1 21Q15 40 5 44Z',white)
    glow(0,32,66,'fff185',.85)
    end()
for i in range(76):
    x=R(849,1590);y=R(15,574)
    lantern(x,y,R(.024,.13),R(-22,22))
for xy in [(964,404,.49,-6),(1396,107,.49,14),(1182,237,1.36,-9),(1470,383,.91,12),(308,752,.29,-4),(844,833,.41,5)]:
    lantern(*xy)
p('M0 650L455 643Q599 672 749 622L777 692L884 712L816 733L0 693Z','150e26')
p('M0 693L808 737L552 738L0 707Z','301232')
for x in range(50,692,63):
    y=656+R(-11,12)
    for i in range(9):
        line(f'M{x} {y}q-4 -20 {R(-24,23)} {-R(10,48)}','150e26',3)
person(1110,514,.81);person(1157,511,.7)
save()

begin('收听光年以外','射电望远镜 宇宙 电波 沙漠 秘密讯号','0d112b 282448 5f395d ff9260')
galaxy(1290,138,34)
glow(1103,664,566,'ff8873',.6,179)
def mesa(x,y,k,c):
    group(x,y,0,k);p('M-174 0L-88 -39L-76 -61L-72 -142L-49 -147L-48 -165L31 -165L36 -158L55 -158L69 -68L90 -54L116 -31L196 0Z',c)
    p('M-72 -142L-50 -146L-58 -75L-93 -28L-69 -62ZM-48 -165H-19L-39 -158L-42 -71Z','ff9259',.51);end()
mesa(397,689,.59,'6f304a');mesa(82,693,.69,'763150');mesa(1528,701,1,'6a2748')
ridge(704,30,'552340');ridge(787,64,'261834',1)
def dish(x,y,k,a):
    group(x,y,0,k)
    p('M-98 0L-45 -194H46L97 0Z',horiz('b96354 48233e 140f26'))
    line('M-69 -14L-7 -154L45 -7M-49 -126L41 -95L-57 -67L76 -32H-68',dark,8)
    dot(0,-207,58,dark)
    group(0,-212,a)
    p('M-252 -122Q0 196 252 -122Q0 30 -252 -122',grad('96576c 251839 0d1028'))
    for i in range(-252,253,28):
        line(f'M{i} {-122+76*(1-(i/252)**2)}L0 38','df9281',1.8,.58)
    ell(0,-122,253,78,grad('e7a497 9f6475 573d67'),1,'ffcf98',4)
    for i in range(-231,240,33):
        line(f'M{i} {-122+78*(1-(i/252)**2)**.5}L0 -141L{i} {-122-78*(1-(i/252)**2)**.5}','4d3453',1.5)
    for r in range(40,253,43):ell(0,-122,r,r*.303,'none',.7,'593550',1.6)
    line('M-235 -100L0 -344L235 -100M0 -45V-344M-166 -179L0 -344L163 -179',dark,6)
    rect(-14,-365,28,54,dark);rect(-20,-354,40,18,'de5b4c')
    spark(0,-368,4,'ff9380')
    end();end()
dish(640,736,.29,-29);dish(797,746,.44,-29);dish(1300,790,1.09,-29)
ridge(795,30,dark);lamps(818,51)
save()

begin('日冕下的雪岭','日食 雪山 日冕 黎明 黑色幽默','030712 04102a 1e3151 ac6f54',963)
group(1224,303)
glow(0,0,422,'ffb678',.88);glow(0,0,282,'fffbd2',1)
for i in range(392):
    a=R(0,pi*2);r=R(151,222)+36*sin(a*3)+12*sin(a*7)
    line(pts([(135*cos(a),135*sin(a)),(r*cos(a),r*sin(a))]),white,R(.46,2.43),R(.03,.19))
for r in range(141,190,5):dot(0,0,r,'ffe89f',.087)
dot(0,0,148,white);dot(-1,2,145,'050b18')
spark(110,-97,17);glow(110,-97,137,'ffde90',.85)
end()
ridge(612,58,'574057',1)
for j,(x,y,w) in enumerate([(118,594,280),(572,590,290),(887,567,266),(1476,497,352),(1137,513,423),(590,719,420),(143,705,390),(1535,703,310)]):
    group(x,y,0,w/300)
    svg.append(f'<g transform="skewX({R(-21,21)})">')
    p('M-341 300L-172 114L-108 95L-72 47L-28 36L0 0L69 69L93 71L166 146L209 149L332 301V420H-341Z',grad('203151 0a112b'))
    p('M0 0L69 69L93 71L166 146L209 149L300 258L162 189L189 211L127 186L111 154L86 150L63 97L30 62L51 111L15 78L34 130L6 103L-22 156L-13 100L-44 119L-9 55L-26 68Z',grad('ffdead ff8862 7b4e65'))
    clip('M-341 300L-172 114L-108 95L-72 47L-28 36L0 0L69 69L93 71L166 146L209 149L332 301V420H-341Z')
    for i in range(44):
        u=R(17,232);v=R(.42,1.14)*u
        p(f'M{-u} {u}l{v*.45} {-v*.32}l{-v*.14} {v*.21}Z','6289a0',R(.09,.39))
    end();end();end()
ridge(822,98,'060e21',3)
for x in range(0,1625,11):pine(x,939,R(66,196),'060e21')
save()

begin('秋千离云三尺','秋千 月牙 梦 云彩 女孩 浪漫 甜甜的','100f2e 282156 52407a ee97a2')
crescent(1236,298,197,10)
glow(1168,581,434,'f497bd',.46)
for j in range(4):
    c=['d885a0','92588e','523e7e','25244e'][j]
    cloudbank(698+77*j,c,['ffccae','ef96a1','c877a6','815184'][j],121)
group(1197,516,8)
line('M-65 0V-659M65 0V-659','100f29',4)
rect(-84,-7,168,11,dark)
p('M-29 -31Q-42 0 -29 35L-49 97L-37 96L-15 46L12 93L28 91L9 8Z',dark)
p('M-24 -106Q-34 -90 -29 -56Q-68 -39 -75 -3Q12 19 108 -9Q62 -24 19 -64Q29 -95 13 -107Z',grad('ed6675 ad3156 5b1e49'))
line('M-19 -95L-56 -67L-65 -99M16 -96L57 -64L65 -119',dark,9)
dot(-10,-134,22,dark)
p('M-30 -142Q-31 -158 -9 -157Q19 -157 19 -122Q28 -92 74 -99Q25 -60 0 -93L-16 -81Z',dark)
line('M-29 -141Q-26 -163 -1 -156','ffa590',3)
end()
for i in range(26):spark(R(860,1560),R(445,831),R(1.6,4.1),gold,R(.44,.99))
save()

begin('追彗星的风车','彗星 风车 海岸 小镇 退后','03152b 103650 20697f f4aa78',1094)
group(929,327,-42)
for i in range(68):
    y=R(-87,86)
    p(f'M0 0Q168 {y*.38} 628 {y}L634 {y+R(3,15)}Q182 {y*.38+5} 0 9Z',horiz('fffac7 79d8ff 95abea/0'),R(.024,.15))
glow(88,0,278,'abffff',.46,52);spark(0,0,7);end()
ridge(607,50,'27576c');water(631,'386179 103954 09162f','f9a77a',635)
p('M1600 574Q1147 545 830 688L898 740L823 761L995 823L1061 900H1600Z',grad('214755 0c1d34 080f24'))
for i in range(95):
    x=R(916,1544); y=701-(x-950)*.14+R(-45,114)
    p(f'M{x} {y}l25 -22l-8 53l-16 38Z','57727c',R(.05,.17))
group(1273,627)
p('M-110 0L-66 -253H66L110 0Z',horiz('ffe0a1 e69868 753d49 42273b'))
p('M-95 -251Q-69 -342 0 -349Q68 -345 94 -251Z',grad('db6345 501f31'))
for y in [-196,-118,-53]:
    rect(-29,y,25,42,dark);rect(-27,y+2,20,35,gold);glow(-15,y+19,44,'ffb22a')
for a in range(0,360,90):
    group(-7,-265,a+26)
    line('M0 0V-222',dark,8);rect(0,-211,54,157,'ffcb89',.85)
    for i in range(10):line(f'M0 {-215+18*i}h56',dark,3)
    line('M53 -215V-51M26 -215V-51',dark,3)
    end()
dot(-7,-265,18,dark);dot(-7,-265,7,gold);end()
p('M1600 594Q1196 559 876 698Q1312 668 1600 823Z','143836')
for i in range(194):
    x=R(967,1600); y=R(636,707)+(x-1236)*.02
    dot(x,y,R(.66,3.1),pick(['ec8358',gold,'f3c7ae']))
save()

begin('鲸鱼游进了银河','鲸鱼 海洋 星海 浪漫 童话 美人鱼','030b26 0a224b 164a71 4092a0',1751)
galaxy(1250,231,-35)
glow(1150,389,515,'58caee',.34)
group(1154,332,-17,.97)
whale='M-339 -18Q-322 -108 -163 -110Q-23 -115 124 -37Q249 26 314 -15Q323 -82 421 -107Q411 -31 347 2Q410 1 435 73Q350 83 309 17Q239 61 135 54Q-3 50 -125 102Q-193 124 -281 71Q-334 43 -339 -18Z'
p(whale,grad('75dfe8 205798 143377 132c5a'),1,'76ecff',2)
clip(whale)
p('M-342 -14Q-265 66 -141 32T151 53L-83 161L-351 108Z',grad('c1ffe9 6bc8dc 25517d'))
for i in range(13):
    y=20+i*8
    line(f'M-341 -16Q-254 {y+29} -128 {y}T135 26','224875',1.45,.6)
for i in range(385):
    x=R(-345,425);y=R(-116,46)
    dot(x,y,R(.3,2.3),'affff9',R(.2,.95))
end()
p('M-79 16Q-29 156 133 168Q56 98 26 46Q2 20 -34 13',grad('134487 206c9f aafcff'))
line('M-80 17Q-29 158 133 168','84cdf0',2)
dot(-223,-2,8,dark);dot(-225,-4,3,white);end()
for i in range(117):
    x=R(915,1498);y=R(455,717)
    line(f'M{x} {y}l-2 {R(2,20)}','91eaea',1,R(.14,.63))
water(696,'207993 074265 06102a','69ffee')
for i in range(54):
    x=R(0,1600);y=R(714,918)
    line(f'M{x} {y}q33 -21 68 -3t65 0','67e9f1',R(1,3),R(.12,.53))
p('M1014 777L1154 776L1123 795H1041Z',dark)
line('M1084 777V653',dark,4)
p('M1080 657L1021 764H1080ZM1090 670Q1144 713 1141 756L1090 757Z',grad('fff8bf f69a6b'))
save()

begin('楼顶有颗北极星','望远镜 天台 城市 约会 说好的幸福呢','080d27 162443 453767 d77878',1231)
spark(1186,138,9)
const=[(920,306),(956,254),(1016,285),(1117,225),(1186,138),(1300,159),(1332,88)]
line(pts(const),'fff1b6',1.6,.51)
for x,y in const:spark(x,y,R(2.4,4.8))
glow(856,657,768,'ef7572',.35,176)
for j in range(3):
    for x in range(-35,1610,63):
        y=R(564+j*69,708+j*67)-max(0,x-820)*R(.01,.27)
        c=['4a385e','292450','15162d'][j]
        rect(x,y,65,495,c);rect(x+8,y-18,35,18,c)
        if R(0,1)<.31:
            rect(x+21,y-61,3,54,c);dot(x+22,y-62,2,'ff6646')
        for v in range(int(y+9),840,16):
            for u in range(x+5,x+54,14):
                if R(0,1)<.31:rect(u,v,8,7,pick(['ffeeaf','ffad72','67afd2']),R(.47,.92))
rect(0,811,1650,89,grad('291830 070b1c'))
line('M0 810H1600','bd7a73',7)
for x in range(0,1610,108):rect(x,680,8,140,dark)
rect(0,670,1600,17,dark)
group(1203,488)
for x in [-123,16,138]:
    line(f'M0 0L{x} 319',dark,19);line(f'M-6 0L{x-6} 319','ad7060',3)
group(0,-38,33)
rect(-234,-39,309,77,grad('f7dd9d a36838 462d38 20162b'))
rect(63,-19,93,38,dark)
for x in [-239,-195,-47,49]:rect(x,-45,19,90,dark)
rect(126,-24,19,47,gold)
rect(-92,-68,102,16,'9d784c')
end()
dot(0,0,27,'37253a');dot(0,0,14,'d29359')
end()
person(1449,810,3.55,dark,'d55146')
save()

begin('时间的涟漪','黑洞 时空 平行宇宙 梦境 穿越 时光机','070b1c 18132f 442148 bc6055',1154)
group(1215,321,-13)
glow(0,0,459,'ff9456',.77)
dot(0,0,174,'ffb451')
for i in range(178):
    r=R(143,215)
    ell(0,0,r,r*.95,'none',R(.05,.47),pick([gold,white,'e44338']),R(.5,3))
dot(0,0,148,'070818')
for i in range(225):
    r=R(118,595);b=R(7,29)*r/266
    line(f'M{-r} 0A{r} {b} 0 0 0 {r} 0',pick(['ffb575','ef703f','fffbc9']),R(.3,3),R(.16,.87)*(1-r/632))
p('M-520 0Q-238 -1 -139 8Q0 19 138 7L543 0Q220 7 0 23Q-240 6 -520 0Z','fffad0')
glow(-157,3,122,'ffd792',.96,66)
end()
ridge(649,54,'49203e',4)
for x,y,w in [(995,544,89),(1399,480,118),(1527,289,192),(96,598,142),(223,643,81)]:
    p(pts([(x-w,698),(x-w*.44,y+96),(x-6,y+31),(x,y),(x+w*.26,y+86),(x+w,710)]),'1a122c')
    p(pts([(x,y),(x+4,y+109),(x-w*.52,y+182),(x-6,y+36)]),'c85948')
water(687,'80304b 341433 0e1026','ff9a58')
p('M0 690L344 718L0 786ZM1600 661L1279 725L1471 746L1069 818L1011 900H1600Z',dark)
person(1328,803,1.24,'ffbb76','d04342')
save()

begin('寄往蓝星的信','卫星 飞行 月球 地球 星空 旅行 回到过去','020716 060f21 0a1a32 203d60',1638)
glow(1424,159,249,'318de8',.62)
dot(1424,159,121,grad('b7eafc 458fce 154080'))
clip('M1303 159a121 121 0 1 1 242 0a121 121 0 1 1 -242 0')
for i in range(152):
    x=R(1301,1547);y=R(33,288)
    p(f'M{x} {y}q23 -13 49 -9q-16 10 -49 9',pick([white,'70b19d']),R(.26,.7))
dot(1460,180,127,'060e24',.96)
end()
horizon('cbc7c3','827e8b','333146',721)
clip('M-100 1070Q790 502 1730 721V1150H-100Z')
for i in range(84):
    x=R(-10,1660); y=R(713,939)+max(0,686-x)*.29; r=R(4,89)
    ell(x,y,r,r*.16,'302f43',.56)
    ell(x-2,y+3,r*.89,r*.14,grad('343249 9b9aaa'),.72)
    line(f'M{x-r} {y}q{r*.72} {r*.32} {r*2} 0','e9dcc4',1.5,.59)
end()
group(1084,467,-12,.925)
rect(-377,-11,754,22,'c2c2bf')
for x in [-399,126]:
    rect(x,-75,273,150,grad('2260a8 164586 0f285b'))
    for i in range(14):rect(x+21*i,-75,2,150,'8cbbe6')
    for i in range(7):rect(x,-75+25*i,274,2,'b1c8df')
    for i in range(4):rect(x+91*i,-78,5,157,'e9c988')
rect(-81,-85,162,175,horiz('f5da6b d69436 7c4c28 ffc757'))
for i in range(48):
    x=R(-79,48);y=R(-79,65)
    p(f'M{x} {y}l29 14l-17 -31Z',pick(['ffe787','723514']),R(.12,.55))
rect(-83,68,166,22,'a3a7ac');rect(-62,90,124,33,'424757')
group(0,-85,36)
p('M-99 -56Q0 72 99 -56Z',grad('ede5d8 898491 4d5473'))
ell(0,-56,99,29,grad('8c8ca4 fffadc'))
line('M-85 -52L0 -146L86 -52M0 -28V-146','858196',4)
dot(0,-146,10,gold);spark(0,-146,4)
end();end();save()

assert len(index)==len(set(i['title'] for i in index))==18
(out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
