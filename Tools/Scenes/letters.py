"""Small keepsakes. Original still-life illustrations for the calendar."""
import random as R,math as M,json
from pathlib import Path
out=Path("build/art/letters")
out.mkdir(exist_ok=True,parents=True)
I=[]
pi=M.pi
r=R.uniform
pick=R.choice
def n(x):return ('%.2f'%x).rstrip('0').rstrip('.')
def col(c):return 'none' if not c else 'url(#'+c[1:]+')' if c.startswith('@') else '#'+c
def grad(colors,angle=90,rad=False):
    i='g'+str(len(D))
    if rad: tag='radialGradient'; ax='cx="50%" cy="50%" r="50%"'
    else:
        a=M.radians(angle);x=M.cos(a);y=M.sin(a);tag='linearGradient';ax=f'x1="{(1-x)/2}" y1="{(1-y)/2}" x2="{(1+x)/2}" y2="{(1+y)/2}"'
    s=f'<{tag} id="{i}" {ax}>'
    T=colors.split()
    for j,c in enumerate(T):
        v,_,a=c.partition('/')
        s+=f'<stop offset="{j/(len(T)-1)}" stop-color="#{v}" stop-opacity="{a or 1}"/>'
    D.append(s+f'</{tag}>')
    return '@'+i
def start(x=0,y=0,a=0,s=1,h=None,op=1):
    B.append(f'<g transform="translate({n(x)} {n(y)}) rotate({n(a)}) scale({n(s)} {n(h if h!=None else s)})" opacity="{op}">')
def end():B.append('</g>')
def shape(t,f,o=1,k='',w=1):
    B.append(f'<{t} fill="{col(f)}" opacity="{n(o)}"'+(f' stroke="{col(k)}" stroke-width="{n(w)}"' if k else '')+'/>')
def e(x,y,a,b,c,o=1,k='',w=1):shape(f'ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(a)}" ry="{n(b)}"',c,o,k,w)
def dot(x,y,a,c,o=1,k='',w=1):e(x,y,a,a,c,o,k,w)
def box(x,y,a,b,c,t=0,o=1,k='',w=1):shape(f'rect x="{n(x)}" y="{n(y)}" width="{n(a)}" height="{n(b)}" rx="{n(t)}"',c,o,k,w)
def p(d,c,o=1,k='',w=1): shape(f'path d="{d}"',c,o,k,w)
def l(d,c,w=2,o=1):p(d,'',o,c,w)
def line(x,y,X,Y,c,w=2,o=1):l('M%s %sL%s %s'%(n(x),n(y),n(X),n(Y)),c,w,o)
def shade(x,y,a,b,o=.58):e(x,y,a,b,shadow,o)
def glow(x,y,a,b,o=.6):e(x,y,a,b,halo,o)
def begin(title,tags,colors,angle=82,dark=False):
    global B,D,shadow,halo,gold,silver,linen,rose,ink,night
    B=[];D=[];night=dark
    R.seed(713+len(I))
    I.append(dict(title=title,tags=tags,tone='dark' if dark else 'light'))
    shadow=grad('2f132d 442031/.59 542338/0',rad=True)
    halo=grad('fffdd6 fff7ba/.6 ffe497/0',rad=True)
    gold=grad('8f4c2b fad58a fff7bc c27842 783c2a e7ac60 fff5c5',17)
    silver=grad('584f55 b1b8b6 ffffe9 949598 454451 fdf6e5 8d8585',14)
    linen=grad('fffff2 fff3d6 e7bb99',65)
    rose=grad('ffbaa3 e44f59 a82246 641e3e',60)
    ink=grad('615762 2d2a39 161828 373243',43)
    box(0,0,1600,900,grad(colors,angle))
def finish():
    # Pigment flecks over the whole plate
    for j in range(1850):
        e(r(0,1600),r(0,900),r(.3,2.1),r(.3,1.8),pick(['fffadd','6d4246']),r(.025,.105))
    (out/('%02d.svg'%(len(I)-1))).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round"><defs>'+''.join(D)+'</defs>'+''.join(B)+'</svg>')
def air(c='fffbee',amount=100):
    for i in range(amount):
        x,y=r(0,1650),r(0,910);s=r(2,32)
        if x<845 and y<560:s*=.27
        dot(x,y,s,c,r(.04,.21))
        if i%3==0:glow(x,y,s*1.8,s*1.8,.25)
def table(y,colors='facb95 d8916f a45955',wood=True):
    box(0,y,1600,925-y,grad(colors))
    for i in range(240 if wood else 60):
        x,h=r(-200,1570),r(y,910)
        e(x,h,r(8,230),r(.3,2),pick(['fff8e3','873c44']),r(.05,.23))
    if wood:
        for a in [.2,.52,.95]:
            t=y+(900-y)*a
            line(0,t,1600,t,'702c35',2,.26);line(0,t+3,1600,t+3,'fff3ce',2,.46)
def city(y,dusk=False):
    colors=['664a62','352e48'] if dusk else ['dca5a1','b27f88']
    for j in range(2):
        x=-10
        while x<1600:
            a=r(26,90);h=r(34,140)*(1.35 if x>840 else .74)
            t=y+66*j-h; c=colors[j]
            box(x,t,a,h+65,c,0,.71)
            if R.random()<.5:box(x+8,t-r(8,22),9,28,c,0,.68)
            for q in range(0,int(h)-9,18):
                for v in range(9,int(a)-5,15):
                    if R.random()>.6:box(x+v,t+q+8,6,9,pick(['ffd593','fff5c8','fca581']),1,r(.24,.97))
            x+=a
def sea(y):
    box(0,y,1600,920-y,grad('94c6c2 588d9e 345572'))
    for i in range(380):
        x,t=r(0,1600),r(y,895)
        e(x,t,r(3,68),r(.45,2.4),pick(['d8fff5','f7e4aa','487695']),r(.08,.7))
    for j in range(2 if len(I)==2 else 0):
        x=200+470*j; t=y+73-30*j
        p(f'M{x} {t}h62l-9 8h-41Z','704858')
        p(f'M{x+33} {t-5}v-68l-28 68Z M{x+37} {t-5}v-56l19 56Z','fff7da')
def flower(x,y,s,a=0,colors=('fff9ec','ffe9cd'),petals=10):
    start(x,y,a,s)
    for i in range(petals):
        start(a=i*360/petals+r(-4,4))
        e(0,-15,6,r(11,15),pick(colors));line(0,-5,0,-18,'d08067',.9,.35);end()
    dot(0,0,8,'d98342')
    for i in range(13):dot(r(-5,5),r(-5,5),1.6,pick(['ffdc65','fff3a3','cc663b']))
    end()
def sprig(x,y,a,s,c='597768',pale='a2b382',lav=False):
    start(x,y,a,s)
    l('M0 0Q-22 -130 16 -317',c,3)
    for i in range(15):
        t=i/15; b=-1 if i%2 else 1
        start(-7+20*t*t,-57-i*17,b*r(30,65),1-t*.35)
        if lav and i>=6:
            for j in range(6):e(r(-8,8),r(-33,0),5,9,pick(['795488','a57eab','c598c9','e4b4d3']))
        else:
            p('M0 0Q-35 -42 0 -82Q26 -43 0 0',pick([pale,c]))
            p('M0 0Q-35 -42 0 -82Q-7 -44 0 0','fff7c6',.3);l('M0 0Q-4 -25 0 -72',pale,1)
        end()
    end()
def shine(x,y,s):
    start(x,y,0,s)
    p('M0 -28Q2 -3 19 0Q2 3 0 28Q-2 3 -19 0Q-2 -3 0 -28','fffee6');end()
def fold(colors):
    for i in range(7):
        start(1620,r(595,1050),r(-12,4),r(.8,1.35),r(.46,1.22))
        p('M0 0C-378 -167 -883 183 -1825 0Q-1024 268 -508 86 0 0',grad(colors),.36)
        end()
# 00
begin('蜡封里的夏末','情书 手写的从前 薰衣草 钢笔','fff7e0 fce4c7 e4a587',43)
fold('ae5f61/0 b87068 fff3c3/0')
air();sprig(1522,792,10,1.65,lav=True);sprig(1490,816,-12,1.9,lav=True)
start(1155,514,-13)
shade(24,100,435,295)
box(-240,-262,480,345,'f9e1b8',4);box(-233,-254,466,330,'fffce3',3)
for j in range(10):line(-201,-202+j*24,198,-202+j*24,'bf8170',1,.32)
box(-306,-145,612,365,linen,7)
p('M-305 -145L-2 138 305 -145V218H-305Z','edba99')
p('M-305 218L-18 -28Q0 -43 18 -28L305 218Z',grad('f1c099 ffeccc'))
p('M-305 -145L-26 124Q-2 146 25 124L305 -145Z','9e514b',.45)
p('M-305 -145L-25 100Q0 120 25 100L305 -145Z',linen,1,'fff8cf',3)
shade(10,91,93,74)
for j in range(13):dot(35*M.cos(j*.48),76+36*M.sin(j*.48),r(18,25),'ab3441')
dot(0,76,50,rose,1,'ef7568',4); dot(0,76,38,'af303a',1,'872837',4)
p('M0 100C-59 56 -12 45 0 67C12 45 59 56 0 100','f88668')
end()
start(625,866,49)
shade(7,-160,41,223,.4)
box(-16,-357,32,321,grad('403040 71606d 302333 191529',0),14)
for y in [-337,-195,-184,-62]:box(-17,y,34,6,gold)
p('M-12 -357L-17 -390L0 -430L17 -390L12 -357Z',gold)
line(0,-390,0,-430,'784436',2);dot(0,-390,3,'4e3034')
box(-6,-172,6,114,gold,3);end()
for j in range(27):e(r(760,1530),r(789,902),r(3,10),4,pick(['94698b','c794aa']))
finish()
# 01
begin('取景框里的海','相机 阳光宅男 夏天 海边','fffae7 cce8e7 90cace',-24)
glow(1305,283,389,387);dot(1305,283,90,'fffee5',.88);air();sea(565);table(731)
l('M1501 576C1776 832 1180 892 815 790S219 784 312 942','5e3d3c',31)
l('M1501 576C1776 832 1180 892 815 790S219 784 312 942','a86846',21)
shade(1172,760,433,78,.79)
start(1180,563,-3)
box(-306,-134,612,303,ink,35)
for x in [-259,186]:
    box(x,-177,89,58,silver,10)
    for i in range(12):line(x+i*7,-171,x+i*7,-137,'4f4345',2,.67)
box(-153,-154,58,22,'514750',5)
p('M-302 -44V-107Q-302 -141 -270 -141H-117L-69 -214H62L118 -141H274Q302 -141 302 -107V-44Z',silver)
box(-63,-197,126,45,ink,7);box(-54,-192,95,34,'506067',5)
box(-266,-117,107,54,'443d47',9); box(-258,-111,92,39,grad('8d9fa3 292137 34405a',30),8)
box(-295,125,591,45,silver,14)
for x in list(range(-282,-155,8))+list(range(160,282,8)):
    for y in range(-35,122,8):dot(x,y,2,'bb9e89',.3)
for x in [-245,219]:
    dot(x,-15,18,silver);dot(x,-15,10,ink)
for a,c in [(168,ink),(158,silver),(150,ink),(127,silver),(120,ink),(95,'171625'),(86,grad('152136 455274 2d2646 7cafaf',50)),(63,ink),(51,grad('1b142a 19536a 5c4e68'))]:
    dot(0,39,a,c)
for j in range(95):
    a=2*pi*j/95
    line(139*M.cos(a),39+139*M.sin(a),148*M.cos(a),39+148*M.sin(a),'c5b9a7',2,.54)
dot(-37,2,26,'e4ffff',.45);dot(34,61,12,'fffcc8',.5);shine(-42,-7,.75)
end();finish()
# 02
begin('晾在窗前的旧时光','黑白相片 夜景 回到过去','19192e 382840 654053 a35b59',68,True)
city(740,True);table(807,'b57553 673342 2a2035');air('ffc788',157)
for i in range(27):
    x,y=r(0,1620),r(630,900);glow(x,y,58,56,.36);dot(x,y,r(2,8),'ffe5ac')
l('M849 280Q1220 312 1620 188','ca9364',4)
box(841,0,23,809,'29182e')
dot(854,279,9,gold)
for x,y,a,z in [(972,287,12,.83),(1226,271,-7,1.1),(1479,226,9,.98)]:
    start(x,y,a,z)
    shade(25,175,186,226)
    box(-119,0,238,311,linen,2)
    box(-103,17,206,238,grad('76737c cbc3bd f4eadd 777075',65))
    dot(35,78,29,'fdf5de')
    if x==972:
        for j in range(14):
            h=r(40,128)
            box(-102+j*14,255-h,16,h,'54505a')
            for m in range(int(h/13)-1):box(-99+j*14,262-h+m*12,5,5,'d8cdbd')
    if x==1226:
        p('M-103 145Q-12 172 103 138V255H-103Z','7e7d84')
        for j in range(52):e(r(-75,75),r(167,251),r(5,27),1.4,'eee4d3',.67)
        p('M-80 191H25L11 201H-69Z M-23 187V69L-75 187Z M-18 186V87L19 186Z','fdf3db')
    if x==1479:
        p('M-103 155L-17 64L103 188V255H-103Z','827e80')
        p('M-103 220L47 102L103 158V255H-103Z','494656')
        for j in range(25):
            xx=r(-85,85)
            p(f'M{xx-14} 254l14 -{int(r(36,104))}L{xx+14} 254Z','33313d')
    box(-10,-37,21,78,grad('ae6b45 ffe0a1 b46b45',0),4);dot(1,0,7,silver);end()
finish()
# 03
begin('还没打完的情诗','打字机 书桌 阳光 说好不哭','fff6d8 e6e7c9 b6c6af',33)
for j in range(4):
    p(f'M{750+230*j} 0h106l-750 800H{230*j}Z','fffadc',.39)
air();table(617)
sprig(1575,650,-7,2.16);sprig(1495,620,18,1.3)
for j,c in enumerate(['525260','aa4b44','347777']):
    start(336,845-62*j,-1+j,1-.07*j)
    box(-236,-62,488,64,c,8);box(-225,-53,461,46,linen,6)
    for h in range(9):line(-209,-51+4*h,233,-51+4*h,'bd997d',1,.5)
    end()
shade(1151,785,473,89,.86)
start(1158,461)
box(-322,-82,639,167,ink,8)
box(-230,-314,457,293,linen,3)
box(-353,-60,710,23,silver,8)
box(-371,-77,40,54,ink,6);box(333,-77,40,54,ink,6)
mint=grad('acf0ca 63baa6 32837e 245861')
box(-306,-25,612,214,mint,22)
p('M-269 -25H269Q233 45 91 75H-91Q-221 40 -269 -25',ink)
for j in range(51):
    xx=-249+10*j;line(xx,-18,xx*.33,59,'dec3a1',2,.74)
box(-28,-59,56,92,silver,7)
p('M-305 89H305L368 279V327Q367 345 350 345H-350Q-368 345 -368 326V279Z',mint)
p('M-250 109H250L312 287H-312Z',ink)
for j in range(4):
    for m in range(12+j):
        x=(m-(11+j)/2)*39;y=130+38*j
        e(x,y+5,17,15,'141c2a');e(x,y,17,15,silver);e(x,y,13,11,ink)
        e(x-5,y-6,6,2,'fffacf',.42)
box(-154,273,308,23,'252433',10)
line(-324,305,324,305,'e9ebc3',4);end();finish()
# 04
begin('等你打来','红电话 黄昏 说好的幸福呢','352338 542b45 9c3d4f f5916e',85,True)
glow(1304,457,659,637,.8);dot(1304,457,117,'ffdda3')
city(713,True);air('ffcd98',68);table(685,'d3896a 873846 431d38')
for x in [870,1533]:
    box(x,0,32,692,'452132')
    box(x+25,0,6,692,'d07c60')
shade(1163,780,460,95,.9)
for i in range(68):
    t=i/67
    e(899-583*t+25*M.sin(t*13),443+348*(1-(1-t)**5)+60*M.sin(9*t*t),23,18,'',1,'412031',9)
    e(899-583*t+25*M.sin(t*13),443+348*(1-(1-t)**5)+60*M.sin(9*t*t)-3,23,18,'',.6,'a75a4b',2)
start(1186,556)
box(-275,180,550,58,ink,19)
p('M-150 -130H150C154 -45 277 4 287 166Q300 221 257 226H-257Q-299 212 -287 166C-268 24 -161 -54 -150 -130Z',rose,1,'fa8863',3)
box(-162,-160,39,79,rose,10);box(123,-160,40,79,rose,10)
p('M-324 -113Q-340 -262 -67 -258H61Q309 -253 325 -119L204 -71L139 -156Q0 -188 -143 -156L-207 -66Z',rose)
l('M-290 -201Q-89 -285 201 -227','ffd6a4',9,.57)
for x,a in [(-250,26),(250,-26)]:
    start(x,-109,a)
    box(-85,-43,170,89,rose,33);box(-88,22,176,35,rose,15);end()
start(0,65,0,1,.81)
for t,c in [(159,'802039'),(149,gold),(138,rose),(84,gold),(69,ink),(60,linen)]:dot(0,0,t,c)
for j in range(10):
    a=(j*32+13)*pi/180
    dot(112*M.cos(a),112*M.sin(a),20,'682338',1,'ffc28a',3)
    dot(111*M.cos(a),111*M.sin(a),13,ink)
end();end();finish()
# 05
begin('初雪那班车','围巾 车站 雪地 枫','eef6fb c7d9e1 f7d9c3',64)
glow(1179,356,477,479,.97)
for j in range(46):
    x=r(0,1620);y=r(602,740);s=r(.67,1.84) if x>833 else r(.46,.82)
    start(x,y,0,s)
    for t in range(5):
        b=21+t*12
        p(f'M{-b} {-140+31*t}L0 {-245+32*t}L{b} {-140+31*t}Q0 {-104+31*t} {-b} {-140+31*t}',pick(['859fae','9eb6be','7391a2']),.62)
        p(f'M{-b} {-140+31*t}L0 {-245+32*t}L{b} {-140+31*t}L0 {-165+31*t}Z','fffbf0',.8)
    end()
p('M0 610Q799 712 1600 541V900H0Z',grad('fffaf3 dceaf0 adc8da'))
shade(1140,871,643,42,.34)
for x in [813,1497]:
    box(x,447,37,423,ink,10)
    box(x-31,859,99,27,ink,9)
for y in [455,540,625,747]:
    box(674,y,976,71,grad('b77857 835052 593742'),9)
    box(670,y-11,978,24,'fff9ee',12)
    for x in [811,1500]:dot(x,y+34,6,silver)
p('M700 689H1600V755H657Z','fff7eb')
start(1184,429,5)
scarf='M-91 -16C-27 -23 62 -22 76 16Q130 126 43 302L-76 312Q-15 148 -81 20Z'
p(scarf,grad('f68151 961e3d ca383e 721432',18))
for j in range(19):line(-77+j*6,307,-88+j*6,345+r(0,23),'b22f3f',4)
for y in [252,263,278]:line(-47,y,57,y-4,'fdbb76',5)
p('M-80 0C-146 80 -74 148 -290 179C-419 199 -425 292 -608 286Q-400 374 -278 302C-12 192 19 115 4 0Z',grad('8d1e39 d13d3a f26846 b82942',12))
l('M-80 7Q-94 158 -266 188T-600 288','ffe383',4,.55)
for j in range(14):line(-546,284+j*2,-644+r(-22,14),260+j*5,'d74b42',4)
end()
for i in range(286):dot(r(0,1600),r(0,900),r(.6,5),'ffffff',r(.49,1))
finish()
# 06
begin('一针一线的冬天','黑色毛衣 毛线 冬日','fff3d9 f4d2ae b47a6f',46)
air();fold('fffce6/0 ffefbc b55e58/0')
wool=grad('5c5762 423448 282434 181827',32)
def knit(w,h,cols):
    for j in range(cols):
        start(j*w/cols-w/2+19,2)
        for i in range(0,h-17,19):
            l(f'M-11 {i}q3 12 11 17q9 -5 11 -17','0c1023',6,.49)
            l(f'M-9 {i}q2 9 9 14q6 -5 9 -14','938591',4,.43)
        end()
def ball(x,y,a,c,h):
    start(x,y,0,a);shade(5,84,145,49);dot(0,0,104,grad(c,rad=True))
    for j in range(3):
        start(a=j*120)
        for t in range(-88,-12,7):
            h2=(103**2-t*t)**.5
            l(f'M{-h2} {t}Q-1 {t+64} {h2} {t}',h,3,.53)
        end()
    end()
start(1162,486,-11)
shade(24,107,489,468,.82)
box(-310,-229,620,539,wool,51)
for j in range(-3,4):
    start(j*82,-192)
    for q in range(0,414,46):
        for a,c in [(-19,'272134'),(10,'726473')]:
            l(f'M{a} {q}q36 19 0 46','171528',25,.6)
            l(f'M{a} {q}q36 19 0 46',c,19,.87)
            l(f'M{a} {q}q34 19 0 44','a89ba7',2,.53)
    end()
box(-299,216,598,79,wool,21)
for a in range(-282,287,13):line(a,224,a,287,'878194',6,.36)
e(0,-186,168,108,wool);e(0,-192,130,81,'211b2b')
for j in range(68):
    a=j*pi/34
    line(131*M.cos(a),-190+82*M.sin(a),169*M.cos(a),-183+108*M.sin(a),'888192',6,.69)
start(-90,-22,27)
box(-215,-66,507,145,wool,39)
start(25,-57);knit(449,124,15);end()
box(206,-63,106,132,wool,11)
for j in range(-52,60,12):line(216,j,306,j,'7f747f',5,.54)
end();end()
l('M-21 811C259 979 227 609 469 753C767 936 460 959 388 868C327 788 607 824 729 721','c25b46',8)
for x,a in [(477,16),(560,8)]:
    start(x,550,-a);box(-6,0,12,204,gold,5);dot(0,0,16,gold);end()
ball(681,728,1.35,'fcad77 e76e57 922e3f','ffe4a7');ball(483,811,.85,'fff4d5 e8bc91 a37164','fff4d3');finish()
# 07
begin('藏在发梢的雏菊','发夹 珍珠 长发 花海','fff5eb f6d6d0 b27778',43)
air('fff5d2',120)
hair='M1140 -15C899 260 1113 421 760 608C455 799 171 560 -120 788L-20 921H1660V-15Z'
p(hair,grad('734646 351e30 613633 412330 9b594c 4c2330',14))
for j in range(225):
    t=j/225
    d=f'M{1145+630*t} -15 C{910+602*t} {260+105*t} {1116+502*t} {423+249*t} {760+700*t} {608+265*t} C{455+502*t} {799+229*t} {171+65*t} {560+350*t} -129 {793+301*t}'
    l(d,pick(['d18566','f9be85','341826','231527']),r(.5,4.5),r(.14,.46))
start(1203,463,37)
shade(21,26,375,148,.84)
box(-273,-40,546,90,gold,44);box(-255,-26,510,58,'593432',27)
line(-224,5,225,5,gold,12)
pearl=grad('fffdee fff8f0 f3d9cf c6978d',rad=True)
for j in range(11):
    x=-247+49*j
    dot(x,0,23,pearl);dot(x-7,-8,6,'fffef9')
for x,y,s in [(-123,-15,2.25),(6,-1,3.81),(115,15,2.07)]:
    shade(x,y+8,s*41,s*36);flower(x,y,s,r(0,24),('fff1d7','fffff5','fae3c0'),11)
    dot(x,y,s*6,gold);shine(x-9,y-7,.74)
end()
for j in range(13):
    start(r(343,1530),r(706,988),r(-110,110),r(.6,1.4))
    e(0,0,10,29,linen,.94);end()
finish()
# 08
begin('风把告白带到楼顶','气球 告白气球 屋顶 晴天','fff9e7 fbd9cb d7cce4 9fcde4',-58)
for i in range(48):
    x=r(-50,1720);y=r(560,655)
    e(x,y,r(80,224),r(37,99),'fff2de',.36)
city(727);air()
table(776,'efb592 b4606c 793d54')
for x in range(0,1640,125):
    box(x,657,14,154,ink,6)
    dot(x+7,678,18,ink)
    l(f'M{x+7} 758q62 -140 125 0','474052',7)
box(0,641,1600,20,ink,8);box(0,641,1600,4,'ffd799')
for j in range(12):
    a,b=r(1110,1235),r(4,64)
    l(f'M1170 649Q{a} 710 {a+b} 748T{a} 888',pick(['b84159','f2767b','fff4d7']),r(2,6))
for x,y,a,s,C in [(1209,177,4,.97,1),(1036,216,-20,.93,0),(1363,211,20,1.19,2),(1462,331,25,.92,0),(1108,344,-21,1.11,2),(1276,313,7,1.08,0),(960,411,-37,.76,1),(1370,447,32,.83,1),(1174,459,-7,.94,2)]:
    l(f'M{x} {y} Q{x+14} {y+240} 1170 651','9a5753',2,.85)
    start(x,y,a,s)
    c=['ffcac9 ff7e98 e94166 ad325f','fffde7 ffcdb7 fc9979 de5d68','ffe3d8 ffb7be f17e9c c94970'][C]
    p('M0 137C-36 134 -112 30 -112 -7C-127 -171 103 -171 111 -22C122 44 36 131 0 137',grad(c,52),.96,'fff6de',2)
    p('M0 128L-12 150H12Z',c.split()[-1])
    start(-54,-63,32)
    e(0,0,15,35,'fffceb',.78);dot(1,51,7,'fffdec',.79);end()
    l('M93 -34Q121 54 14 124','fff5c7',6,.4);end()
finish()
# 09
begin('等海风收信','邮筒 海边 明信片 花海','fff9d9 ffecc9 c0e2e2 81bfce',-90)
sea(567)
p('M0 564Q203 528 422 569T845 560L888 583H0Z','7aa6a6',.43)
for x,y,a in [(817,485,.63),(893,445,.7),(921,502,.49),(757,538,.4)]:
    start(x,y,0,a)
    p('M-54 -19Q-23 -29 0 4Q18 -16 49 -6Q13 -5 0 18Q-25 -16 -54 -19','5e7274');end()
p('M0 757Q624 794 1600 605V900H0Z',grad('8fa665 517c63 164856'))
for j in range(120):
    x=r(0,1600);y=r(811,1000)
    line(x,y,x+r(-124,122),y-r(72,192),pick(['f7dc93','518158','95b152']),r(1,5))
start(1190,462)
box(-88,98,176,363,grad('8b2a37 b94740 923244 552840',0),8)
box(-196,-190,392,456,grad('9c2541 f55746 bd303a 821839 55172c',0),21)
for y in [-218,-179,214,244]:box(-211,y,422,21,grad('9e222f e84538 811d3c'),10)
p('M-214 -213Q-203 -280 -40 -299Q0 -316 40 -299Q198 -283 214 -213Z',rose)
dot(0,-303,27,rose)
box(-157,-123,314,101,rose,19);box(-143,-103,286,60,'281826',12)
box(-170,-132,340,26,rose,11)
box(-113,8,226,172,'8b1d33',11,1,'e34e36',5)
box(-104,16,208,159,rose,9)
dot(-65,124,17,gold);dot(-65,124,7,ink)
start(18,-75,8);box(-113,0,226,131,linen)
p('M-113 0L0 78L113 0Z','f3d6ae',1,'ca936d',2)
dot(0,77,17,rose);end();end()
for j in range(49):
    x=r(-6,1616);y=r(719,940)
    if 970<x<1390:y+=99
    line(x,y,x+43,y+195,'3c6a53',4);flower(x,y,r(.31,1.31),r(3,44),pick([('fffce5','ffefc7'),('ffab48','f9cc40')]),8)
finish()
# 10
begin('汽水里的两根吸管','约会 甜甜的 麦芽糖 夏天','fff9e0 ffe7bf e5c7b4',39)
glow(1200,339,505,534);air()
box(0,567,1600,165,grad('a3cfc5 72a3ac 638796'))
p('M0 565Q200 579 288 568T587 558Q735 586 1001 552L1600 590H0Z','80adac',.58)
for i in range(125):
    x,y=r(0,1600),r(589,711)
    e(x,y,r(7,47),r(.6,2),pick(['fdf8dc','aaece2']),.7)
for j in range(20):
    x=j*67+37;y=590+17*M.sin(j)
    glow(x,y,21,21,.49)
    if j%5==0:shine(x,y,.52)

for j in range(4):sprig(1640,102,206+j*18,1.24)
table(707,'ffedcb f2b49d d88773',False)
for x in range(-330,1600,117):
    p(f'M{x} 707h57l-91 205h-68Z','c7484a',.23)
for y in [734,821]:box(0,y,1600,41,'bc3444',0,.21)
def soda(x,y,s,a,c1,c2):
    start(x,y,0,s)
    shade(17,13,196,43)
    e(0,0,130,20,'fff9f6',.66);e(0,-4,109,11,c1,.38)
    p('M-111 -361L-82 -39Q-77 -9 0 -13Q78 -9 82 -39L111 -361Z',grad('fffee6 97bec1 fffdde 80c5d1 fffffc',0),.64,'fff8ee',4)
    p('M-103 -324L-69 -55Q0 -23 69 -55L103 -324Z',grad(c1+' '+c2),.91)
    for j in range(52):dot(r(-65,65),r(-300,-56),r(1,5),'fffdda',.54)
    e(0,-327,104,26,c1)
    start(0,-295,a)
    box(-8,-262,16,262,'fff3c3')
    for j in range(12):p(f'M-8 {-262+20*j}l16 9v11l-16 -9Z','de4357')
    end()
    e(0,-364,108,28,'fff8e0',.42,'fffcec',5)
    for i in range(7):dot((i-3)*25,-354-r(4,44),r(21,35),linen)
    dot(0,-400,65,grad('fff8e1 ffe4b6 fba475',66))
    dot(-28,-454,28,rose);dot(-38,-466,7,'fff6d1')
    l('M-28 -462Q-23 -519 -65 -539','795331',5)
    l('M-83 -319L-54 -79','fffdeb',10,.67);l('M88 -289L67 -96','fffdeb',5,.76);end()
soda(1320,749,1.14,25,'f5ce67','f98935');soda(1024,813,.99,-27,'fea997','e83e56')
for x,y in [(580,846),(651,815)]:
    shade(x,y+26,56,17);dot(x,y,38,rose);dot(x-9,y-14,8,'ffd7ac')
    l(f'M{x} {y-23}Q{x} 723 717 693','655739',5)
finish()
# 11
begin('胸前的三朵花','项链 秘密 不能说的秘密','201931 382138 562340 8e3d51',43,True)
fold('d8576c/0 9b3752 170d29')
air('f5ae68',62)
def chain(points):
    for j,(x,y) in enumerate(points):
        e(x,y+3,12,9,'331d2e',.7)
        e(x,y,13,8 if j%2 else 5,'',1,gold,4)
chain([(1239-427*M.sin(2.4*t/50),243-279*t/50) for t in range(51)])
chain([(1239+442*t/41,242-97*M.sin(t/10)-174*t/41) for t in range(42)])
start(1228,447,14)
shade(2,89,391,332,.95)
e(-49,-201,35,57,'',1,gold,16)
heart='M0 224C-89 131 -243 10 -245 -84C-249 -229 -71 -274 0 -142C96 -290 276 -206 244 -69C231 12 127 112 0 224Z'
for s,c in [(1.14,gold),(1.04,'b57236'),(1,gold),(.93,grad('fff4bb f5ca78 c57d3b',24)),(.83,grad('411e32 7c3951 cc6770',36))]:
    start(s=s);p(heart,c);end()
for x,y in [(-105,-41),(105,-41),(-1,69)]:
    flower(x,y,2.1,0,('ffedb7','f8b863'),8)
    dot(x,y,21,gold)
for j in range(18):
    x=r(-131,131)
    if abs(x)<49:continue
    dot(x,r(-125,39),r(2,6),'ffe5a0')
for x,y in [(159,-204),(-206,24),(20,210)]:
    glow(x,y,88,88);shine(x,y,1.5)
end()
for j in range(19):
    x,y=r(80,1579),r(767,951)
    shade(x+19,y+20,61,32)
    dot(x,y,24,grad('fffae3 edcda9 754451',55));dot(x-8,y-9,5,'ffffff')
finish()
# 12
begin('谢幕后的小舞鞋','芭蕾 练习室 梦想','fffbea f2dabd d6a18c',24)
for j in range(4):
    p(f'M{911+j*235} 0h186l-990 781h-228Z','fffddd',.33)
air();table(676,'f1c998 c78661 9d6154')
for x in [875,1500]:
    box(x,270,38,473,gold,8);e(x+19,742,66,17,gold)
box(849,258,774,45,grad('956341 edb271 794936'),19,.47)
box(851,256,774,49,grad('965d3d fedd93 b56a49 652f30'),22)
silk=grad('e7998d ffe5cc ffc4b8 d87478 b35158',22)
for x,y,a in [(1056,432,18),(1290,405,-16)]:
    start(x,y,a)
    shade(23,213,145,242,.49)
    for t in [-1,1]:
        start(s=t,h=1)
        p('M-13 119Q-82 -49 -25 -177L2 -177Q-39 -47 31 100Z',silk)
        end()
    p('M0 0Q-79 -11 -85 126Q-122 258 -69 360Q0 390 68 360Q103 270 82 130Q80 -3 0 0Z',silk,1,'ffebd2',5)
    p('M0 16C-94 18 -69 261 0 250C72 266 92 17 0 16Z',grad('ac4e5c eb9485 ffcdb2'))
    for t in [-1,1]:
        start(s=t,h=1)
        p('M-72 85L60 189L66 166L-63 62Z',silk,1,'fff1d8',2);end()
    l('M-68 359Q-36 326 69 359','ffead7',5)
    l('M-57 267Q-81 206 -64 183','fff8d8',8,.73)
    for t in [-1,1]:
        start(0,247,0,t,1)
        p('M0 0C-88 -96 -92 55 0 0Q-68 6 -44 -19Q-22 -27 0 0',silk,1,'ffdbc0',2)
        l('M0 0Q-43 24 -36 56','ffdeca',9);end()
    end()
for x,y in [(1171,261),(1160,254)]:
    for t in [-1,1]:
        start(x,y,10,t,1)
        p('M0 0C-195 -200 -246 105 0 0Q-153 43 -109 -48Q-67 -62 0 0',silk,1,'fff0d6',3)
        end()
dot(1166,255,31,silk)
for i in range(26):
    start(r(80,1600),r(747,905),r(-90,90))
    e(0,0,21,9,silk,.89);end()
finish()
# 13
begin('草地上的一罐星光','萤火虫 夏夜 星晴 稻香','111d35 173b4c 256a68 748457',81,True)
for i in range(112):dot(r(0,1600),r(0,700),r(.5,2),'fff6c9',r(.2,.9))
glow(1201,528,506,499,.52)
for j in range(3):
    p(f'M0 {572+j*105}Q690 {721+j*88} 1600 {501+j*87}V900H0Z',['255958','14383c','0c2432'][j])
for i in range(320):
    x=r(0,1600);y=r(741,960)
    p(f'M{x} {y}q-2 -63 {r(-109,111)} {-r(56,142)}Q{x+25} {y-18} {x+11} {y}',pick(['214549','3d755b','94a454']),.68)
def fly(x,y,s=1):
    glow(x,y,s*45,s*45,.97)
    dot(x,y,5*s,'fffcc1');e(x-5*s,y-7*s,s*4,s*6,'f5ffe1',.71);e(x+5*s,y-7*s,s*4,s*6,'f5ffe1',.8)
for i in range(28):fly(r(15,1600),r(571,910),r(.45,1.23))
start(1196,501);shade(0,259,316,54,.94)
p('M-148 -202H148V-139C148 -82 208 -107 208 -22V217Q208 263 148 263H-148Q-208 263 -208 217V-24C-208 -91 -148 -92 -148 -139Z',grad('82dce7/.65 96d7c4/.26 fbd061/.28 8ec7b4/.26 a9dad6/.63',0),1,'fffdcf',5)
e(0,222,186,27,'fff199',.25,'ffefb6',5)
l('M-155 -73Q-189 -50 -183 21V139','ebfff3',14,.71)
l('M184 -8V171','fffcdf',8,.77)
for i in range(26):fly(r(-146,159),r(-110,205),r(.49,1.62))
for t in range(4):e(0,-211+14*t,167,26,'',1,'dfefe1',6)
for t in range(4):e(0,-155+9*t,155,19,'',1,pick(['d69154','f8c374']),9)
for a in [-55,55]:
    start(90,-115,a)
    l('M0 0C-121 -97 -102 51 0 0Q-105 175 -83 241','f7c177',6)
    end()
end()
for j in range(13):fly(r(913,1558),r(86,298),r(.57,1.44))
for j in range(21):flower(r(8,1579),r(819,920),r(.36,1.06),r(-40,38),('fbd079','ffebac'),6)
finish()
# 14
begin('玻璃球里的小帆船','水晶球 珊瑚海 冬天','fff4e0 fdd4b1 cb8977',39)
air('fffdef',200);table(653,'fff5d8 e9b59e c57968',False)
for j in range(5):sprig(1533,897,3+13*j,1.32)
start(1136,467)
shade(1,318,441,69,.83)
dot(0,-47,315,grad('fffce4 93d5d4 478da5 326385',66),.92,'fffddc',9)
dot(0,-61,289,grad('fff7bb f2b5a4 88cacc',64),.91)
dot(72,-167,74,'fff1b5')
for j in range(7):
    t=27+j*25;w=M.sqrt(289**2-(t+61)**2)
    p(f'M{-w} {t}Q{-w/2} {t-42} 0 {t}T{w} {t}Q0 316 {-w} {t}',pick(['45819b','387086','459dab']),1,'b4e2db',3)
for j in range(100):
    x,y=r(-288,280),r(-339,167)
    if M.hypot(x,y+60)<262:dot(x,y,r(2,6),'fffddf',.85)
p('M-162 41H161L114 104H-98Z',grad('c3513d 7c3640 4e2c38'))
line(-126,75,134,75,'f7d192',7);line(0,53,0,-234,'744a39',8)
p('M-12 -206Q-77 -67 -158 17Q-94 3 -13 20Z',linen)
p('M16 -144L143 17Q62 0 16 16Z',rose)
p('M0 -236L-80 -219L0 -201Z','df5649')
for j in range(16):e(r(-152,152),r(106,155),r(6,56),3,'ffffdf',.67)
l('M-268 -129Q-234 -259 -88 -316','fffffa',24,.74)
l('M238 105Q304 1 271 -119','fffffc',13,.39)
shine(-201,-253,1.85)
p('M-224 161H224L283 308H-283Z',grad('963d38 bb7040 8d3e33 451e2d ad5835',7))
for y,w in [(164,469),(280,569),(304,598)]:box(-w/2,y,w,24,gold,11)
for x in range(-173,192,47):dot(x,231,8,gold)
end()
for j in range(15):dot(r(121,1592),r(821,913),r(6,17),linen)
finish()
# 15
begin('赴约前的玫瑰','花束 浪漫 爱在西元前','fffce9 ffded3 eeb7b2',51)
air('fff5cd',160);fold('d67660/0 e8807b f7eecb/0')
def bloom(x,y,a,s):
    start(x,y,a,s)
    shade(4,8,139,123)
    for j in range(21):
        start(a=j*137,s=1-j*.041)
        p('M-76 49C-113 -17 -84 -104 0 -99C64 -96 116 -33 68 -3Q-21 -52 -76 49Z',grad('ffaf92 e74354 9f1f41 5c1b39'),1,'ffb696',2)
        end()
    end()
start(1120,484,22)
shade(28,69,407,498,.66)
p('M-150 402L-357 -172L-73 -370L311 -281L344 -83L102 368Z',linen)
for i in range(14):
    x=r(-83,56)
    line(x,410,x*3,-192,pick(['517355','749a51','a1ac67']),8)
for j in range(12):sprig(r(-47,47),214,r(-45,47),r(1.29,1.97))
for j in range(65):
    x=r(-325,332);y=r(-266,26)
    if x*x+(y+129)**2<95010:flower(x,y,r(.23,.58),0,('fffade','ffffe4'),5)
for x,y,s in [(-190,-218,.9),(-69,-295,.94),(104,-259,1.2),(217,-143,.95),(-210,-56,.86),(43,-103,1.04),(-95,-103,1.1),(134,22,.97),(-63,40,.96)]:
    bloom(x,y,r(0,180),s)
p('M-336 -113Q-256 18 51 227L161 382L-124 363Z',linen,1,'fff8dc',4)
p('M331 -98Q301 11 -79 224L-151 390L111 360Z',grad('ffefcb e7ad92 ca7c6d',39),1,'fff7d6',4)
box(-175,211,357,57,rose,12)
for t in [-1,1]:
    start(0,241,-3,t,1)
    p('M0 0C-192 -167 -301 110 0 0Q-207 164 -266 195L-218 179L-174 220Q-134 97 0 0M-17 -9Q-185 50 -147 -11Q-108 -71 -17 -9Z',rose)
    end()
box(-30,205,60,73,rose,16);end()
for j in range(14):
    start(r(12,726),r(739,942),r(0,320),r(.38,.79))
    p('M-28 7Q-40 -51 -6 -40Q49 -32 28 -7L0 32Z',rose);end()
finish()
# 16
begin('雨后的一把蓝伞','下雨天 蓝伞 听见下雨的声音','d7ddea ffe4d6 c1cadc 8d9ebb',92)
city(706);box(0,712,1600,223,grad('a7acba edb9ad 787e9b'))
for j in range(168):
    x,y=r(0,1600),r(713,909)
    e(x,y,r(3,77),r(1,4),pick(['fff3bb','a98f9c','6786a3']),r(.23,.81))
for j in range(29):
    x,y=r(0,1600),r(711,905)
    e(x,y,r(25,85),r(4,13),'',.53,'fffde8',1.5)
for j in range(375):
    x,y=r(0,1600),r(-10,901)
    line(x,y,x-9,y+28,'fffcec',2,.44)
for x,y,s in [(1526,201,1.24),(905,468,.54),(599,599,.26)]:
    start(x,y,0,s);box(-10,0,20,457,ink)
    glow(0,0,212,212,.94)
    box(-43,-48,86,113,'ffdf91',8,1,'333044',9)
    p('M-64 -43L0 -97L64 -43Z',ink)
    dot(0,-98,9,ink);box(-52,63,104,12,ink)
    glow(0,0,133,128,.95);end()
shade(1109,792,437,57,.62)
start(1135,636,18)
l('M0 -373V74Q0 143 -70 143Q-125 143 -125 81','603139',18)
line(0,-379,0,53,silver,11)
p('M-409 -50Q-341 -360 0 -355Q341 -360 409 -50Q0 94 -409 -50',ink)
edges=[-409,-314,-127,129,319,409]
for j,c in enumerate(['1e416d','307baa','6ecbd3','4199bb','284f81']):
    x=edges[j];xx=edges[j+1]
    p(f'M0 -355Q{x*.86} -356 {x} -50Q{(x+xx)/2} -125 {xx} -50Q{xx*.86} -356 0 -355',grad(c+' 24477a',61),1,'d2ecf6',3)
    dot(x,-50,6,silver)
for j in range(75):
    x=r(-305,315);y=r(-301,-112)
    if y>-340+.0025*x*x:e(x,y,r(1,3),r(2,8),'c6f6f7',.77)
end()
finish()
# 17
begin('夜色唱到最后一圈','唱片机 黑胶 夜曲 老歌','131728 29213a 54344a a0564b',35,True)
air('ffba79',78)
fold('f06437/0 d97546 502b3b/0')
for j in range(4):
    start(275+j*56,896-j*12,-22+j*8)
    box(-149,-219,393,388,['a96452','c89567','502b40','ce6b50'][j],4)
    dot(41,-29,157,['f6b16e','a2554e','cf8970','56283d'][j])
    dot(41,-29,96,'c29063');end()
start(1188,484,-9)
shade(19,43,507,436,.89)
box(-387,-331,774,713,'341f33',44)
box(-390,-365,774,713,grad('ffd092 b7553d 592739 ae563d',28),35)
box(-365,-343,724,667,ink,21)
dot(-44,-14,303,silver)
dot(-44,-14,295,'171625')
for j in range(84):dot(-44,-14,105+2.2*j,'',r(.16,.55),'686277',r(.4,2))
for j in range(2):
    start(-44,-14,180*j)
    for k in range(25):
        a=(k-12)/33
        p(f'M0 0L{293*M.cos(a)} {293*M.sin(a)}l{-10*M.sin(a)} {10*M.cos(a)}Z','ebbe9a',.24-abs(k-12)*.019)
    end()
dot(-44,-14,104,rose);dot(-44,-14,87,'',1,gold,5)
dot(-44,-14,33,gold);dot(-44,-14,13,silver)
dot(269,-237,69,silver);dot(269,-237,49,ink)
l('M272 -271Q305 -53 226 48L129 165','171521',33)
l('M266 -270Q295 -62 218 39L122 156',silver,22)
start(120,147,42);box(-27,-44,54,100,gold,7);box(-24,8,48,44,ink,5);end()
for x in [208,294]:dot(x,263,34,silver);dot(x,263,23,ink)
for x in [-319,306]:
    for y in [-303,285]:dot(x,y,7,gold)
end();finish()
assert len(I)==18
(out/'index.json').write_text(json.dumps(I,indent=2,ensure_ascii=False))
