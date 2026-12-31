"""Eighteen hand-composed Chinese landscape scrolls. No external assets."""
from pathlib import Path
from math import sin,cos,pi,hypot
import random,json
out=Path('build/art/wash')
out.mkdir(parents=True,exist_ok=True)
U=random.uniform
C=random.choice
I='#1b353a'; W='#fffae5'; V='#c24527'; G='#f4cb79'
def n(x):return str(round(x,1))
def pt(x,y):return n(x)+' '+n(y)
def path(s,c,o=1):a(f'<path d="{s}" fill="{c}" opacity="{o}"/>')
def poly(p,c,o=1):path('M'+' '.join(pt(*v) for v in p)+'Z',c,o)
def line(s,c=I,w=1,o=1):a(f'<path d="{s}" stroke="{c}" stroke-width="{n(w)}" opacity="{o}" fill="none"/>')
def l(x,y,X,Y,c=I,w=1,o=1):line('M'+pt(x,y)+'L'+pt(X,Y),c,w,o)
def e(x,y,r,h,c,o=1):a(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r)}" ry="{n(h)}" fill="{c}" opacity="{o}"/>')
def box(x,y,w,h,c,o=1):a(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{c}" opacity="{o}"/>')
def gr(x,y,s=1,r=0,o=1):a(f'<g transform="translate({pt(x,y)}) rotate({r}) scale({s})" opacity="{o}">')
def end():a('</g>')
def grad(key,*cs,rad=False):
    t='radialGradient' if rad else 'linearGradient x2="0" y2="1"'
    a('<'+t+' id="'+key+'">')
    for i,z in enumerate(cs):
        c,o=z if type(z)==tuple else (z,1)
        a(f'<stop offset="{i/(len(cs)-1):.3f}" stop-color="{c}" stop-opacity="{o}"/>')
    a('</'+t.split()[0]+'>')
def init(top,low,base):
    global m,sky,ink,water
    m=0;sky=low;ink=base
    a('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round">')
    grad('sky',top,low,low);grad('water',low,base)
    grad('air',(low,0),(low,.33),low);grad('glow',(G,.86),(G,.24),(G,0),rad=True)
    grad('tile','#497777','#23424a','#132634')
    grad('red','#ffb95a','#eb5027','#962324')
    grad('leaf','#acd195','#488777','#145550')
    box(0,0,1600,900,'url(#sky)')
    a('<defs><pattern width="141" height="137" id="fiber" patternUnits="userSpaceOnUse">')
    for c in [W,I]:
        line(''.join('M'+pt(U(0,141),U(0,137))+'l'+pt(U(0,4),U(-1,1)) for _ in range(590)),c,.84,.095)
    a('</pattern></defs>')
    for _ in range(100):e(U(100,1800),U(265,640),U(20,310),U(.4,7),W,.04)
    a('<g id="land">')
def finish():
    box(0,0,1600,900,'url(#fiber)');a('</svg>')
def sun(x,y,r,c):
    e(x,y,r*2.6,r*2.6,'url(#glow)',.53);e(x,y,r,r,c)
    for k in range(16):e(U(x-r,x+r),U(y+.26*r,y+r),U(r*.3,r*2.5),U(.3,3),sky,.36)
def lake(y,sunx=None):
    end()
    box(0,y,1600,910-y,'url(#water)')
    a(f'<use xlink:href="#land" transform="translate(0 {y*1.8}) scale(1 -0.8)" opacity=".39"/>')
    for _ in range(430):
        x=U(0,1600);Y=U(y,902)
        e(x,Y,U(10,170),U(.35,2.8),C([W,sky,ink,sky]),round(U(.08,.36),2))
    if sunx:
        for _ in range(108):
            Y=U(y,915);x=random.gauss(sunx,24+(Y-y)*.17)
            e(x,Y,U(3,57),U(.4,2.6),C([W,G]),.68)
def broken(p,rough=.18):
    q=[]
    for (x,y),(X,Y) in zip(p,p[1:]):
        if X-x<6:q.append((x,y));continue
        h=U(-1,1)*(X-x)**.7*rough*4
        q+=broken([(x,y),((x+X)/2,(y+Y)/2+h),(X,Y)],rough*.95)[:-1]
    return q+[p[-1]]
def hill(p,b,c,op=1,fog=True,rough=.2):
    global m
    m+=1;id='h'+str(m)
    q=broken(p,rough);s='M'+' '.join(pt(*v) for v in q+[(q[-1][0],b),(q[0][0],b)])+'Z'
    a(f'<g opacity="{op}"><clipPath id="{id}"><path d="{s}"/></clipPath><g clip-path="url(#{id})">')
    path(s,c);x0=q[0][0];dx=q[-1][0]-x0
    for k,(x,y) in enumerate(q[1:]):
        slope=q[min(k+4,len(q)-1)][1]-q[k][1]
        h=max(1,b-y);d=U(-.32,.12)*h
        for j in range(2):
            z=U(.12,.99)*h;w=U(1,32);t=U(-10,13)
            poly([(x-w,y-12),(x+t,y+z*.32),(x+d*.6,y+z),(x+t+w*.57,y+z*.27),(x+w*.3,y-4)],C([W,c,W] if slope>0 else [I,c,I]),C([.05,.08,.1,.16]))
        if U(0,1)<.54:
            for j in range(3):e(x+U(-7,7),y+U(-4,19),U(1,9),U(1,6),I,.22)
    if fog:
        t=min(y for x,y in q);box(x0,t,dx,b-t,'url(#air)')
    end();end()
def ridges(y,c=None):
    c=c or ink
    hill([(-10,y-27),(260,y-67),(550,y-38),(780,y-76),(1000,y-182),(1280,y-237),(1620,y-290)],y,c,.27)
    hill([(-10,y-66),(307,y-25),(704,y-54),(847,y-38),(1090,y-129),(1330,y-100),(1610,y-193)],y,c,.55)
def leaf(x,y,X,Y,w,c,o=1,b=0):
    u=(x+X)/2;v=(y+Y)/2;t=hypot(X-x,Y-y) or 1
    dx=(Y-y)/t;dy=(x-X)/t
    path('M'+pt(x,y)+'Q'+pt(u+(w+b)*dx,v+(w+b)*dy)+' '+pt(X,Y)+'Q'+pt(u+(-w+b)*dx,v+(-w+b)*dy)+' '+pt(x,y),c,o)
def tuft(x,y,s,pal):
    for i in range(15):
        t=U(-pi,pi);r=U(0,1)*s;X=x+r*cos(t);Y=y+r*sin(t)*.66
        e(X,Y,s*U(.12,.31),s*U(.13,.29),C(pal),.63)
        leaf(X,Y,X+U(-.4,.4)*s,Y-.2*s,s*.11,C(pal),.85)
jade=[I,'#254e46','#488278','#77966d'];maple=['#8f331d','#e68035','#b13a1c','#ecb350']
def tree(x,y,h,pal=jade,pine=False):
    def branch(x,y,r,d,k):
        X=x+cos(d)*r;Y=y+sin(d)*r
        z=x*.65+X*.35+U(-.15,.15)*r;t=y*.65+Y*.35
        w=r*(.03+k*.022)
        poly([(x-w,y),(z-w,t),(X,Y-w*.45),(X+w*.44,Y),(z+w,t),(x+w,y)],I)
        l(x,y,z,t,W,w*.31,.4);l(z,t,X,Y,W,w*.18,.4)
        if k:
            for i in [-1,1]:branch(X,Y,r*U(.52,.86),d+i*U(.25,.97),k-1)
        elif pine:
            for i in range(30):
                R=h*.12;D=U(-pi,0)
                leaf(X,Y,X+cos(D)*U(.3,1.4)*R,Y+sin(D)*U(.2,.68)*R,R*.17,C(pal),.86)
        else:tuft(X,Y,h*U(.07,.16),pal)
    branch(x,y,h*.4,U(-1.88,-1.33),3)
def birds(x,y,s=1,k=5,c=I):
    for j in range(k):
        gr(x+U(-95,95)*s,y+U(-45,45)*s,U(.55,1.2)*s,U(-26,26))
        path('M-19 -7Q-7 -8 0 -1Q5 -9 16 -10Q5 -6 1 3L-3 2Q-7 -4 -19 -7',c);end()
def lantern(x,y,s=1):
    gr(x,y,s);e(0,0,76,76,'url(#glow)');l(0,-49,0,44,I,2)
    e(0,0,22,25,'url(#red)');e(0,0,15,21,G,.43)
    for d in [-1,1]:line(f'M0 -24Q{d*26} 0 0 24',V,1.8)
    for Y in [-26,22]:box(-11,Y,22,5,I);box(-8,Y,16,2,G)
    for j in range(-4,5):l(0,31,j,61+U(-3,3),V,1.7)
    e(0,32,5,5,G);end()
def roof(x,y,s=1,c='url(#tile)'):
    gr(x,y,s)
    path('M-161 -5 Q-110 21 -43 -59 Q-25 -62 0 -81 Q24 -63 43 -59 Q110 21 161 -5 Q145 22 79 27 L-79 27 Q-145 22 -161 -5Z',c)
    for i in range(-24,25):
        d=i/24
        line('M'+pt(41*d,-58-16*(1-abs(d)))+'Q'+pt(d*114,16)+' '+pt(d*151,7-11*(abs(d)**6)),W,1.5,.45)
    for j in [-1,1]:
        line('M0 -83Q'+pt(j*28,-61)+' '+pt(j*43,-59)+'Q'+pt(j*134,41)+' '+pt(j*167,-16),I,5)
        line('M0 -80Q'+pt(j*29,-58)+' '+pt(j*42,-56)+'Q'+pt(j*131,39)+' '+pt(j*162,-7),G,1.6)
    path('M-162 -3 Q-117 23 0 11Q125 22 162 -3Q135 30 0 26Q-141 30 -162 -3',I)
    for i in range(-21,22):e(i*6.5,18-9*(i/21)**6,2.1,2.1,G,.69)
    l(0,-78,0,-102,I,4);e(0,-94,6,7,I);end()
def house(x,y,s=1,lit=False):
    gr(x,y,s)
    box(-106,-102,212,102,W);box(-104,-99,208,25,I,.26)
    for i in range(-2,3):
        X=i*39;box(X-15,-74,30,46,I);box(X-12,-71,24,40,G if lit else '#567276')
        for j in range(-2,3):l(X+j*5,-71,X+j*5,-30,I,1.6)
        for j in [-64,-56,-40]:l(X-13,j,X+13,j,I,2)
    for i in [-102,102,-19,19]:box(i-3,-93,6,93,I)
    box(-23,-81,46,81,I)
    for i in range(7):l(i*6-18,-76,i*6-18,0,W,1.2,.27)
    box(-112,-9,224,10,I);roof(0,-109,.87)
    if lit:lantern(-69,-63,.56);lantern(69,-63,.56)
    end()
def boat(x,y,s=1,light=False,sail=False):
    gr(x,y,s);e(0,4,169,7,I,.45)
    path('M-152 -39Q-84 -13 147 -35L123 -7Q99 6 -98 0Q-118 -3 -152 -39',I)
    line('M-147 -34Q-67 -10 139 -31',G,2.7)
    if sail:
        l(12,-26,12,-288,I,6)
        for j in range(8):
            Y=-262+j*26;L=-36-j*9;R=51+j*6
            path(f'M{L} {Y}L{R} {Y-21}q-6 13 6 28L{L-9} {Y+27}q6 -18 9 -27',C(['#c36334','#b34527','#d2884b']))
            l(L-5,Y,R+4,Y-21,I,3);l(L,Y+3,R,Y-18,G,1.4)
        l(12,-282,-132,-32,I,1.7);l(12,-282,132,-32,I,1.7)
        path('M12 -289Q46 -304 91 -282Q50 -290 12 -273',V)
    else:
        path('M-76 -25Q-81 -83 -48 -84L47 -86Q78 -86 78 -27Z','#946d43')
        for i in range(-48,49,9):line(f'M{i-24} -26q-3 -55 24 -58',I,2)
        path('M26 -26Q23 -85 51 -85Q84 -85 78 -26',I)
    l(-134,-107,-60,53,I,3)
    path('M-114 -28Q-117 -80 -101 -79Q-88 -82 -85 -29',V if not light else '#947246')
    e(-103,-81,8,9,I);poly([(-128,-80),(-104,-99),(-79,-83)],'#a0763d')
    l(-102,-63,-119,-66,I,5)
    if light:
        l(102,-96,102,-22,I,3);lantern(104,-65,.57)
        for j in range(40):e(U(77,124),U(6,141),U(2,29),U(.5,2),G,.6)
    end()
def grass(x,y,h,c=I):
    for _ in range(25):
        d=U(-.62,.62)*h;X=x+d;Y=y-h*U(.3,1)
        leaf(x+U(-.12,.12)*h,y,X,Y,h*U(.014,.07),c,.75,d*.33)
        if U(0,1)<.19:leaf(X,Y,X+d*.24,Y-.21*h,h*.046,'#b58b57')
def willow(x,y,s):
    gr(x,y,s)
    line('M72 440Q45 340 83 246 T -70 69Q-165 18 -324 89',I,21)
    for i in range(58):
        X=U(-328,86);Y=66+((X+217)/31)**2
        d=U(97,413)
        line(f'M{X} {Y}q-35 {d/2} 8 {d}',I,1.3,.66)
        for j in range(16):
            t=U(0,1);u=X-61*t*(1-t)+8*t;v=Y+t*d
            leaf(u,v,u+U(-22,20),v+U(19,51),U(3,7),C(jade),.84,7)
    end()
def pavilion(x,y,s=1):
    gr(x,y,s)
    for X in [-107,-55,55,107]:
        box(X-6,-154,12,154,'#833821');box(X-4,-150,2,150,G,.6)
        box(X-10,-16,20,15,I);box(X-9,-149,18,17,V)
    box(-110,-151,220,22,I)
    for i in range(-10,11):e(i*10,-135,2.7,2.7,G)
    for i in range(-10,11):l(i*11,-37,i*11,-4,V,4)
    box(-116,-41,232,7,I);box(-120,-9,240,10,I)
    box(-131,1,262,8,'#726959');box(-140,9,280,8,I)
    roof(0,-170);lantern(-81,-101,.54);lantern(81,-101,.54);end()
def rocks(x,y,s,pal=None):
    for i in range(10):
        w=U(.25,.85)*s;h=U(.14,.62)*s;X=x+U(-s,s);Y=y+U(-.19,.19)*s
        poly([(X-w,Y),(X-.65*w,Y-.78*h),(X,Y-h),(X+.7*w,Y-.6*h),(X+w,Y)],C(pal or [I,'#38535a','#617365']))
        poly([(X-w,Y),(X-.65*w,Y-.78*h),(X,Y-h),(X-.4*w,Y-.45*h)],W,.45)
        for j in range(4):l(X-w*.54,Y-.6*h+j*3,X+w*.46,Y-.72*h+j*4,I,1.9,.46)
def karst():
    sun(1001,236,60,'#ec8147')
    hill([(-8,637),(438,582),(737,634),(845,492),(955,458),(1021,342),(1145,405),(1223,222),(1300,291),(1431,185),(1620,324)],688,'#5a967d',.55)
    hill([(-9,587),(316,676),(610,623),(788,555),(872,583),(961,344),(1015,330),(1054,513),(1145,598),(1356,462),(1473,208),(1541,161),(1620,218)],678,'#246a68',.92)
    hill([(1298,650),(1402,477),(1483,429),(1532,295),(1620,243)],680,I,.82)
    e(1551,680,158,7,I)
    for i in range(9):tree(1435+i*20,681,U(42,104),jade,True)
    birds(989,400,1.1);lake(683,1004)
    boat(849,688,.27,False,True);boat(1220,746,1.19,False,True)
    for i in range(7):grass(U(-10,293),933,U(88,192))
def bridge():
    sun(1160,246,95,'#fff3cd')
    ridges(686)
    for i in range(7):house(765+i*145,687,U(.35,.68),True)
    path('M645 701Q1111 194 1662 684L1660 718H1357A193 193 0 0 0 971 718H660Z','#3a4953')
    line('M645 701Q1111 194 1662 684','#a9ad9c',20)
    line('M645 662Q1111 155 1662 645','#958f80',9)
    line('M970 716A194 194 0 0 1 1358 716','#a09677',14)
    for k in range(29):
        t=k/28;x=645+932*t+85*t*t;y=701-1014*t+997*t*t
        l(x,y-64,x,y+9,'#aba88f',9);e(x,y-64,7,7,'#e8cf9a')
        if k in [4,11,17,23]:l(x,y-121,x,y,I,5);lantern(x,y-97,.66)
    for k in range(25):
        d=k*pi/24;l(1164+186*cos(d),716-186*sin(d),1164+221*cos(d),716-221*sin(d),I,3)
    hill([(435,720),(671,652),(792,645),(933,716)],729,I,1,False,.08)
    willow(1588,149,.89)
    lake(706,1160)
    boat(751,774,.59,True)
    for i in range(6):grass(i*43,946,U(93,190))
def autumn():
    sun(1137,288,167,'#ec7951')
    ridges(746,'#985a46');birds(957,326,.9,6)
    hill([(-10,751),(191,678),(620,739),(905,623),(1014,589),(1104,560),(1240,564),(1359,527),(1612,367)],922,'#6d6455')
    for j in range(16):tree(U(1170,1613),588,U(85,197),maple)
    for i in range(6):
        s=1-i*.097;Y=570-i*59
        gr(1205,Y,s)
        box(-82,-86,164,88,'#973b21')
        for j in range(-3,4):
            box(j*21-6,-70,12,46,G);l(j*21,-70,j*21,-24,I,2)
        for j in [-82,82]:box(j-4,-78,9,78,I)
        box(-110,-12,220,9,I);roof(0,-85,.93);end()
    l(1205,189,1205,100,I,4)
    for i in range(7):e(1205,126+i*7,3+i,2,I)
    house(1044,592,.56,True)
    hill([(497,908),(750,716),(945,603),(1146,580),(1306,583),(1533,473),(1626,440)],938,'#493e36',1,False)
    for j in range(15):tree(U(889,1610),U(674,862),U(133,226),C([maple,maple,jade]))
    for j in range(9):rocks(U(947,1650),U(839,963),174)
    for j in range(9):tree(U(-66,586),939,U(78,242),maple)
    end()
def bamboo():
    ridges(772)
    path('M0 759Q715 674 1630 718V921H0Z','#879c73')
    path('M740 900Q1150 803 1112 729Q1502 810 1307 900',W,.83)
    for j in range(19):
        x=U(945,1700);w=U(6,21);d=U(-.15,.16)
        gr(x,801,1,d*57,.21 if j<13 else .64)
        box(-w/2,-870,w,870,'#325953')
        for k in range(-9,0):box(-w*.64,k*105,w*1.28,4,I)
        end()
    for x,y,w,r in [(1581,936,42,-12),(1432,909,26,8),(965,871,23,3),(1532,900,37,14)]:
        gr(x,y,1,r)
        for k in range(8):
            t=-k*137;box(-w*.5,t-137,w,137,'#285a49');box(-w*.42,t-137,w*.18,137,W,.23);box(-w*.53,t,w*1.06,8,I);box(-w*.53,t,w*1.06,2,W)
            if k in [2,4,5,6]:
                d=1 if x<1200 else -1
                for b in range(2):
                    dx=U(104,286)*d;dy=U(-170,-60);line(f'M0 {t}q {dx/2} {dy*.8} {dx} {dy}',I,3)
                    for i in range(16):
                        u=U(.35,1);X=dx*u;Y=t+dy*(1.6*u-.6*u*u)
                        leaf(X,Y,X+d*U(-34,85),Y+U(-57,108),U(6,18),C(jade),.94,U(-27,28))
        end()
    gr(1190,811,1)
    e(0,0,69,8,I,.27);l(-7,-41,-15,0,I,8);l(7,-41,19,-5,I,7)
    path('M-21 -122Q6 -137 22 -110L54 -24Q14 -8 -53 -26Q-10 -59 -21 -122',V)
    for j in range(9):l(U(-7,11),-108,U(-39,41),-26,G,1.7,.64)
    e(0,-128,16,21,I);l(17,-86,8,-191,I,4)
    path('M-110 -136Q-29 -215 7 -192Q61 -192 120 -148Q22 -160 -110 -136','#eeac54')
    for j in range(-7,8):l(6,-191,6+15*j,-152-j+5*(j/7)**2,'#ab6437',1.8)
    end()
    for j in range(98):
        x=U(5,847);y=U(745,937);e(x,y,U(2,63),U(.4,3),W,.23)
    for i in range(23):grass(C([U(-30,723),U(1388,1651)]),U(915,947),U(62,221),C(jade))
    end()
def fishlights():
    for i in range(126):e(U(844,1623),U(12,541),U(.5,2),1.5,W,.6)
    sun(1265,246,58,W);e(1285,224,59,59,'#254866')
    ridges(644)
    for i in range(26):
        x=U(156,1532);e(x,640,4,2,G);e(x,640,16,16,'url(#glow)')
    lake(645,1264);boat(777,670,.37,True);boat(964,695,.54,True);boat(1200,757,1.34,True)
    for i in range(19):grass(U(1447,1700),942,U(119,405),'#102638')
    for j in range(61):
        x=U(1349,1600);y=U(382,831);e(x,y,14,14,'url(#glow)');e(x,y,2,2,W)
def canal():
    ridges(665)
    hill([(-5,761),(89,726),(292,659),(529,656),(831,667),(1100,668),(1610,677)],765,"#667a78",1,False,.05)
    for j in range(6):house(350+j*111,668,U(.44,.6))
    for j in range(5):
        x=876+42*j*j;s=.52+.36*j;y=665+22*j
        tree(x-64*s,y,s*217)
        house(x,y,s)
        box(x-107*s,y,216*s,22*s,'#5d6460')
        for i in range(16):l(x+U(-100,100)*s,y+U(0,17)*s,x+U(-107,107)*s,y+U(6,20)*s,W,1,.36)
        lantern(x-69*s,y-62*s,s*.71)
    willow(1582,172,1.05)
    birds(944,258,1,5)
    lake(760);boat(914,780,.94)
    for j in range(5):grass(j*38,927,U(100,186))
    for j in range(438):
        x=U(0,1615);y=U(15,912);l(x,y,x-6,y+33,W,1.3,.42)
def pavilion_scene():
    sun(966,316,83,'#e98b60');ridges(651)
    birds(1047,388,1,7);lake(663,959)
    boat(735,712,.44)
    hill([(764,924),(856,800),(1040,722),(1323,707),(1620,621)],943,'#39483c',1,False)
    tree(1430,737,640,jade,True);tree(1000,744,247)
    pavilion(1206,684,1.67)
    rocks(1321,772,162)
    for j in range(14):grass(U(831,1640),U(841,954),U(58,178),C(jade))
def cranes():
    sun(1195,302,143,'#d36438')
    hill([(-8,658),(399,603),(703,672),(954,539),(1215,612),(1453,494),(1620,503)],756,'#748c8c',.79)
    hill([(-8,720),(225,788),(550,667),(782,716),(946,660),(1117,584),(1446,709),(1620,419)],903,I,.75)
    hill([(810,917),(1137,762),(1396,690),(1612,526)],925,I,1,False)
    tree(1495,740,439,jade,True);tree(1367,787,236,jade,True)
    rocks(1244,817,160)
    for x,y,s,r in [(1125,354,1.37,-14),(1360,188,.85,-5),(911,495,.73,-15)]:
        gr(x,y,s,r)
        l(41,0,157,5,I,2.4);l(51,2,151,10,I,2)
        path('M-21 3Q-18 -90 -94 -134Q-3 -116 32 0',W)
        for k in range(12):leaf(-12+k*3,-51,-105+k*6,-138+k*4,9,I)
        path('M-134 -3L-96 -10Q-59 -10 -37 -5Q-12 -19 34 -14L88 2Q27 9 0 17Q-36 14 -47 -1L-98 -3Z',W)
        path('M-138 -4L-104 -11Q-93 -17 -76 -10Q-49 -7 -28 -5Q-62 -3 -94 -2L-102 -6Z',I)
        e(-95,-12,9,3,V)
        path('M-28 5Q8 122 98 136Q43 60 30 0',W)
        for j in range(11):leaf(12+j*3,56,61+5*j,152-6*j,10,I,1,-19)
        for j in range(8):leaf(-16+j*5,10,23+j*6,86-j*3,8,'#b8c4b5',.58,-8)
        end()
    end()
def flower(x,y,s,colors):
    gr(x,y,s)
    for j in range(5):
        gr(0,0,1,j*72)
        e(0,-8,6,8,C(colors),.91);l(0,-4,0,-10,W,.85,.7);end()
    e(0,0,3,3,G);end()
def pond():
    ridges(635);lake(645)
    for j in range(5):grass(1480+j*36,875,U(260,512),'#427957')
    for x,y,r in [(901,739,110),(1510,662,187),(1049,640,109),(734,843,112),(1435,842,237),(1182,824,144),(192,932,244)]:
        gr(x,y,r/180,U(-18,16))
        path('M0 6L-171 -23C-173 -98 69 -108 139 -50Q234 5 134 68Q4 122 -120 68Q-207 32 -171 -14Z','url(#leaf)')
        for k in range(-15,16):
            d=k/5;X=166*cos(d);Y=76*sin(d)
            leaf(0,5,X,Y,2.3,W,.55,U(-14,14))
        for k in range(18):e(U(-122,122),U(-48,48),U(.6,4),1.8,W,.7)
        end()
    grad('petal','#c04356','#f99e9d','#fff4e4')
    for x,y,s,r in [(1400,374,.57,13),(1175,517,1.29,-6),(934,673,.65,-14)]:
        line('M'+pt(x,y)+'q-83 232 -11 385','#31664d',7)
        gr(x,y,s,r)
        for j in range(-5,6):
            gr(0,0,U(.86,1.09),j*14)
            path('M0 8Q-74 -49 0 -145Q71 -40 0 8','url(#petal)',.94)
            for k in range(-3,4):line(f'M0 -5Q{k*15} -56 0 -141',W,1.7,.37)
            end()
        for i in range(24):e(U(-26,26),U(-43,-23),3,5,G)
        for j in range(-3,4):
            gr(0,0,.75,j*28);path('M0 8Q-58 -22 0 -66Q66 -39 0 8','url(#petal)');end()
        end()
    gr(1067,263,1.3,-23)
    for i in [-1,1]:
        for j in [-1,1]:
            leaf(0,0,74*i,22*j,19,W,.87)
            for k in range(3):leaf(0,0,74*i,22*j,1.1,I,.7,k*5-3)
    l(0,-12,0,56,V,4);e(0,-14,6,5,I);end()
def plum(x,y,s,colors):
    gr(x,y,s)
    for q in range(5):
        u=v=0;d=U(-2.94,-1.75)
        for j in range(10):
            X=u+cos(d)*U(31,85);Y=v+sin(d)*U(31,75)
            l(u,v,X,Y,I,2+(11-j)**1.4)
            l(u,v,X,Y,W,1.7,.57)
            if j>1:
                t=d+C([-1,1])*U(.32,1.42);dx=cos(t)*U(74,150);dy=sin(t)*U(65,142)
                leaf(X,Y,X+dx,Y+dy,6-j*.35,I,1,4)
                for k in range(7):
                    f=U(.27,1);flower(X+dx*f+U(-17,17),Y+dy*f+U(-12,12),U(.23,.98),colors)
            u=X;v=Y;d+=U(-.57,.57)
    end()
def courtyard():
    ridges(698)
    house(1174,659,1.24,True)
    path('M0 835L800 579L980 224L1604 16V915H0Z','#efeadd')
    a('<clipPath id="door"><circle cx="1195" cy="548" r="250"/></clipPath><g clip-path="url(#door)">')
    box(895,254,631,650,'url(#sky)')
    tree(1330,653,313,jade,True)
    house(1174,659,1.24,True)
    path('M843 692Q1197 606 1503 697V903H811',W)
    for k in range(8):e(1168+sin(k)*23,671+k*16,39+k*8,6,'#97a4a6')
    end()
    a('<circle cx="1195" cy="548" r="250" stroke="#354b4b" stroke-width="27" fill="none"/>')
    for k in range(94):
        d=k*pi/47;l(1195+238*cos(d),548+238*sin(d),1195+262*cos(d),548+262*sin(d),W,1.5,.63)
    line('M0 835L800 579L980 224L1604 16',I,32)
    for x in range(0,1600,14):
        y=835-x*.32 if x<800 else (579-(x-800)*1.972 if x<980 else 224-(x-980)/3)
        e(x,y,8,8,"#607073");e(x,y-12,7,4,W)
    path('M0 838Q776 696 1156 839Q1444 746 1630 754V905H0',W)
    plum(1641,768,1.28,[V,'#dc5360','#d52740']);rocks(1540,864,128)
    for k in range(411):e(U(7,1610),U(0,900),U(1,4),2,W,.73)
    end()
def falls():
    ridges(661)
    hill([(528,802),(630,758),(790,584),(892,463),(1003,238),(1087,244),(1176,336),(1272,330),(1394,137),(1517,80),(1618,-28)],797,'#447472',1,False,.34)
    for k in range(12):tree(1181+k*14,345,U(48,118),jade,True)
    for j in range(63):
        x=U(1142,1294);X=x+U(-63,16)
        path('M'+pt(x,336)+'C'+pt(x+32,498)+' '+pt(X-43,513)+' '+pt(X+2,801)+'h'+n(U(2,25))+'Q'+pt(X-21,564)+' '+pt(x+U(3,36),344),W,.34)
    hill([(480,799),(630,784),(790,672),(955,548),(1108,466),(1150,761)],797,'#235250')
    hill([(1263,775),(1341,467),(1514,319),(1630,318)],798,'#1a4543',1,False)
    for x in [1046,1353,1449,1511]:tree(x,535,187,jade,True)
    lake(782)
    for j in range(94):e(U(1087,1333),U(721,794),U(16,80),U(12,36),W,.26)
    rocks(1457,907,183);rocks(249,943,154);birds(966,269,1,6)
def eaves():
    sun(1036,304,118,'#f7925a');ridges(747)
    for j in range(18):house(j*98,857,U(.53,1.13))
    hill([(-16,811),(343,772),(729,849),(1059,663),(1612,627)],940,'#526259',1,False)
    for j in range(7):tree(j*181,944,U(147,246),maple)
    box(1410,287,210,638,'#8e241f')
    for i in range(6):
        x=1454+i*31;box(x,402,21,506,I);box(x+4,408,14,497,G)
        for j in range(16):l(x,412+j*31,x+22,412+j*31,I,7)
    path('M928 194Q1134 402 1612 -45V436Q1091 413 928 194',I)
    for i in range(7):line(f'M{941+i*16} {212+i*15}Q1163 {360+i*11} 1630 {222+i*33}',C([V,G,'#306053']),13)
    path('M907 142Q1138 376 1614 -129V216Q1072 403 907 142','#986036')
    for j in range(46):
        t=j/45;x=917+476*t+221*t*t;y=160+445*t-725*t*t
        X=932+482*t+204*t*t;Y=183+470*t-443*t*t
        line('M'+pt(x,y)+'Q'+pt(X-5,Y-51*t)+' '+pt(X,Y),'#d69148',13)
        l(x,y,X,Y,G,3);e(X,Y,9,8,'#744226');e(X,Y,4,4,G)
    line('M900 114Q1138 380 1620 -159',I,12)
    l(1115,301,1115,466,I,4)
    for y in [332,345,358]:e(1115,y,7,7,V)
    path('M1057 473Q1082 451 1086 399Q1115 355 1144 399Q1148 451 1173 473Z','url(#tile)')
    for y in [399,421,456]:l(1085,y,1145,y,G,3)
    e(1115,472,58,9,I);e(1115,478,12,14,G);l(1115,463,1101,551,I,3)
    path('M1101 526Q1053 555 1039 628Q1070 607 1102 639Q1123 579 1101 526',V)
    birds(911,468,1.35,5);end()
def koi():
    end()
    for j in range(16):
        x=U(910,1605);y=U(79,924);r=U(16,131)
        for k in range(3):a(f'<ellipse cx="{x}" cy="{y}" rx="{r+k*9}" ry="{r*.7+k*7}" stroke="#fffbdd" opacity=".65" stroke-width="2.5" fill="none"/>')
    for j in range(25):
        x=U(-34,1610);y=U(768,1093)
        for k in range(6):leaf(x,y,x+U(-199,14),y-U(56,205),U(4,13),C(jade),.41,-88)
    for x,y,s,r,c in [(1061,315,1.21,-25,V),(1393,548,1.06,145,I)]:
        gr(x,y,s,r)
        for side in [-1,1]:
            for j in range(14):leaf(side*36,-15,side*(79+j),-13+j*6,12,c,.54,side*25)
            for j in range(15):leaf(61,155,78+61*side+j,253-11*side-j*4,11,c,.54,side*31)
        path('M-8 -139Q-75 -111 -52 -15Q-38 56 39 103Q66 126 57 170Q84 138 64 72Q47 10 50 -59Q41 -136 -8 -139',W)
        path('M-35 -119Q-25 -150 15 -124Q51 -110 29 -58Q-31 -38 -35 -119 M-53 -38Q1 -84 8 -36T61 57Q27 96 -14 51Q-47 26 -53 -38 M38 96Q62 79 72 110L61 165Q65 132 38 96',c)
        for j in range(-4,6):
            for i in range(-3,4):
                u=j*15;v=i*11+max(0,j*9)
                line('M'+pt(v,u)+'q5 13 11 0','#ca9958',1.9,.48)
        for k in [-1,1]:
            e(k*38,-97,5,6,I);e(k*38,-99,2,2,W);line('M0 -133q'+pt(k*54,-29)+' '+pt(k*65,33),c,1.6)
        end()
    for j in range(24):
        x=U(767,1627);y=U(41,919) if x>879 else U(638,875)
        gr(x,y,U(.4,1.1),U(-90,90))
        for i in range(-3,4):leaf(0,0,27*sin(i*.61),-27*cos(i*.61),11,C(maple))
        l(0,0,0,22,V,1.4);end()
def lights():
    ridges(663)
    for j in range(19):
        x=j*95
        house(x,679,U(.41,.77),True)
    pavilion(1274,651,1.18)
    for j in range(100):
        x=U(844,1626);y=U(1,576);s=U(.032,.22)
        gr(x,y,s,U(-22,22));e(0,0,170,170,"url(#glow)");path("M-30 53L-46 -50Q0 -66 47 -50L30 53Z","url(#red)");e(0,47,27,9,G);end()
    lake(680,1274)
    boat(657,741,.6,True)
    for x,y,s,r in [(948,396,.43,6),(1362,284,.66,-8),(1077,213,.6,12),(1518,602,.9,-9),(1164,534,1.46,4)]:
        gr(x,y,s,r)
        e(0,0,200,200,'url(#glow)')
        path('M-45 62Q-72 -57 -61 -71Q-8 -87 61 -71Q72 -42 45 62Q0 83 -45 62','url(#red)')
        path('M-41 60Q-49 24 -46 -69L20 -74L21 67',G,.55)
        for i in range(8):l(-54+i*15,-69,-43+i*12,62,G,1.4,.56)
        e(0,63,44,9,W);e(0,52,25,26,'url(#glow)');end()
    for j in range(14):grass(U(1240,1637),938,U(128,295),I)
def dunes():
    sun(1258,268,132,W)
    hill([(-8,668),(323,582),(548,672),(856,533),(1004,504),(1215,449),(1450,345),(1620,414)],831,'#855654',.63)
    path('M-9 684Q892 810 1630 443V928H0','#edaa63')
    path('M0 698Q942 775 1640 475V910H0','#ca7241')
    path('M0 610C613 583 849 870 1620 709V913H0','#f7c579')
    for i in range(145):
        x=U(-98,1654);y=U(821,978)
        line('M'+pt(x,y)+ 'q117 -19 236 8','#994729',U(.6,2),.29)
    birds(976,384,.9,4)
    for x,y,s in [(900,714,.52),(1047,704,.78),(1261,687,1.12),(1530,633,1.27)]:
        gr(x,y,s,-5)
        e(22,2,119,7,'#663a33',.61)
        for i in [-1,1]:
            for j in [-1,1]:
                line('M'+pt(39*i,-77)+'q'+pt(11*j,51)+' '+pt(28*j,77)+'h-11','#563330',9)
        path('M-109 -119Q-110 -154 -90 -147Q-69 -144 -77 -107Q-56 -66 -43 -120Q-31 -168 -4 -121Q4 -114 21 -138Q38 -155 59 -113Q79 -49 8 -57Q-75 -50 -95 -91L-99 -122Z','#563330')
        e(-102,-140,18,9,'#563330')
        box(-29,-124,66,50,V);box(-23,-119,55,38,G);box(-19,-114,48,29,V)
        for j in range(7):l(-19+8*j,-87,-19+8*j,-65,G,2)
        l(51,-103,80,-46,I,4)
        end()
    end()
def farm():
    sun(1190,267,82,'#f5ba61');ridges(679)
    hill([(650,778),(919,631),(1264,508),(1621,324)],839,'#658753',1,False)
    for j in range(10):tree(1012+66*j,569-j*9,U(70,178))
    house(1296,548,.85);house(1110,569,.61)
    for k in range(12):
        y=552+k*33
        x=1172-96*k+sin(k*.83)*216
        s='M1650 '+n(y-38)+' C'+pt(1289,y+40)+' '+pt(x-421,y-44)+' '+pt(x,y+41)+'S'+pt(1612,y+102)+' 1620 1022'
        path(s,C(['#779e60','#baac52','#b5c965','#d9be69']))
        line(s,'#657647',21);line(s,'#d6e2ac',11);line(s,W,3)
    hill([(-8,691),(284,645),(529,749),(796,851),(964,934)],943,'#91a448',1,False,.06)
    for j in range(24):grass(U(-82,1600),945,U(76,158),C(['#788d43','#bb8c32','#e0b440']))
    birds(1050,413,.92,6);end()
def rockgarden():
    ridges(706)
    path('M0 657Q478 683 923 559T1609 319L1609 916H0',W)
    line('M0 657Q478 683 923 559T1609 319',I,17)
    a('<clipPath id="lattice"><path d="M1021 401V178H1091V109H1330V178H1399V401H1330V471H1091V401Z"/></clipPath>')
    box(965,0,635,719,"#eee5ce")
    box(941,0,24,565,"#624938");box(957,0,6,559,G)
    for i in [948,960]:l(i,0,i,570,I,3)
    a('<g clip-path="url(#lattice)">');box(975,0,560,609,'#405859')
    for k in range(18):
        l(763+k*52,45,1162+k*52,501,G,6);l(763+k*52,501,1162+k*52,45,G,6)
    end()
    for x,y,s in [(1102,763,.86),(1369,799,1.28),(1574,877,.64)]:
        gr(x,y,s)
        shape='M-134 0L-63 -139L-113 -217L-8 -267L-56 -347L42 -429L106 -383L80 -300L110 -249L39 -176L85 -89L147 3Z M-14 -224Q32 -291 52 -237Q20 -157 -14 -224 M-25 -141Q-45 -48 -2 -100Z'
        a(f'<path d="{shape}" fill="#43666a" fill-rule="evenodd"/>')
        for j in range(80):
            Y=U(-378,-29);X=sin(Y*.031)*38+U(-19,30)
            if -266<Y<-165 or -144<Y<-89:continue
            leaf(X,Y,X+U(-13,33),Y-42,U(2,19),C([W,I]),.31)
        end()
    for j in range(15):
        x=U(812,1691);y=U(583,893)
        line('M'+pt(x,y)+'q-73 122 92 332',I,6)
        for i in range(10):leaf(x,y+74,x+U(-145,166),y+U(0,175),U(15,56),C(jade),.88,U(-52,46))
        for k in range(6):flower(x+U(-39,39),y+U(-27,27),U(1,3),['#b83b57','#f58987','#fddbb5',W])
    for j in range(11):grass(U(0,854),921,U(102,187),C(jade))
    end()
def mill():
    ridges(663);birds(934,332,1,6)
    hill([(639,700),(860,629),(1080,566),(1303,547),(1620,282)],719,'#618466')
    for k in range(7):tree(1301+k*65,584,U(211,353))
    house(1402,616,1.54);house(1013,653,.64)
    rocks(982,680,112);rocks(1546,678,142)
    gr(1225,530,1)
    for k in range(30):
        gr(0,0,1,k*12)
        l(0,0,0,-206,'#513628',9);l(2,0,2,-206,'#d09757',2)
        box(-9,-222,32,23,'#74472e');box(-7,-221,32,6,G);end()
    for r in [166,201]:
        for w,c in [(19,'#533523'),(7,'#b8874b')]:a(f'<circle r="{r}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    end()
    lake(707)
    l(1225,527,1344,769,I,23);l(1225,527,1131,771,I,19)
    rocks(1254,817,129)
    for r,c in [(41,I),(34,'#996d42'),(21,I),(12,'#c7a151')]:e(1225,530,r,r,c)
    for k in range(80):e(U(1063,1382),U(706,774),U(1,30),U(1,7),W,.47)
    rocks(1518,900,154)
    for j in range(14):grass(U(0,514),940,U(64,206),C(jade))
scenes=[
(karst,'漓江一叶丹帆','青绿 山水 远行 东风破','e2edda fff0d6 407472'),
(bridge,'月过石拱桥','月夜 水乡 柳树 月光 千里之外','10243e 426882 132837'),
(autumn,'层林托古塔','深秋 红枫 古寺 落日 枫','f7ddae f3d8b7 916a4a'),
(bamboo,'竹径红衣','竹林 纸伞 春雨 古风 兰亭序','deecdf e8edce 537a5c'),
(fishlights,'苇岸点渔灯','夜曲 夜晚 星光 萤火虫 星晴','10223e 2c5371 0c2740'),
(canal,'粉墙听雨','江南 细雨 小船 青花瓷','d7e4e4 f6ecdf 687d82'),
(pavilion_scene,'曲水亭边','湖心亭 日落 兰亭序 古风','f6e2c3 ffe6bd 657e70'),
(cranes,'松岭鹤归','仙鹤 松树 云海 东方','efeee6 ecdac2 809799'),
(pond,'小荷初绽','夏天 蜻蜓 荷花 花海','d5ede0 f2efce 488679'),
(courtyard,'一院梅香','冬季 梅花 雪院 发如雪','dfe8f1 f3f4ed 7a929f'),
(falls,'千尺飞泉','山谷 瀑布 流水 青山 霍元甲','d4e8e4 f3f2db 5f9392'),
(eaves,'金檐听风','古城 铜铃 秋日 风 菊花台','ecd2aa f6cba0 977046'),
(koi,'锦鳞逐叶','池水 锦鲤 红叶 游鱼','cae6df 96ccbe 549689'),
(lights,'上元灯如愿','灯火 天灯 江南 祈愿','172342 544965 1c2440'),
(dunes,'驼铃越黄沙','沙漠 驼队 远行 丝绸之路','f4d598 ffbe7a b4663c'),
(farm,'梯田流金','稻香 丰收 村庄 田野','e3efdc ffe7ba 8f9959'),
(rockgarden,'花窗映牡丹','庭院 牡丹 古典 园林 花海','f0e3ca e9e7db 8a987c'),
(mill,'水车转春溪','乡间 小溪 老家 稻香','daebd5 f2edcb 6a967a')]
if __name__=='__main__':
    index=[]
    for i,(fn,title,tags,pal) in enumerate(scenes):
        random.seed(i)
        parts=[];a=parts.append
        init(*['#'+v for v in pal.split()]);fn();finish()
        (out/f'{i:02}.svg').write_text(''.join(parts),encoding='utf-8')
        index.append(dict(title=title,tone='dark' if i in [1,4,13] else 'light',tags=tags))
    (out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8')
