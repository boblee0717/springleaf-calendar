"""Eighteen little European journeys, drawn as self-contained vector posters."""
from pathlib import Path
import math as m, random, json
out=Path('build/art/euro')
out.mkdir(parents=True,exist_ok=True)
index=[]
r=random.uniform
pick=random.choice
ink='233846'; cream='fff0cf'; gold='ffbe54'; rust='ad4f39'; coral='e5734b'; blue='347c91'; leaf='406654'
def c(x):return x if x.startswith(('url','none')) else '#'+x
def add(s):a.append(s)
def shape(kind,s,f,o=1,b='none',w=1):
    add(f'<{kind} {s} fill="{c(f)}" opacity="{o}" stroke="{c(b)}" stroke-width="{w}"/>')
def P(d,f,o=1,b='none',w=1):shape('path',f'd="{d}"',f,o,b,w)
def L(d,b,w=2,o=1):P(d,'none',o,b,w)
def R(x,y,l,h,f,o=1,t=0):shape('rect',f'x="{x}" y="{y}" width="{l}" height="{h}" rx="{t}"',f,o)
def E(x,y,l,h,f,o=1,ang=0):shape('ellipse',f'cx="{x}" cy="{y}" rx="{l}" ry="{h}" transform="rotate({ang} {x} {y})"',f,o)
def D(x,y,l,f,o=1):E(x,y,l,l,f,o)
def G(x=0,y=0,s=1,t=1,ang=0,alpha=1):add(f'<g transform="translate({x} {y}) rotate({ang}) scale({s} {s if t==1 else t})" opacity="{alpha}">')
def end():add('</g>')
def grad(n,*colors,hor=False):
    add(f'<linearGradient id="{n}" x2="{int(hor)}" y2="{int(not hor)}">'+''.join(f'<stop offset="{i/(len(colors)-1)}" stop-color="#{k}"/>' for i,k in enumerate(colors))+'</linearGradient>')
    return 'url(#'+n+')'
def start(title,tags,sky,glow,base,sun=None,night=False):
    global a,nt
    a=[];nt=night
    random.seed(len(index)+1973)
    index.append(dict(title=title,tone='dark' if night else 'light',tags=tags))
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round">')
    R(0,0,1600,900,grad('air',sky,glow,base))
    if sun:
        x,y,z=sun
        for i in range(14):D(x,y,z*(1+i*.15),'ffeab9',.023)
        D(x,y,z,'fff4cc' if nt else 'fffada',.96)
    for i in range(42):
        x=r(-300,1600);y=r(10,580)
        if x<850 and y<545:continue
        G(x,y,r(.4,2),r(.25,1),r(-7,4),.07 if nt else .25)
        P('M-150 0 Q-85 -3 -80 -7 Q-57 -20 -43 -14 Q-17 -62 26 -24 Q53 -27 54 -12 Q70 -11 78 -6 L148 -1 Q41 3 -150 0',cream)
        end()
    if nt:
        for _ in range(230):
            x,y=r(0,1600),r(0,550);D(x,y,r(.6,2.1),cream,r(.14,.45) if x<840 else r(.4,1))
def finish():
    for i in range(1850):
        x,y=round(r(0,1600)),round(r(0,900))
        L(f'M{x} {y}l{pick([1,2,3,4,7,9])} -1',pick(['ffffff','201728']),r(.5,2),.045 if y<550 else .085)
    add('</svg>')
    (out/f'{len(index)-1:02d}.svg').write_text(''.join(a))
def arch(x,y,w,h,f,o=1):
    P(f'M{x} {y+h}v{-h+w/2}a{w/2} {w/2} 0 0 1 {w} 0V{y+h}Z',f,o)
def hills(y,col,height=80):
    d=f'M-10 920 V{y}'
    for x in range(0,1700,95):
        yy=y-r(.1,1)*height*(.42 if x<850 else 1)
        d+=f'Q{x+24} {yy+r(-24,12)} {x+95} {yy}'
    P(d+'V920Z',col)
def town(y,col,h=68):
    for x in range(-20,1600,27):
        w=r(25,64);t=y-r(.2,1)*h
        R(x,t,w,y+15-t,col);R(x+6,t-10,5,14,col)
        P(f'M{x} {t}l{w*.6} -10 {w*.4} 10Z',col)
        for j in range(3):
            R(x+j*10+4,t+6,4,6,cream,r(.07,.5))
    R(0,y,1600,920-y,col)
def water(y,top,bot):
    R(0,y,1600,920-y,grad('water',top,bot))
    for i in range(375):
        x,t=r(0,1600),r(y,910)
        E(x,t,r(4,62),r(.6,2.8),pick([ink,cream,cream]),r(.06,.32))
def refl(x,y,w,col):
    for i in range(58):
        t=r(y,900);E(r(x-w,x+w),t,r(3,44),r(.8,3.5),col,r(.16,.7))
def birds(x,y,sz=1,col=ink,n=6):
    for i in range(n):
        G(x+r(-70,70),y+r(-45,50),r(.45,1.3)*sz,1,r(-28,22))
        P('M-15 -6Q-5 -7 0 0Q5 -9 17 -8 Q7 -6 0 4Q-7 -4 -15 -6',col);end()
def tree(x,y,s=1,pal=('25494c','407060','75985b','b0b857')):
    G(x,y,s)
    L('M0 0Q-5 -72 3 -140 M0 -25L-30 -93 M0 -46L37 -113','65493e',6)
    for i in range(95):
        z=r(-1,1);t=r(-1,1)*(1-z*z)**.5
        E(t*58,-118+z*61,r(5,24),r(5,20),pick(pal[:2] if z+t>.28 else pal[1:]),r(.65,1),r(-70,60))
    for i in range(70):
        E(r(-58,52),r(-177,-84),r(2,6),2,pick(pal),.72,r(-75,65))
    end()
def flowers(x,y,w,h,pal=('ffb252','cf4055','ffe1c9','e87860'),size=1):
    for i in range(int(w/3)):
        X=x+r(0,w);Y=y+r(-h,h)
        E(X,Y,16*size,6*size,pick([leaf,'72935c','264e48']),1,r(-75,70))
        if i%2:continue
        k=pick(pal);s=r(2,6)*size
        for j in range(5):D(X+s*m.sin(j*1.256),Y+s*m.cos(j*1.256),s,k)
        D(X,Y,s*.51,cream)
def house(x,y,w,h,col,roof=rust,win=ink,kind=0,rows=3,cols=3):
    G(x,y, w/120,h/200)
    R(0,-200,120,200,col)
    R(90,-200,30,200,ink,.14)
    R(76,-245,12,46,roof)
    if kind==1:
        P('M0 -200L60 -278 120 -200Z',col)
        L('M-4 -199L60 -278 124 -199',roof,7);D(60,-228,10,win);D(60,-228,7,cream,.4)
    elif kind==2:
        P('M0 -200v-13h15v-18h15v-16h15v-17h30v17h15v16h15v18h15v13Z',col)
        R(52,-248,16,24,win);R(41,-267,38,6,roof)
    else:
        P('M-6 -198L14 -236H100L126 -198Z',roof)
        for j in range(3):R(20+30*j,-220,12,19,col);R(22+30*j,-217,8,12,win)
    R(-2,-201,124,6,cream,.7);R(0,-195,120,6,ink,.25)
    for j in range(rows):
        t=-178+j*(173/rows)
        for i in range(cols):
            z=120/cols*(i+.5)-9
            R(z-3,t-3,24,39,cream,.56)
            R(z,t,18,34,pick([gold,cream,'ffc478',win]) if nt else win)
            R(z+8,t,2,34,col);R(z,t+11,18,2,col)
            R(z-5,t+35,28,4,cream,.7)
            if j==1 and i%2==0:
                R(z-5,t+24,28,11,ink,.25);R(z-5,t+24,28,2,ink)
                for u in range(6):R(z-5+5*u,t+24,1,11,ink)
    R(0,-9,120,9,ink,.27);end()
def people(x,y,s=1,col=rust,hat=False):
    G(x,y,s)
    E(0,0,18,3,ink,.19)
    L('M-4 -26L-6 -14 -12 -2h-3M5 -26L8 -15 9 -2h-3',ink,5)
    D(-1,-57,7,'dc9166')
    P('M-9 -54 Q-11 -69 3 -65 Q11 -63 7 -49L-3 -50L-5 -57Z',ink)
    P('M-12 -18L-8 -45Q-3 -52 7 -48L14 -20Z',col)
    L('M-2 -43L-6 -33 -12 -28',ink,3,.6)
    L('M-7 -49L6 -47 19 -52',gold,3)
    if hat:E(-3,-64,12,3,coral);D(-1,-66,6,coral)
    end()
def lamp(x,y,s=1):
    G(x,y,s)
    R(-10,-18,20,18,ink);R(-6,-64,12,49,ink);R(-3,-182,6,134,ink)
    P('M-15 -204H15L10 -165H-10Z',gold,1,ink,4)
    L('M0 -206V-165',ink,2)
    P('M-22 -204L0 -222 22 -204Z',ink);D(0,-222,4,ink)
    if nt:
        for i in range(5):D(0,-185,i*14+12,gold,.08)
    end()
def sail(x,y,s=1):
    G(x,y,s)
    P('M-63 -10L60 -13 41 0H-38Z',ink);L('M-51 -7H48',coral,3)
    L('M0 -10V-174',ink,3);P('M-4 -164Q-21 -88 -63 -21L-5 -27Z',cream)
    P('M6 -145L52 -28L6 -24Z','ffe2ac')
    P('M1 -174L-29 -166L0 -161Z',coral)
    E(0,6,65,3,cream,.45);end()
def bridge(y,col,n=4,th=40):
    w=1680/n
    for i in range(n):
        x=-40+i*w
        P(f'M{x} {y}h{w+1}v{th+140}h-20C{x+w-22} {y+th-15} {x+22} {y+th-15} {x+20} {y+th+140}H{x}Z',col)
    R(0,y-7,1600,9,cream,.7)
    for x in range(0,1600,23):R(x,y-24,5,24,col)
    R(0,y-24,1600,5,col)
def pavement(y,col):
    R(0,y,1600,920-y,col)
    for i in range(185):
        x=r(0,1600);t=r(y,900);E(x,t,r(3,38),r(.6,3.5),pick([cream,ink]),r(.055,.23))
def wheel(x,y,l,col=ink):
    D(x,y,l+3,col);D(x,y,l,cream);D(x,y,l*.67,ink);D(x,y,l*.4,'b5bcc2')
# Seine
start('塞纳河的杏色晨光','巴黎 塔 桥 河岸 相遇 告白气球','ead8cd','ffe4bd','f4a883',(1013,329,134))
hills(644,'d99985');town(666,'ad7874')
water(664,'f6b987','9f6472');refl(1032,668,100,cream)
G(1190,86)
iron='563f48'
for side in [-1,1]:
    G(0,0,side,1.00001)
    L('M0 17Q0 350 208 564 M0 70Q4 390 144 566',iron,10)
    def leg(t):return ((t**2.64)*210+3,t*547+17)
    for j in range(1,34):
        u,v=leg(j/34);b,h=leg((j+1)/34)
        L(f'M{u} {v}L{b*.64} {h}H{b}L{u*.64} {v}',iron,3)
    L('M0 471Q109 466 140 566',iron,14)
    L('M0 483Q101 474 132 566',iron,3)
    for x in range(6,120,8):L(f'M{x} 436v{32+x*x/370}',iron,3)
    end()
L('M0 -37V45',iron,5)
for y,z in [(25,15),(316,66),(436,136)]:
    R(-z,y,z*2,17,iron);R(-z-4,y-4,2*z+8,4,iron)
    for x in range(-z,z,7):R(x,y+4,3,6,gold,.7)
end()
for i in range(20):tree(80*i,688,r(.24,.45),('753f42','98474c','c75646','ef984f'))
bridge(655,'784b50',4)
for x in range(12,1610,175):lamp(x,654,.37)
birds(909,413,.85,iron)
P('M460 900L1600 727V900Z',iron)
L('M490 900L1600 734',cream,5)
people(1240,813,1.33,coral,True);people(1273,810,1.48,ink)
for x,y,s in [(1457,786,1.67),(1003,855,.97),(778,889,.75)]:lamp(x,y,s)
tree(1620,729,2.16,('663441','9c454d','c95f47','ee9549'))
finish()
# Venice
start('贡多拉摇过暮色','威尼斯 船 水城 夜曲 浪漫','2c345e','644f86','eb867e',(971,303,78),True)
town(639,'725776');water(636,'bb728e','223664');refl(970,636,82,'ffb679')
for j in range(5):
    x=962+j*126;y=620+j*23
    house(x,y,132,203+j*36,pick(['e98965','ffbe82','b7615d']),ink,ink,0,3,3);refl(x+60,y,38,gold)
G(1180,418)
R(-39,-177,78,405,'b85346');R(5,-177,34,405,'7c4253')
R(-47,-226,94,57,cream);R(-51,-180,102,11,'eda876')
for x in range(-39,38,20):arch(x,-215,14,32,ink)
P('M-48 -225H48L30 -248H-30Z','ffb166');P('M-29 -248L0 -360 29 -248Z','29526a');D(0,-361,6,gold);end()
for x,y in [(1460,800),(1540,871)]:
    R(x,y-345,28,345,cream)
    for j in range(8):P(f'M{x} {y-42*j-21}l28 -18v21l-28 18Z','be4945')
    R(x+15,y-345,13,345,ink,.33);D(x+14,y-351,19,gold)
G(1073,803,1.1)
E(0,-4,237,12,ink,.6)
people(160,-20,1.61,cream,True)
L('M148 -87L245 10','cf8b57',5)
P('M-234 -112Q-183 -3 -70 -51Q-17 -128 36 -52Q155 -28 211 -79Q197 -14 122 -7H-132Q-223 -19 -234 -112',ink)
L('M-223 -73Q-186 -8 27 -33Q164 -26 207 -67',gold,4)
L('M-230 -79L-238 -114Q-240 -136 -251 -137M-234 -107h-14M-233 -99h-13M-231 -91h-13',cream,5)
for x in [-54,27]:R(x,-62,19,24,rust)
end()
for j in range(4):sail(193+j*123,672+j*7,.25+j*.054)
finish()
# London
start('搭上伦敦的红巴士','伦敦 英伦 雨天 钟楼 车站','c2d5df','eee4da','e8af93',(1381,343,120))
town(656,'99878a');water(647,'ebbd99','8c8791')
G(1142,655)
R(-64,-371,128,371,'ac7248');R(20,-374,44,374,'76504a')
for x in range(-56,61,16):
    R(x,-334,7,320,'ffcd80');R(x,-315,3,296,'704043')
R(-75,-441,150,130,'a06b4e')
R(-69,-432,138,110,'bf915e')
D(0,-377,55,ink);D(0,-377,48,cream)
for j in range(12):
    G(0,-377,1,1,j*30);R(-2,-44,4,8,ink);end()
L('M-22 -394L0 -377 13 -409',ink,5)
P('M-83 -435L-42 -506H42L83 -435Z',ink)
R(-40,-536,80,35,'c68b53')
for x in range(-32,40,12):R(x,-533,5,29,ink)
P('M-48 -535L0 -620 48 -535Z',ink)
for x in [-60,-35,0,35,60]:
    y=-450 if abs(x)>40 else (-615 if x==0 else -535)
    L(f'M{x} {y}v-24','71503b',4);D(x,y-24,4,gold)
for y in [-445,-321,-284,-140]:R(-73,y,146,9,'efb061')
end()
for x in range(0,1100,77):
    G(x,654,.87)
    R(0,-63,92,64,'866250');P('M0 -60L12 -100H78L92 -60Z','715257')
    if x%3==0:P('M-7 -70V-135L5 -168 20 -135V-70Z','765146')
    for j in range(6):arch(j*15,-57,9,52,'ffbc69')
    end()
pavement(733,'5a6875');refl(1103,748,151,'dd6d50');refl(1378,749,62,cream)
for x in range(0,1600,315):lamp(x,752,.77)
G(1114,797,1.18)
E(0,0,200,13,ink,.49)
for x in [-110,123]:wheel(x,-17,26)
R(-192,-211,378,185,'c93632',1,18);R(-192,-124,374,8,'ffb564')
for j in range(8):
    for y in [-197,-105]:
        z=-182+j*46
        R(z,y,39,57,ink,1,5);R(z+4,y+5,32,41,'567285',1,3)
        P(f'M{z+4} {y+5}h29l-29 33Z',cream,.33)
        if j%4!=2 or y==-105:D(z+16,y+29,7,ink);E(z+17,y+43,11,8,ink)
R(-192,-57,76,33,'c93632',1,5)
R(-179,-49,28,24,ink,1,4);D(-182,-37,6,cream);D(-142,-37,6,cream)
R(-197,-25,84,6,ink);end()
people(1424,858,1.75,gold)
P('M1332 728Q1419 615 1518 727Q1475 711 1453 730Q1415 714 1385 731Q1361 717 1332 728','bd373b')
L('M1426 718v65',ink,4)
finish()
# Prague
start('老城广场的初雪','布拉格广场 教堂 雪 冬天','253754','455075','df8472',(1170,225,97),True)
town(664,'584c65')
for x in (1010,1323):
    G(x,648)
    R(-58,-306,116,308,'714855');R(-51,-330,75,330,'a9604f')
    for i in [-36,0,36]:
        arch(i-11,-294,22,69,ink);arch(i-7,-284,13,55,gold)
    P('M-66 -316L0 -527 66 -316Z','26253f')
    P('M-7 -501L-54 -318H-26Z','668098')
    for u in [-52,-27,0,27,52]:
        y=-329 if abs(u)==52 else -419 if u else -502
        P(f'M{u-12} {y+19}v-34l12 -54 12 54v34Z',ink)
        D(u,y-70,5,gold);R(u-3,y-11,6,16,cream)
    L('M-62 -309H62M-58 -204H58','f8dbc4',6);end()
P('M1050 607V417L1166 294 1280 417V607Z','92574f')
L('M1052 418L1166 294 1280 418',cream,6)
D(1166,387,32,'462f45');D(1166,387,23,'ffc373')
for x in range(1080,1250,34):arch(x,442,19,82,ink);arch(x+5,456,9,63,gold)
for i in range(15):
    x=i*118;h=r(73,122) if x<860 else r(112,178)
    house(x,687,119,h,pick(['cb8159','93555c','a07167']),ink,ink,1,2)
pavement(684,'c0bed2')
for x in [99,363,643,940,1468]:lamp(x,721,1.06)
for x in [983,1043,1125,1318,1388,535,645,345,109,853]:
    people(x,r(715,780),r(.76,1.41),pick([rust,blue,ink,'b33833']),True)
G(1270,819)
R(-13,-98,26,98,'6a453c')
for j in range(6):
    w=142-j*19;y=-33-j*54
    P(f'M{-w} {y}l{w} {-w-54} {w} {w+54}Q0 {y+25} {-w} {y}',pick(['193849','295061']))
    for i in range(17):
        t=r(-.94,.94);D(t*w,y-r(0,47)*(1-abs(t)),r(2,5),pick([cream,gold,coral]))
    L(f'M{-w} {y}Q0 {y+25} {w} {y}',cream,4)
end()
for j in range(416):
    x,y=r(0,1600),r(0,910);D(x,y,r(.8,4),cream,.65 if y>565 or x>850 else .13)
finish()
# Rome
start('斗兽场边的小摩托','罗马 古城 骑行 意大利 阳光','9cd5dd','fff0cd','f2b063',(975,411,107))
hills(679,'b79676',149);town(665,'ac785c')
G(1240,691)
P('M-359 0V-284 Q-281 -437 -177 -493Q33 -565 174 -476L265 -301L400 -286V0Z','a05942')
for j in range(3):
    for i in range(-8,9):
        t=i*.167;x=398*m.sin(t);w=61*m.cos(t)
        y=-121*(j+1)+36*(1-m.cos(t))
        if j==2 and (i>4 or i<-5):continue
        if j==2:y-=42
        G(x,y,w/62,1.29 if j==2 else 1.01)
        R(-35,-8,70,134,'e69d61' if i<1 else 'cb7651')
        R(25,-3,10,124,'914b37');R(-31,-12,63,12,'f7c47d')
        arch(-24,11,48,101,'99472f');arch(-18,20,42,92,'522f32')
        R(-32,3,7,100,'ffce86');R(-37,5,14,9,'ffdd95');R(-37,104,14,9,'ffdd95')
        end()
for i in range(-5,5):
    x=i*52;y=-490+2*i*i
    R(x,y,56,71,'d98154');R(x+11,y+17,16,28,'734338')
    R(x,y-7,54,11,'f5bc72')
end()
pavement(681,'eab77b')
for x in [38,305,669,800,1559]:
    s=r(.5,1.16);L(f'M{x} 705q-27 -96 0 {-235*s}','694b3a',12)
    for i in range(28):E(x+r(-93,95)*s,705-235*s+r(-34,29),r(20,55)*s,r(18,43)*s,pick(['536743','6f7841','344d3a']))
birds(879,278)
G(1172,817,1.16);E(0,2,151,12,'874d40',.44)
for x in [-94,94]:wheel(x,-25,30)
P('M-148 -39Q-140 -108 -47 -104L-13 -52H43Q75 -83 56 -142H84L102 -61Q47 -65 42 -26H-146Z','32837c')
P('M55 -56Q110 -91 139 -36L71 -40Z','62b7a1');R(-130,-112,110,19,'633b31',1,10)
E(-83,-62,46,28,'5aa994');L('M-119 -66h58M-117 -57h56',cream,4)
L('M37 -140H89M50 -139L30 -165',ink,6);D(30,-168,10,ink);D(83,-141,17,'24766f');D(89,-141,11,cream)
end();finish()
# Milan
start('米兰广场的白鸽','米兰 教堂 广场 白鸽 风衣','b0d5ea','eff1ef','ffdfb6',(1290,206,116))
town(670,'b9a7a0')
for x in range(-20,1600,71):
    R(x,581,73,115,'b98a6e');arch(x+5,594,58,99,'6e575a');R(x,573,73,9,'ffdfa7')
def pinnacle(x,y,z):
    G(x,y,z)
    P('M-11 6V-67L0 -142 11 -67V6Z','fff5cf',1,'bca28e',2)
    P('M0 -132L11 -64V6H0Z','cba586')
    for v in range(6):R(-13,-12*v,26,4,cream)
    D(0,-144,3,'cc8c41');end()
G(1210,703)
for i in range(-3,4):
    h=286-abs(i)*43
    x=i*96
    G(x,0)
    R(-55,-h-55,110,h+56,'e8c3a4')
    P(f'M-53 {-h-49}L0 {-h-148} 53 {-h-49}Z',cream)
    pinnacle(0,-h-146,1.13 if i==0 else .64)
    for y in [-h-59,-119]:
        w=55 if i==0 else 40
        G(0,y)
        P(f'M{-w/2} 111V30Q{-w/2} 14 0 -14Q{w/2} 14 {w/2} 30V111Z','695359',1,cream,7)
        D(0,30,13,'ad7b67');L('M-8 43V103M8 43V103M0 17V103',cream,3)
        end()
    for u in [-47,47]:
        R(u-8,-h-55,17,h+55,cream);R(u+1,-h-55,4,h+55,'b48a7c')
        pinnacle(u,-h-51,1.06)
    for u in range(-40,45,13):arch(u,-h+66,9,29,cream)
    end()
end()
pavement(702,'d9b39a')
for x in range(-700,2900,272):L(f'M1000 703L{x} 920',cream,3,.4)
for j in range(19):people(r(105,1600),r(721,781),r(.49,.99),pick([ink,coral,blue]))
people(1294,871,2.65,'b73535',True)
for j in range(12):
    G(r(826,1129),r(462,804),r(.3,1.4),1,r(-30,30))
    P('M-24 11Q-39 -3 -37 -34Q-15 -27 -4 -6Q12 -38 41 -40Q24 -29 22 1L3 11 -23 21Z','fff9e7');D(18,1,7,cream);end()
finish()
# Lisbon
start('里斯本坡道电车','葡萄牙 电车 阳光 海边 回忆','94d6de','fff6d8','fbcd91')
hills(628,'97bfc0');water(632,'67adb1','478090')
for j in range(3):sail(151+j*183,690,.42)
P('M0 900L777 626 1600 590V900Z','b18670')
for j,x in enumerate([898,1001,1170,1400,1556]):
    house(x,642+19*j,120+j*46,202+102*j,['f5a74e','d98062','fff0be','76b5ad','dc633e'][j],rust,ink,0,4)
for x in [1250,1590]:L(f'M821 633Q1034 725 {x} 933',ink,10);L(f'M821 633Q1034 725 {x} 933',cream,3)
L('M610 563L1550 42M801 538L1580 323M866 513L1120 250 1600 125',ink,3)
G(1174,794,1.15,1.15,-5)
E(0,4,211,15,ink,.33)
P('M-151 -24L-234 -105V-294L-148 -355Z','b86931')
for j in range(4):R(-224+19*j,-282-j*12,14,102,'553e3c')
L('M0 -338L-107 -397 25 -471 106 -408 14 -341',ink,7)
R(-154,-347,311,345,ink,1,31)
R(-153,-327,309,290,'ffbf31',1,20)
R(-154,-333,310,175,cream,1,11)
for x in [-142,-47,48]:
    R(x,-309,88,131,'664138',1,8);R(x+6,-303,76,117,'2d4852')
    P(f'M{x+7} -301h70l-70 70Z','9ad0cd',.54);R(x,-282,82,7,'875139')
R(-153,-170,309,16,rust);R(-154,-54,310,14,rust)
D(0,-99,28,'784f39');D(0,-99,21,cream)
for x in [-130,130]:D(x,-74,10,rust)
L('M-126 -19H136',cream,5)
end();lamp(1500,809,1.55);people(1446,836,1.8,rust);flowers(0,868,395,48,size=1.52)
finish()
# Amsterdam
start('运河边的郁金香单车','阿姆斯特丹 自行车 花海 运河','f1dacc','fff3cc','f4c080',(1040,306,105))
town(638,'c69182');water(630,'dfbc90','6d9195')
for j,x in enumerate([851,976,1106,1242,1373,1502]):
    h=[246,312,291,352,265,304][j]
    house(x,641,128,h,pick(['95473c','b47754','5b4950','903c39']),ink,ink,2 if j%3 else 1,4)
    refl(x+70,642,39,'8c4a48')
bridge(620,'75434a',3,19)
pavement(803,'b37561')
for x in range(0,1600,50):R(x,699,5,119,ink)
R(0,689,1600,13,ink);R(0,780,1600,6,ink)
G(1195,735,1.16)
for x in [-152,152]:
    D(x,0,99,ink);D(x,0,91,'ffdeb3')
    D(x,0,87,'a77b68')
    for j in range(16):
        G(x,0,1,1,11.25*j);L('M-87 0H87',cream,1.3,.7);end()
    D(x,0,9,ink)
L('M-152 0L-72 -115H105L-17 0H-152L-72 -115M-91 -149L-17 0M152 0L89 -163','237871',11)
L('M-119 -151H-67M89 -159L66 -192H115',ink,12)
D(-17,0,23,ink);D(-17,0,16,cream);L('M-17 0L7 24H24',ink,6)
P('M111 -185H239L221 -107H132Z','be783e')
for j in range(7):L(f'M{113+j*3} {-181+j*11}H{236-j*3}',cream,2)
flowers(107,-190,131,21,size=1.33);end()
flowers(0,868,799,45,size=1.84);tree(81,812,1.14);birds(897,293,.7)
finish()
# Aegean
start('蓝顶教堂的海风','圣托里尼 希腊 海 爱情 蓝色','92d6e7','eaf7ee','fff1c7')
hills(631,'8ab5c3',112);water(619,'52bbc9','216485');sail(486,766,.95);sail(285,663,.27)
for x in range(850,1640,127):
    y=r(545,682);R(x,y,175,424,'fff6df',1,17);arch(x+28,y+32,39,80,blue)
R(1010,414,429,429,'fffbec',1,35);R(1318,422,124,425,'c4deea',1,23)
arch(1034,245,363,188,grad('dome','63c1e1','2177be','215ba1',hor=True))
R(1026,417,379,24,'245b9a',1,8)
L('M1216 256V168M1190 192H1242',cream,10)
for x in [1061,1177,1293]:
    arch(x,483,65,109,'a5cbda');arch(x+8,491,50,101,'225894')
R(877,386,126,310,cream,1,26);arch(877,287,126,132,cream);arch(897,315,86,110,'6793ab')
P('M905 398Q918 395 918 360Q943 326 963 361Q962 395 978 398Z','b78342');D(941,400,8,'754646')
P('M0 863L799 767 1210 664 1600 620V900H0Z','fffbed')
for i in range(9):
    x=843-i*59;y=669+i*30
    R(x,y,543,33,'92b5cb');R(x-8,y,554,10,'fff8e4')
P('M856 900Q1308 634 1600 632V900Z','fffbef')
for x,y,w in [(1206,806,410),(1440,687,183),(1356,866,267)]:flowers(x,y,w,45,('c52b61','ff6581','f72679','c01456'),1.84)
birds(889,219,1.2,'466d89')
finish()
# Barcelona
start('巴塞罗那的彩瓷屋顶','西班牙 巴塞罗那 马赛克 奇想','f8d6ae','fff7db','fcc486',(1057,269,132))
town(657,'ae8262');pavement(684,'e29568')
for i in range(6):house(i*161,686,164,r(65,88),pick(['d88059','ffc17d','fff4bd']),rust,ink,0,2,4)
P('M926 699V337Q957 117 1167 167Q1436 207 1500 104V699Z',grad('tiles','3d8988','8acad0','efd19b','e4945d'))
for i in range(480):
    x=r(935,1494);y=r(263,680)
    D(x,y,r(2,8),pick([cream,blue,'a7d444',coral]),.56)
P('M925 360Q957 140 1167 170Q1436 207 1502 95V204Q1422 326 1192 265Q1000 206 925 360','377e86')
for i in range(36):
    x=980+i*14;y=183+29*m.sin((x-1083)/114)
    for j in range(4):D(x,y+j*13,10,pick([blue,'49898e','b9bc67','d47e65']))
L('M925 360Q957 140 1167 170Q1436 207 1502 95',cream,15)
P('M999 308L1010 133Q974 99 1034 38Q1086 85 1064 130L1097 282Z','fff0c6');D(1034,46,12,coral)
for j in range(3):
    for i in range(4):
        G(1003+138*i,322+127*j+11*m.sin(i*3+j))
        arch(-42,0,84,98,'225065')
        L('M0 5V90M-42 43H42','adc4ad',5)
        P('M-60 52Q-34 73 0 57Q34 73 60 52L45 99Q0 115 -45 99Z',cream)
        for x in [-23,23]:E(x,80,16,8,'648687',1,x*.64)
        end()
for x in [887,1531]:tree(x,746,1.52)
lamp(1405,805,1.22);people(1158,796,1.7,ink);people(1200,799,1.59,rust)
flowers(0,884,865,26,size=1.72);finish()
# Cafe
start('左岸咖啡馆的约会','巴黎 咖啡 约会 浪漫 甜甜的','f5e8ce','ffe7c2','ebac88')
hills(639,'d8ad87');town(677,'b1806f',92);pavement(680,'bd8a70')
for x in [50,418,745]:lamp(x,697,.5)
tree(802,709,.72);birds(973,316,.57)
R(1218,0,400,732,'7b4835')
for x in [1234,1450]:
    R(x,0,196,657,'29484a');R(x+11,0,175,639,grad('glass'+str(x),'28434a','996341','ffbc63'))
    for y in [360,501]:R(x,y,195,17,'593b33')
    R(x+92,0,11,651,'6d432d')
    L(f'M{x+12} 343l121 -153 M{x+22} 361l145 -177',cream,4,.21)
for j in range(10):
    x=927+j*77;u=1196+j*49;co=cream if j%2 else 'ac4035'
    P(f'M{u} 0h51L{x+78} 253H{x}Z',co)
    P(f'M{x} 249h78v39q-39 69 -78 0Z',co)
L('M928 251H1600',ink,5)
for x in [948,1464]:
    G(x,725,1.08)
    L('M-70 144L58 -25M54 139L-63 -20M-70 -18L-86 -172Q0 -219 86 -172L71 -20','71402c',12)
    for y in [-167,-148,-129,-110]:L(f'M-80 {y}q80 -21 159 0','e4ad6c',12)
    E(0,-19,94,17,'654132');E(0,-25,95,16,'e0a763');end()
def cup(x,y,s):
    G(x,y,s);E(0,4,84,17,'cba786');E(0,0,83,16,cream)
    L('M39 -57Q94 -72 74 -33Q67 -19 38 -20',cream,12)
    P('M-53 -66Q-52 -1 0 -3Q52 -2 53 -66Z','fbdfbf')
    E(0,-66,54,13,cream);E(0,-65,46,9,'653828');E(-6,-65,26,6,'b8754d')
    L('M-8 -87Q-39 -112 -15 -134T-4 -173M18 -81Q0 -98 24 -120',cream,5,.76);end()
G(1210,634)
R(-14,0,28,230,ink);E(0,225,133,16,ink);E(0,9,258,40,ink);E(0,0,262,38,cream);cup(-103,-2,1.01);cup(102,4,.87)
P('M-21 -1L-33 -108H22L14 -1Z',blue);flowers(-61,-116,114,29,size=1.32);end()
flowers(0,900,588,49,size=1.55);finish()
# Courtyard
start('科尔多瓦的橙花庭院','西班牙 喷泉 橙子 花园','fff2cd','ffe5ae','efb16a')
hills(636,'bca864');town(668,'bc7956');pavement(691,'ce895c')
for x in range(0,760,151):tree(x,697,r(.37,.63))
for x in [896,1331]:
    for j in range(5):
        R(x-34+j*12,319,12,390,['c8744b','ffc87e','fce5b2','ce875a','964e38'][j])
    for y in [288,310,672,706]:R(x-60,y,113,20,'ae5b3d');R(x-60,y,113,7,cream)
P('M846 0H1600V94Q1323 69 1343 320H1304Q1304 103 1110 103Q916 103 916 320H846Z','d8864c')
for x in [1110,1548]:
    G(x,306)
    for i in range(20):
        G(0,0,1,1,-90+i*9)
        P('M-19 -224L-15 -188 15 -188 19 -224Z',cream if i%2 else rust)
        end()
    end()
for x in [785,1480]:
    tree(x,759,1.35,('305847','4d6d38','6c8a46','a4b24b'))
    for j in range(14):D(x+r(-69,69),r(523,656),r(8,15),'ff902e')
G(1125,792)
E(0,0,246,44,'196e77');E(0,-18,246,43,cream);E(0,-20,223,34,'6fc1bd')
R(-29,-180,58,160,'edbc84');E(0,-110,64,18,cream)
P('M-138 -199Q0 -60 138 -199Z','d7894d');E(0,-200,138,25,cream);E(0,-200,119,15,'359caa')
for i in range(24):
    x=r(-189,189)
    L(f'M0 -197Q{x*.25} {-477+r(-38,82)} {x*.54} -205M{x*.54} -205Q{x} -195 {x} -17','e2fffa',r(1,4),r(.44,.9))
end();flowers(0,866,750,38,size=1.73);flowers(1350,779,280,49,size=1.68);finish()
# Provence
start('普罗旺斯风车转过花田','法国 风车 薰衣草 花海','e2cbea','ffdebf','d98275',(1047,411,146))
hills(654,'af7591',152);hills(658,'84627e');hills(707,'65634d')
for x in [555,840,900,960,1386,1470]:
    E(x,603,24,103 if x>850 else 44,'37474a')
house(1260,642,255,115,'edbb87',rust,ink,0,1,5)
G(1152,639)
P('M-136 0L-94 -307H94L136 0Z','e3a875');P('M32 -303H97L136 0H51Z','ba6c59')
P('M-116 -296L0 -428 116 -296Z','753e46')
arch(-32,-97,64,97,'653849');R(-15,-168,30,40,ink)
for i in range(4):
    G(0,-303,1,1,i*90+29)
    R(-4,-267,8,271,ink);R(4,-252,62,178,'ffe1a8')
    for z in range(10):R(4,-252+z*19,65,4,'85494b')
    for z in [25,49,66]:R(z,-253,4,182,'85494b')
    end()
D(0,-303,23,'583744');end()
R(0,653,1600,250,'653e63')
for i in range(-5,6):
    x=1155+i*157;y=846+i*327
    P(f'M{x} 653L{y} 929h266L{x+107} 653Z',pick(['a35897','b26098','87538d']))
    for j in range(112):
        t=r(0,1);u=x+t*(y-x)+r(0,100+t*173);v=653+t*270
        E(u,v,2+t*3,5+t*18,pick(['704279','d994c5','b877bc','815186']),.87,r(-30,30))
birds(917,329,.73);finish()
# Alpine express
start('开往萨尔茨堡的火车','奥地利 火车 雪山 旅行 回家','cddfe6','fff2d7','f6b277',(1269,297,130))
P('M0 630L228 567 581 607 867 495 936 407 1002 424 1220 141 1260 232 1303 221 1594 460 1600 900H0Z','90aabc')
P('M1022 405L1220 141 1260 232 1303 221 1467 350 1320 282 1270 341 1204 233 1195 317 1163 291Z','fffbea')
P('M956 544L1220 141 1164 356 1211 322 1145 471Z','63798b')
hills(664,'779186',164);hills(716,'426966',251)
water(779,'80a498','275765')
bridge(675,'87524a',6,62)
for i in range(24):
    x=1290-i*17
    D(x,484-95*m.sin(i*.09),r(10,28)+i*1.5,cream,.57)
G(1227,650)
for i in range(4):
    x=-420-i*334
    R(x,-99,318,104,'9d342a',1,6);R(x,-103,318,15,ink);R(x,-44,318,7,gold)
    for j in range(8):R(x+15+37*j,-80,27,32,cream)
    for j in [40,270]:wheel(x+j,7,16)
R(-96,-81,225,81,ink,1,16);R(-104,-120,86,125,'a44435');R(-116,-129,107,13,ink)
R(-94,-107,62,44,'ffdf8e');R(53,-139,29,68,ink);R(45,-143,49,18,ink)
R(-98,-23,246,16,rust);D(123,-61,13,gold)
for j in range(4):wheel(-71+57*j,0,25)
L('M-72 4H100',gold,6);end()
for j in range(37):
    x=r(-14,1600);y=r(901,968);h=r(92,279)
    for t in range(3):P(f'M{x-40+t*5} {y-t*29}l{40-t*5} {-h*.7} {40-t*5} {h*.7}Z',pick(['163642','244546','1c4842']))
finish()
# Copenhagen
start('新港帆影和晚霞','丹麦 哥本哈根 帆船 夕阳','fed9c8','ffc89d','c78187',(948,427,128))
town(640,'a76469');water(643,'f8aa7d','495774')
for i in range(9):
    x=571+i*129;h=62 if i<3 else r(189,293)
    house(x,650,132,h,['bc5145','f6ab3f','cf6965','447478','ffcb7a'][i%5],ink,ink,i%2,2 if i<3 else 4)
    refl(x+49,659,44,'ee8556')
refl(936,657,83,cream)
G(1144,798)
E(0,9,355,11,ink,.31)
P('M-359 -86L313 -68 252 4H-218Z',ink)
L('M-335 -72L303 -56 M-281 -31H276','cb7950',6)
for x in range(-250,260,39):D(x,-47,6,cream)
for i,x in enumerate([-123,74,191]):
    y=[-586,-652,-456][i]
    L(f'M{x} -68V{y}','673b3a',10)
    L(f'M{x} {y}L-356 -78M{x} {y}L289 -68',ink,2)
    P(f'M{x} {y}l-64 16 64 10Z','ae2828')
    for j in range(3):
        v=y+60+j*(-y-135)/3;h=(-y-161)/3
        G(x,v,.71 if i==2 else 1)
        P(f'M-65 0H65Q103 46 75 {h}Q0 {h-16} -73 {h}Q-40 39 -65 0Z',pick(['fff1d2','f5cf9c','fbe3b6']))
        L('M-79 0H79','673b3a',5);end()
end()
sail(306,696,.52);birds(881,287,.81);finish()
# Edinburgh
start('爱丁堡山城灯火','苏格兰 城堡 夜空 灯火','162e49','425174','a75c71',(1303,249,95),True)
town(698,'2c3750',103)
P('M0 900V805L510 730 771 579 870 544 967 411 1304 378 1600 547V900Z','27354c')
for j in range(108):
    x=r(820,1600);y=r(478,803)+abs(x-1188)*.36
    P(f'M{x} {y}l-38 99 8 18 59 -72Z',pick(['374659','60465a','675767']),.52)
for j in range(7):
    x=930+j*89;y=[367,315,235,314,350,289,363][j]
    R(x,y,94,479-y,'815060');R(x+66,y,28,479-y,'47334a')
    for z in range(5):R(x+z*20,y-12,13,15,'885566')
    if j in [0,2,5]:
        P(f'M{x-5} {y}l48 -132 55 132Z','151f3b')
        L(f'M{x+43} {y-132}v-29',gold,2)
        P(f'M{x+44} {y-160}l44 9 -44 11Z',rust)
    for z in range(3):
        for u in range((459-y)//41):arch(x+11+z*18,y+16+41*u,9,20,pick([gold,ink,cream]))
for x in range(-20,1650,113):house(x,853,117,r(124,199),'614053','181e32',ink,1,3)
pavement(848,'272137');lamp(1350,882,1.47);people(1201,879,1.59,rust);people(1238,875,1.72,ink)
finish()
# Vienna
start('维也纳月光琴房','钢琴 夜曲 维也纳 窗边 安静','151831','34324f','865071',(1154,288,103),True)
town(690,'272040',114)
for x in [870,1410,1550]:R(x,0,22,732,'1e1731')
R(870,421,730,16,'211933');R(0,703,1600,26,'130e21')
pavement(729,'3b2336')
for i in range(11):
    G(1312+i*32,0)
    P('M0 0Q-11 236 185 466Q124 621 85 881H166Q161 602 212 469Q80 287 58 0Z',pick(['9d3746','5a203a','74223a']))
    end()
G(1193,688)
E(10,126,365,22,'171326',.52)
for x in [-214,93,262]:
    P(f'M{x} -30h32l-10 163h-16Z','170f20');D(x+12,136,7,gold)
P('M-251 -420Q-123 -417 -16 -339Q236 -269 305 -183L-237 -163Z','24152a',1,'b67854',5)
L('M-127 -384L-42 -144','c59560',8)
P('M-260 -160L311 -181 297 -75 118 -15H-252Z','160f1d')
L('M-257 -155L308 -180 M-235 -39H124L283 -90',gold,4)
for i in range(35):
    x=-254+i*10
    R(x,-89,9,48,cream)
for i in range(34):
    if i%7 not in [2,6]:R(-247+i*10,-90,6,30,ink)
R(-258,-127,359,12,'815643')
end()
R(829,708,175,39,'7b2d3d',1,13)
for x in [846,977]:R(x,744,14,90,'21172b')
for i in range(5):
    x=904+i*53;y=r(130,246);L(f'M{x} 0V{y}','c49354',2)
    for q in range(5):D(x,y,16+q*7,gold,.04)
    E(x,y,8,17,'ffe6a2')
finish()
# Como
start('科莫湖的柠檬午茶','意大利 湖泊 下午茶 夏天 柠檬','bee9e9','fff3d9','fcd3a2')
hills(642,'98babc',243);hills(665,'618c86',171);water(647,'55afa9','256778')
for x in range(1020,1600,119):house(x,657,122,r(109,166),pick(['ffe2a3','e5a86e']),rust,blue,0,3)
sail(752,770,.93);sail(339,695,.34)
for x in range(-10,1600,114):
    R(x,759,25,144,'ecbb80')
    E(x+12,809,27,44,'ffdda2')
R(0,747,1600,25,'ffedc1');R(0,770,1600,9,'ca8c61')
L('M1630 -19Q1298 356 922 216 M1507 79Q1522 439 1400 542','624636',26)
for j in range(147):
    x=r(924,1650);y=232-(x-1000)**2*.0005+r(-84,84)
    if j%4==0:x=r(1450,1620);y=r(110,520)
    E(x,y,r(22,61),r(10,21),pick(['35644d','65924e','64873c','a4ab48']),1,r(-72,80))
for x,y in [(967,318),(1103,282),(1182,305),(1347,225),(1447,428),(1519,521),(1515,147)]:
    L(f'M{x} {y}l20 -85',leaf,6)
    E(x,y,36,57,'f6b323',1,25);E(x-8,y-10,24,42,'ffdc42',1,28);E(x-15,y-16,6,18,cream,.78,26)
E(1240,917,474,150,'ffefd2');cup(1112,820,1.46)
P('M1305 801Q1287 732 1324 684L1310 514H1432L1421 685Q1466 753 1427 801Z','478999')
L('M1354 712Q1330 735 1342 775M1342 539V654',cream,9,.53)
flowers(1273,517,183,43,size=1.72)
finish()
(out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
