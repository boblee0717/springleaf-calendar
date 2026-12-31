"""The warm side of the house. Original vector illustrations."""
import math,random,json
from pathlib import Path
out=Path('build/art/family')
out.mkdir(parents=True,exist_ok=True)
index=[]
r=random.uniform
def a(s): svg.append(s)
def col(c): return 'url(#'+c[1:]+')' if c.startswith('@') else ('none' if c=='-' else '#'+c)
def grad(name,colors,typ='v'):
    tag='radialGradient' if typ=='r' else 'linearGradient'
    orient={'r':'','h':'x2="1" y2="0"','v':'x2="0" y2="1"','d':'x2=".8" y2="1"'}[typ]
    c=colors.split()
    stops=''
    for i,k in enumerate(c):
        o=k.split('/')
        stops+=f'<stop offset="{i/(len(c)-1)}" stop-color="#{o[0]}" stop-opacity="{o[-1] if len(o)>1 else 1}"/>'
    a(f'<{tag} id="{name}" {orient}>{stops}</{tag}>')
    return '@'+name
def shape(s,f,l='-',w=1,o=1): a(f'<{s} fill="{col(f)}" stroke="{col(l)}" stroke-width="{w}" opacity="{o}"/>')
def e(x,y,b,d,f,l='-',w=1,o=1):shape(f'ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{b:.2f}" ry="{d:.2f}"',f,l,w,o)
def q(x,y,b,d,f,k=0,l='-',w=1,o=1):shape(f'rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{d:.2f}" rx="{k}"',f,l,w,o)
def p(s,f,l='-',w=1,o=1):shape('path d="'+s+'"',f,l,w,o)
def h(s,c,w=2,o=1):p(s,'-',c,w,o)
def g(x=0,y=0,t=0,z=1,v=None,o=1):a(f'<g transform="translate({x:.2f} {y:.2f}) rotate({t:.2f}) scale({z} {z if v==None else v})" opacity="{o}">')
def end():a('</g>')
def shadow(x,y,w,s,o=.75):e(x,y,w,s,'@shade',o=o)
def steam(x,y,z=1,c='fffbe2'):
    for i in range(3):
        g(x+i*48*z,y-r(0,45),r(-10,10),z*r(.65,1),o=.38)
        p('M0 0 C33 -75 -94 -90 -22 -185 S-83 -290 34 -360 C-45 -289 62 -258 1 -174 S69 -63 0 0',c,o=.65)
        h('M4 -20 C0 -84 -61 -105 -31 -149 S21 -208 2 -241',c,4)
        end()
def start(title,words,sky,dark=False):
    global svg,ink,light
    index.append(dict(title=title,tone='dark' if dark else 'light',tags=words))
    random.seed(len(index))
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linecap="round" stroke-linejoin="round">']
    ink='30232d';light='ffe9af'
    grad('shade','290f1d 2a111e/.58 321824/0','r')
    grad('shine','fff6ba ffc862/.52 ff952a/0','r')
    grad('wood','dc9351 b5653f 844037 482734','d')
    grad('brass','8f4529 ffdb83 e5973e 9e5024 653430 d9903e','h')
    grad('cream','c37c54 ffe6b7 fff8d9 f2c996 b3654d','h')
    grad('jade','16313a 345d59 69a393 20515a 122836','h')
    grad('ruby','743340 e95938 f9954a b7282b 631d39','h')
    grad('leaf','e3bb49 79914c 284e42','d')
    grad('wall',sky,'d')
    q(0,0,1600,900,'@wall')
    a('<defs><pattern id="grain" height="113" width="119" patternUnits="userSpaceOnUse">')
    for i in range(550):e(r(0,119),r(0,113),r(.2,1.65),r(.3,1.2),random.choice(['ffefcc','26172b']),o=r(.025,.115))
    a('</pattern></defs>')
def book(x,y,t,z,c):
    g(x,y,t,z)
    shadow(0,50,239,61)
    q(-193,-8,376,74,c,14)
    q(-148,8,336,42,'@cream',7)
    for i in range(5):h(f'M-132 {10+i*8}h311','b77e4a',1.6,.62)
    p('M-192 -7L-124 -50H243L183 -6Z',c)
    h('M-163 -14L-117 -42H210L172 -14Z',light,2)
    p('M74 21L122 21L77 88L62 65L39 84Z','c74639')
    end()
def spoon(x,y,t,z):
    g(x,y,t,z)
    shadow(-26,9,212,38)
    p('M-136 -8Q-87 -6 103 -15Q175 -26 170 -1Q169 20 116 11L-136 8Z','@brass','a75b37',2)
    e(-125,0,73,32,'@brass',light,3)
    h('M-181 7Q-156 27 -100 18','ffe9a4',4)
    end()
def finish():
    q(0,0,1600,900,'@grain')
    a('</svg>')
    (out/f'{len(index)-1:02}.svg').write_text(''.join(svg))
def table(y=625,colors='e6b473 ce7941 965137',tilt=-4):
    g(0,y,tilt)
    q(-30,-8,1800,620,grad('plank',colors,'d'))
    for i in range(7):
        k=i**1.5*31
        h(f'M-30 {k}H1800',ink,3,.38)
        h(f'M-30 {k+3}H1800',light,2,.7)
    for i in range(285):
        x=r(-100,1620);k=r(1,500)
        e(x,k,r(8,170),r(.3,2.5),random.choice([ink,light]),o=r(.04,.19))
    end()
def rays():
    for x,w in [(50,205),(300,62),(535,300),(900,40)]:
        p(f'M{x} 900 l980 -990 h{w} l-980 990','fffad3',o=.16)
def hills(y=560):
    for j,c in enumerate(['b3ac85','818e75','567c65','3d6558']):
        pts='M-10 960 '
        for x in range(-10,1661,20):
            k= y+55*j +math.sin(x*.006+j)*26 +math.sin(x*.015)*9 +r(-6,6)-max(x-850,0)*.2
            pts+=f'L{x} {k:.1f}'
        p(pts+' V960Z',c,o=.43+.08*j)
def twig(x,y,t=0,s=1,flowers=None):
    g(x,y,t,s)
    h('M0 0Q-60 -188 36 -355','584437',5)
    for i in range(12):
        b=i/12
        g(96*b*b-60*b,-28*i,-62 if i%2 else 52,r(.58,1.35))
        p('M0 0 Q-58 -42 -5 -110 Q42 -58 0 0',random.choice(['@leaf','769658','557f57','344f44','a4aa5c']))
        h('M-1 -2 Q-12 -42 -6 -96','f3d583',1.5,.55)
        end()
    if flowers:
        for i in range(8):
            g(r(-40,102),r(-390,-220),r(0,360),r(.35,1))
            for j in range(6):
                g(t=j*60);e(0,-19,12,18,flowers);h('M0 -10L0 -28',light,2,.5);end()
            e(0,0,12,10,'e9a532');end()
    end()
def cloth(x,y,t,s,c='c55342'):
    g(x,y,t,s)
    q(-325,-171,650,365,'ffdaa4',6)
    for i in range(-7,8):
        q(i*44-9,-170,18,365,c,o=.4)
        q(i*44+12,-170,2,365,c,o=.7)
    for i in range(-5,6):
        q(-325,i*32-7,650,14,c,o=.4)
        q(-325,i*32+9,650,1,c,o=.8)
    end()
def plate(x,y,z=1,c='276d77'):
    g(x,y,0,z)
    shadow(0,28,376,116)
    e(0,12,310,98,'9d6251')
    e(0,0,316,99,'@cream',light,4)
    e(0,-1,301,92,'-',c,4)
    e(0,2,255,77,'ebc897',c,2)
    e(0,9,236,69,'fff1c9')
    end()
def berry(x,y,z=1,t=0):
    g(x,y,t,z)
    p('M-51 -12 C-55 -77 57 -70 49 -9 Q40 38 0 61 Q-31 53 -51 -12','@ruby','9c2e28',2)
    for i in range(22):e(r(-1,1)*(40-i*1.15),-33+i*3.6,1.8,3.6,'ffdc72')
    p('M0 -47Q-25 -70 -56 -55L-26 -44L-43 -30L-3 -42L9 -23L18 -41L47 -32L25 -53L34 -66L5 -53L-1 -78Z','@leaf')
    end()
def orange(x,y,z=1):
    g(x,y,0,z)
    shadow(10,61,114,27)
    e(0,0,80,71,'@citrus')
    for i in range(55):
        t=r(0,6.28);u=r(.3,1)
        e(73*u*math.sin(t),62*u*math.cos(t),1.6,1.4,'b55622',o=.43)
    p('M-5 -53Q-55 -124 -110 -72 Q-68 -41 -5 -53','@leaf')
    h('M-68 -75L-4 -54L8 -70','5b6846',4)
    end()
def cup(x,y,z=1,c='@cream',tea='823b23'):
    g(x,y,0,z)
    plate(0,10,.59)
    p('M78 -107 C185 -176 197 -29 82 -35 L86 -49 C171 -59 166 -128 87 -90Z',c,'af7b51',3)
    p('M-108 -128 Q-104 -12 -52 1 Q-9 15 52 1Q104 -12 108 -128',c)
    e(0,-128,108,30,'966047',light,5)
    e(0,-123,99,22,tea)
    h('M-76 -127Q-42 -141 1 -136','ffc573',4)
    h('M-99 -94Q0 -52 99 -94',light,4)
    h('M-76 -73Q-70 -38 -47 -22','fff9da',6,.6)
    end()
# A mahogany cabinet and an old morning record
start('外婆的留声机','外婆 听妈妈的话 黑胶 怀旧 音乐 家','ffeed1 fce4b7 e8b880 cf7852')
rays()
for i in range(4):twig(1640,370+i*70,-43+i*14,.82,'fff5c8' if i==1 else None)
table(663)
g(1170,625)
shadow(35,127,440,94)
for x in (-234,214):q(x,100,48,35,'60312a',9)
q(-279,-3,565,120,'@wood',14,ink,4)
for y in (-10,4,99,112):q(-290,y,589,9,'6e3329',4)
q(-240,23,485,59,'813525',12,'f8b656',2)
for x in (-192,192):e(x,53,15,15,'@brass')
q(-68,33,144,35,'@brass',8)
p('M-290 -9L-211 -89H225L299 -9Z','ac5d36')
e(0,-32,225,44,'291e2c')
for i in range(12):e(0,-38,210-i*10,39-i*1.85,'-','e5b274',1,.45)
e(0,-38,72,15,'ce4834');e(0,-41,8,7,light)
h('M192 -65C281 -164 144 -193 97 -82','75422c',25)
h('M192 -65C281 -164 144 -193 97 -82','ffc76a',14)
p('M193 -72 C267 -405 -2 -189 -140 -261 L35 -458 Q290 -394 225 -72Z','@brass','6d3a28',5)
g(-49,-354,-30)
for j in range(18):
    g(t=j*20);p('M0 0L-43 -220Q0 -262 43 -220Z','@brass','753f2f',2);end()
e(0,0,218,215,grad('horn','301d29 642924 ae531c f69d32 f8c862','r'))
for j in range(18):
    g(t=j*20);p('M0 -35 L-5 -214L5 -214Z','713529',o=.43);end()
e(0,0,48,48,'472129')
e(-4,-2,37,37,ink)
end();end()
twig(1580,917,-69,.8,'ffe6a1')
finish()
# Porcelain and loose tea
start('爷爷的茉莉茶','爷爷泡的茶 兰亭序 茶园 茉莉 瓷壶','fdf4d5 f9eac6 c7d6b0')
hills(536)
for i in range(4):twig(1640-i*70,-32,198+i*15,.93,'fff6d7' if i==0 else None)
table(697,'e2b170 bc7140 7a4131')
cloth(1290,794,-11,1.12,'519586')
shadow(1260,670,305,84)
g(1265,651)
h('M77 -290C300 -360 300 -108 156 -88','214946',36)
h('M80 -295C294 -360 294 -121 160 -94','b6cd86',7)
p('M-93 -133C-269 -161 -234 -329 -337 -318L-311 -349 Q-228 -372 -202 -315Q-142 -234 -89 -249Z','@jade',ink,4)
p('M-116 -302C-261 -164 -207 -69 -105 2Q0 23 107 2C222 -77 227 -188 112 -302Z','@jade','193337',4)
e(0,-302,123,23,'@brass')
p('M-131 -314 Q0 -431 131 -314Q0 -283 -131 -314','@jade',light,3)
e(0,-375,24,18,'@brass')
for j in range(3): twig(-44+j*40,-40,-21+j*16,.45,'fff0c0')
end()
steam(933,343,.66)
cup(948,761,.82,'@cream','a9772f');cup(1322,831,.68,'@cream','a9772f')
twig(1612,836,-76,.67,'fff6d9')
finish()
# Soup at dusk
start('厨房里的阳春面','听妈妈的话 稻香 家 面条 热汤 等你回家','1d2c3a 273d45 644441 9e5335',True)
e(1240,320,535,494,'@shine',o=.5)
for j in range(14):
    e(r(990,1640),r(10,470),r(7,32),r(10,31),light,o=.17)
table(654,'b76434 6b3533 402735')
cloth(1250,826,-5,1.18,'5e7480')
g(1204,534)
shadow(5,232,370,83)
q(-138,186,276,61,'@cream',26)
p('M-330 0 Q-296 213 0 221 Q292 213 330 0','@cream')
for y in [30,41,90,98]:h(f'M{-319+y*.32} {y}Q0 {y+116} {319-y*.32} {y}','274856',4)
for i in range(18):
    x=-278+i*32
    e(x,125-x*x*.00067,8,12,'285160')
e(0,0,330,99,'c07745',light,10)
e(0,4,307,82,'803c1b')
for j in range(48):
    x=r(-247,170);y=r(-57,50)
    h(f'M{x} {y}q38 -37 92 0t52 4','ffcb61',r(4,8),.82)
for j in range(68):
    x=r(-230,217);y=r(-60,60)
    e(x,y,7,4,'-',random.choice(['85a33f','588234','bfc552']),5)
g(130,-12,-13)
e(0,0,96,61,'fff4cf');e(7,-3,48,40,'ea8726');e(1,-8,41,31,'ffba27');end()
for i in range(13):
    x=-73+i*6
    h(f'M{x+18} -285 C{x-67} -226 {x+75} -140 {x} -7','ffdc79' if i%2 else 'e5933d',7)
for y in (-287,-322):
    h(f'M-120 {y}L421 {y-120}','592522',16)
    h(f'M-120 {y-4}L421 {y-124}','dd9559',5)
steam(-155,-67,.99);steam(50,-45,.8)
end();finish()
def window(c='6c4035'):
    for x in (887,1468):
        q(x,-10,48,728,c)
        q(x+4,-10,5,716,light,o=.55)
        q(x+35,-10,12,716,ink,o=.66)
    for y in (122,565):
        q(887,y,800,34,c)
        q(887,y+3,800,5,light,o=.65)
        q(887,y+25,800,8,ink,o=.5)
def rain():
    for i in range(177):
        x=r(860,1620);y=r(-80,670)
        k=r(1,6)
        e(x,y,k,1.6*k,'183d50','cdeaeb',1.2,.55)
        h(f'M{x} {y}l{r(3,23)} {-r(10,120)}','cdebea',1,.46)
# Ginger on the windowsill
start('小满睡在雨声里','雨下一整晚 猫 窗台 安静 午后 家','cbe1db e0e9dd 9ab8b3 487e80')
for i in range(48):e(r(850,1600),r(31,660),r(8,56),r(9,55),random.choice(['a7ba8f','fffad4','386d71']),o=.18)
rain();window('7c4138');table(665)
g(1190,701)
shadow(0,33,422,108)
e(22,17,356,85,'@ruby')
e(4,-11,342,86,'be5348','e4945e',6)
e(86,-118,233,152,grad('fur','ffcd75 f5a54b c35a2f','d'))
for i in range(5):
    g(15+52*i,-261+i*i*3,i*7)
    p('M0 0Q-3 50 45 92Q30 49 38 3','c36536')
    end()
g(-126,-135,-16)
p('M-108 -35L-98 -166Q-66 -155 -11 -88Q44 -82 63 -69L152 -103L123 20Q114 120 -37 99Q-172 82 -108 -35','@fur','b06139',3)
p('M-91 -131L-47 -90L-95 -60ZM85 -47L133 -81L114 -17Z','dd764e')
p('M-73 23Q-41 5 -22 24Q28 4 51 30Q59 91 -13 92Q-81 88 -73 23','ffe7b5')
for i in range(3):p(f'M{-36+i*29} -82l21 1l-3 54Z','bf5226')
h('M-86 1q20 23 40 0M17 2q19 20 47 1M-19 37q-7 18 -22 10M-19 37q14 16 22 5','553231',5)
p('M-33 23Q-21 19 -7 23L-19 37Z','7d392f')
for i in range(3):h(f'M-64 {31+i*7}l-109 {i*22-14} M38 {32+i*7}l96 {i*22-14}','fff2d8',2)
end()
for x in (-142,-28):
    e(x,-20,61,35,'ffe4ad')
    for j in range(2):h(f'M{x-29+j*28} 9q0 -14 7 -19','be8257',3)
h('M260 -102Q337 29 27 16','dc7939',65)
h('M82 16Q49 16 27 16','ffe5ae',65)
for i in range(3):h(f'M{138+i*47} {-12-i*i*4}l11 49','ad4f32',17)
end()
twig(1630,840,-25,.92)
shadow(851,829,138,29)
h('M837 785C850 895 665 772 593 846Q564 873 686 864T804 912','a63834',5)
e(838,765,71,71,'@ruby')
for i in range(12):
    g(838,765,t=i*12)
    h('M-59 -33Q43 -75 63 29','ffb677',3,.7)
    end()
finish()
# Vanilla shortcake window
start('草莓生日愿望','甜甜的 生日 蜡烛 草莓 蛋糕 甜点','311f37 4f2941 96504e',True)
e(1200,221,476,457,'@shine',o=.6)
for i in range(65):
    x=r(864,1600);y=r(0,620)
    e(x,y,r(2,6),r(2,6),light,o=.6)
table(692,'ae5f47 754039 3d2632')
g(1210,677)
shadow(0,102,281,59)
e(0,96,158,36,'@cream')
p('M-75 -17Q-34 54 -114 93Q0 116 114 93Q34 54 75 -17Z','@cream')
plate(0,-24,1.13,'bb5237')
grad('sponge','bf7033 f5bb57 f3bc64 c27735 9a5027','h')
for j in range(5):
    k=-80-52*j;c='@sponge' if j%2==0 else '@cream'
    p(f'M-276 {k-65}h552v64q-276 115 -552 0Z',c)
    for i in range(38):
        x=r(-264,264)
        e(x,k+58-x*x*.00077-r(7,43),r(1,4),r(1,3),'aa421e',o=.36)
p('M-276 -371H276V-292q-31 73 -62 26t-70 24t-70 3t-88 18t-94 -23t-82 -21t-86 -32Z','@cream')
e(0,-367,276,72,'fff4ce','ffe7ad',3)
for j in range(15):
    x=-246+35*j
    e(x,-329+32*(1-(x/246)**2),22,18,'@cream')
for x in (-87,0,87):
    k=-535-r(0,25)
    q(x-13,k,26,-k-365,'@ruby',6)
    for i in range(6):h(f'M{x-11} {k+i*25+20}l22 -13',light,4)
    e(x,k-22,112,112,'@shine')
    p(f'M{x} {k}q-38 -16 7 -71q24 58 -7 71','fffbd0')
for x in (-205,-139,-53,53,139,205):berry(x,-349-38*(x/205)**2,.83,x/8)
end();spoon(1437,820,-12,.91);berry(821,810,.82,-61);berry(926,842,.68,22)
finish()
# Syrup
start('枫糖星期天','麦芽糖 甜甜的 早餐 松饼 咖啡','fff3c8 fbe6b5 ecb288')
rays();table(611,'e7aa65 cb7841 844035')
cloth(1308,693,9,1.34,'406d71')
cup(995,523,1.08)
plate(1220,710,1.18,'ce4e33')
grad('flap','a4512a f9bc63 d78343 a45124','h')
for i in range(5):
    g(1200+r(-17,17),663-i*49,r(-2,2))
    e(0,0,251,79,'ab4d26')
    p('M-249 0q-15 -32 2 -61h494q13 39 2 61Q0 127 -249 0','@flap')
    e(0,-54,253,70,'ffd281')
    e(0,-56,239,62,'d27d32')
    for j in range(46):e(r(-175,175),r(-79,-31),r(1,9),r(1,4),'ffca6c',o=.63)
    end()
g(1200,407)
p('M-163 -11Q-67 -91 91 -53Q241 -53 229 24Q246 157 218 160Q196 157 196 90C145 27 187 212 139 217C102 215 161 80 96 62Q48 46 37 110Q21 147 5 103Q23 51 -68 37Q-196 28 -163 -11','b75213',o=.88)
h('M-141 -17Q-113 2 -18 10M130 73Q154 87 137 182M218 53V117','ffce62',6)
p('M-68 -34L29 -56L81 -29V1L-16 22L-68 -4Z','f1ac30')
p('M-68 -34L29 -56L81 -29L-16 -9Z','ffef81')
end()
for x,y in [(1049,353),(999,374),(1417,703),(1377,748),(1328,757)]:
    e(x,y,28,26,'343145')
    e(x-4,y-7,20,16,'495172')
    e(x-8,y-11,8,5,'a4a1a9')
berry(883,720,.98,-25)
twig(1595,413,-32,1,'fff4d4');finish()
# Waiting by the line
start('等一声晚安','听妈妈的话 电话 想念 旧信 怀旧','172138 2e2940 633344',True)
e(1260,399,460,461,'@shine',o=.43)
table(644,'b97248 643532 381e2a')
g(920,761,-12)
q(-232,-114,464,226,'ecd0a1',5)
p('M-230 -112L0 32L230 -112','fff0cd','c99973',3)
e(0,21,35,34,'@ruby');end()
g(1242,654)
shadow(0,63,394,116)
q(-330,-75,660,135,'@ruby',46,ink,5)
p('M-326 -43L-196 -298Q-169 -349 -122 -341H130Q191 -344 209 -298L326 -43Q342 14 0 11Q-335 12 -326 -43','@ruby','91232d',4)
e(0,-154,178,132,ink)
e(0,-162,173,126,'@brass')
e(0,-164,106,80,'6a3030')
e(0,-164,80,61,'@cream')
for i in range(10):
    t=5.5*i/10
    e(137*math.cos(t),-162-99*math.sin(t),23,17,ink)
    e(137*math.cos(t),-159-99*math.sin(t),20,13,'613238')
p('M127 -42L91 -91L166 -61Z',light)
for x in (-183,182):q(x-28,-383,56,101,'@brass',14)
p('M-318 -386C-300 -546 312 -530 317 -386L246 -347Q0 -481 -246 -347Z','@ruby',ink,4)
h('M-235 -446Q0 -543 235 -446','ffc495',7)
for x,t in [(-259,19),(259,-19)]:
    g(x,-380,t)
    q(-69,-80,138,162,'@ruby',47)
    q(-83,43,166,40,'@ruby',12,ink,4)
    q(-79,57,158,6,'ffa854',2)
    end()
end()
for i in range(60):
    k=i/59
    e(1525+72*math.sin(4.6*k),328+558*k,26,16,'-','581f26',8)
    e(1525+72*math.sin(4.6*k),325+558*k,25,14,'-','dc5231',3)
finish()
# In the orchard
start('把午餐带去郊外','稻香 园游会 野餐 面包 草地 橙子','fff5cf e5eac5 a8c19f')
hills(553)
for i in range(4):twig(1635-i*69,-63,184+i*8,1,'fff4bb' if i==1 else None)
for i in range(510):
    x=r(-10,1610);y=r(708,941)
    h(f'M{x} {y}l{r(-14,28)} {-r(15,75)}',random.choice(['dcbe50','a1a94b','577c49','a2b671']),r(2,6))
    if i%9==0:e(x,y-55,6,5,light)
cloth(1210,854,-7,1.6)
g(1210,714)
shadow(0,20,385,81)
h('M-239 -126C-342 -735 325 -691 239 -126','8c502b',38)
h('M-239 -126C-342 -735 325 -691 239 -126','e9af5f',17)
e(0,-239,292,77,'633924')
for x,y,t in [(-70,-380,-26),(30,-355,21)]:
    g(x,y,t)
    q(-64,-201,128,437,grad('bread'+str(x).replace('-','m'),'a44826 fdb953 cc6c27','h'),61)
    for i in range(4):
        g(0,-129+76*i,-28);e(0,0,52,16,'ffda77');e(0,4,48,9,'bb5621');end()
    end()
twig(151,-188,23,.86,'fff3b6')
p('M-297 -243L-237 0Q0 102 237 0L297 -243Z','@wood')
for j in range(-10,11):h(f'M{j*28} -224L{j*23} {43-j*j*.4}','633527',12)
for j in range(12):
    x=286-j*5;y=-232+j*19
    h(f'M{-x} {y}q{x} 90 {2*x} 0','efb359',10)
    for i in range(-10,11):
        k=(i+j%2)*x/11
        h(f'M{k} {y+45*(1-(k/x)**2)}l11 0','a66030',10)
h('M-291 -242Q0 -144 291 -242','ffcd70',21)
end()
grad('citrus','ffde61 fc9131 cc4319','d')
orange(977,755,1.05);orange(856,799,.84)
twig(1550,945,-26,.81,'fff6ca')
finish()
def stars():
    for i in range(130):
        x=r(-10,1610);y=r(-10,560)
        e(x,y,1.6,1.6,light,o=r(.22,.83))
    for i in range(11):
        x=r(879,1610);y=r(-8,500)
        e(x,y,15,15,'@shine')
def lantern(x,y,z):
    g(x,y,0,z)
    h('M0 -400V325','e1ab59',6)
    e(0,0,358,380,'@shine')
    for t in (-1,1):
        q(-66,t*139-18,132,38,'@brass',6)
    e(0,0,155,142,'@lan')
    for i in range(-4,5):
        h(f'M{i*13} -134Q{i*63} 0 {i*13} 134','951627',3,.6)
    for i in range(-8,9):
        k=math.sqrt(1-(i/9)**2)*153
        h(f'M{-k} {i*15}q{k} 15 {2*k} 0','ffbd51',2,.46)
    e(0,175,17,16,'@brass')
    for j in range(12): h(f'M{j*2-11} 195l{r(-24,9)} {r(100,120)}','dd3827',4)
    end()
start('天台上的团圆月','天涯过客 爷爷泡的茶 满月 中秋 灯笼 家人 月饼','101733 1b2747 355575',True)
stars()
e(1064,258,271,271,'@shine',o=.52)
e(1064,258,112,112,grad('moon','fffce0 fff0bb f8cc89'))
for i in range(2):
    for x in range(-10,1670,108):
        y=round(r(566,639))-max(0,x-840)*.11+i*55
        q(x,y,116,312,['254159','15283c'][i])
        p(f'M{x-19} {y+4}l82 -40l75 40Z','15283c')
        for k in range(3):q(x+11+25*k,y+20,13,26,'efab64',o=r(.11,.74))
grad('lan','fffaa4 ff9234 e93b20 a91631','r')
lantern(1391,204,1)
table(711,'bc6944 603239 252339',-2)
plate(1221,772,.94,'cf6931')
for x,y in [(1118,709),(1338,690),(1244,775)]:
    g(x,y)
    for j in range(25):
        t=j*math.pi/12
        q(95*math.sin(t)-15,32*math.cos(t)-60,33,61,'@brass',12)
        e(95*math.sin(t),32*math.cos(t)-60,17,11,'ffba5a')
    e(0,-59,99,34,'c86724',light,3)
    for j in range(12):
        t=j*math.pi/6
        e(69*math.sin(t),20*math.cos(t)-60,13,6,'ffb94e')
    e(0,-60,40,15,'-','ffc45a',5)
    end()
cup(851,756,.64,'@jade')
twig(1628,938,-22,.89,'ffcb77')
finish()
# Pressure seal jars
start('橘子酱的秘密','甜甜的 橘子果酱 厨房 手作 童年','fff3d3 f4dda6 dba271')
rays()
for i in range(6):twig(1610-i*60,-32,163+i*14,1)
grad('citrus','ffde61 fc9131 cc4319','d')
for x,y in [(1537,225),(1400,144),(1290,165)]:orange(x,y,.8)
table(683)
for x,y,z,c in [(1322,625,1.24,'c64225'),(1010,722,.88,'d77211')]:
    g(x,y,0,z)
    shadow(0,1,220,39)
    q(-140,-324,280,342,'fdf3c5',54,'fff8d9',6,.77)
    q(-133,-281,266,289,c,43)
    e(0,-258,131,24,'ffc23d')
    for i in range(87):
        e(r(-119,119),r(-228,-16),r(1,6),r(1,5),'ffdf60',o=r(.23,.72))
    for j in range(2):
        g(0,-123,t=-32+j*72)
        e(0,0,95,92,'-','ffce62',10)
        for i in range(9):
            g(t=i*40);p('M-3 -4L-26 -79Q0 -87 26 -79L3 -4','ffac42',o=.65);end()
        end()
    h('M-102 -268v174M-100 -74v31M116 -201v145','fff7db',10,.71)
    q(-116,-363,232,56,'@brass',9)
    for i in range(-14,15):h(f'M{i*7} -353v34','552d27',2,.5)
    e(0,-355,116,15,'f8c66a')
    h('M-133 -300Q0 -266 133 -300M24 -284q-110 -102 -121 -42t121 42q94 -91 98 -42t-98 42l-38 130M24 -284l67 110','fcdf9a',6)
    end()
orange(1239,768,1.16);orange(1393,805,.93)
twig(1572,925,-28,1,'fff3ba')
finish()
# Wood locomotive
start('地板上的环岛旅行','火车叨位去 小时候 玩具 小火车 童年 星星','122239 213756 655048',True)
stars()
e(1210,334,501,496,'@shine',o=.45)
table(659,'99613c 6a3530 432632',-3)
h('M-71 826Q545 618 1652 770','cb814e',103)
for i in range(31):
    x=i*54;y=811-x*.28+x*x*.000155
    h(f'M{x} {y-49}v110','613028',11)
for y in (790,857):h(f'M-51 {y}Q540 {y-192} 1677 {y-49}','f7b669',14)
g(1215,601)
q(-340,-28,725,96,'@ruby',13,ink,4)
q(-298,-232,434,215,'@jade',31,ink,4)
for x in (-253,-159,-10):q(x,-228,23,203,'@brass',5)
e(-295,-124,49,107,'264552','f6c16a',7)
e(-315,-119,20,44,'fff995')
p('M-321 -167L-388 -208V-39L-321 -78Z',light,o=.11)
e(-320,-121,169,169,'@shine')
q(-219,-380,93,166,'@ruby',13)
q(-245,-405,145,49,'@brass',9)
q(75,-357,274,343,'@wood',17)
q(104,-321,218,201,'@brass',15)
q(118,-309,186,171,'294555',14)
q(204,-305,16,161,'f1ad53')
q(43,-395,339,51,'@ruby',18)
for i,x in enumerate((-253,-68,186)):
    k=89 if i!=2 else 123
    e(x,52,k,k,ink,'ce7442',7)
    e(x,52,k-18,k-18,'@ruby',light,5)
    for j in range(8):
        g(x,52,j*45);q(-8,0,16,k-22,'ffb04c',3);end()
    e(x,52,29,29,'@brass')
h('M-249 56L172 85','694331',18)
h('M-249 53L172 82','ffdb6e',10)
for i in range(5):e(-177+i*i*9,-452-i*32,26+6*i,25+4*i,'fcdfa4',o=.54-i*.07)
end();finish()
# Wind chime by the water
start('西瓜和海风','七里香 夏天的风 海边 风铃 西瓜 家','fff6d6 d3ece0 89ccca')
q(0,544,1600,380,grad('ocean','8acbc3 399497 235361'))
for i in range(204):
    e(r(0,1620),r(547,776),r(2,65),r(.3,2.5),'fffcde',o=r(.23,.71))
p('M755 551Q1043 527 1160 442L1200 464Q1319 367 1460 363L1644 299V562Z','4b897d')
q(1499,0,118,763,'@wood')
for i in range(4):twig(1479-i*52,-8,178+i*24,.9)
g(1094,198,11)
h('M0 -272V218','674132',4)
p('M-114 57C-144 -150 144 -150 114 57Q0 82 -114 57','ecfdf7','35747d',5,.63)
e(0,55,114,18,'2c9694','fffccf',4,.77)
h('M-93 9Q-90 -46 -46 -65','fffdf3',11)
for i in range(4):
    g(-51+i*28,23-i*6,-27)
    e(0,0,11,8,'d64722');p('M-5 0L-20 -11V10Z','e97629');end()
e(0,70,15,18,'@brass')
p('M-28 166L23 164Q33 273 -58 351L-111 319Q-35 275 -28 166','bf4338')
end()
table(697)
plate(1225,755)
for x,y,t,z in [(1346,527,15,.94),(1096,554,-8,.99)]:
    g(x,y,t,z)
    p('M-266 78 A283 277 0 0 0 266 78L0 0Z','23574d')
    p('M-252 74 A265 258 0 0 0 252 74L0 0Z','d3e396')
    p('M-232 68 A242 229 0 0 0 232 68L0 0Z','ee4c38')
    for j in range(9):
        g(0,0,-61+j*15);e(0,r(109,155),5,12,'482931');end()
    end()
finish()
# Moka
start('巷口咖啡香','手写的从前 咖啡 夜曲 雨夜 归家','152237 1b3448 5c4c47',True)
for i in range(69):
    x=r(878,1590);y=r(50,600)
    e(x,y,52,52,'@shine',o=.56);e(x,y,14,14,'fbd282',o=.56)
rain();window('38293a')
table(687,'b57942 713e30 412838')
g(1278,672)
shadow(0,0,275,59)
grad('metal','403844 92a9a6 fff5cd 9ea7a0 354654 203543 c3af86','h')
p('M114 -460Q339 -494 217 -202H175Q241 -444 124 -418Z',ink,light,3)
p('M-117 -220 L-211 -468L-139 -496L132 -495L106 -220L161 -4Q0 41 -172 -4Z','@metal',ink,4)
p('M-151 -494L-14 -552L132 -495Z','@metal',ink,4)
q(-39,-580,58,53,ink,12)
for x in (-1,0,1):h(f'M{x*89} -489L{x*61} -207L{x*95} 0','483c41',3,.7)
q(-123,-231,243,36,ink,7)
q(-128,-204,253,11,'@brass',3)
e(-70,-139,15,15,'@brass',ink,3)
end()
cup(990,756,1.13,'@cream','3d2023')
steam(949,635,.84)
for j in range(28):
    g(r(1178,1570),r(740,850),r(0,360))
    e(0,0,23,13,'57302b',ink,2);h('M-18 -1Q0 9 18 -2','af6442',3);end()
finish()
# Foot powered Singer
start('妈妈的缝纫台','听妈妈的话 缝纫机 外婆 针线 手作 老家','fff8dd f9e7b4 d6af7a')
rays()
for i in range(4):twig(1615,400+i*150,-25+i*12,1.2,'de724b' if i==1 else None)
table(651)
cloth(955,809,10,1.08,'b64142')
g(1184,646)
shadow(0,53,455,82)
q(-352,-2,709,79,'@wood',14,ink,4)
q(-345,-9,697,36,ink,9,light,3)
e(239,-298,106,136,'-',ink,24)
e(241,-298,90,119,'-','ba8036',8)
for i in range(8):h(f'M241 -298l{87*math.cos(.785*i)} {112*math.sin(.785*i)}',ink,11)
p('M-297 -121V-366Q-299 -432 -235 -431L166 -414Q246 -413 227 -350L217 -116Q214 -67 292 -19H38C184 -147 52 -339 -120 -276Q-169 -245 -169 -122Z',grad('black','16202a 274141 1f2b2c 14242a','d'),ink,6)
h('M-279 -161V-371Q-279 -412 -228 -412L159 -397Q209 -397 208 -361L204 -124Q203 -80 251 -41H95C190 -178 28 -353 -125 -288Q-182 -264 -185 -161Z','ebb756',4)
for j in range(5):
    g(-141+j*66,-352,45)
    p('M0 -20L21 0L0 21L-21 0Z','-','ebaa42',3)
    e(0,0,7,7,'ffda8e');end()
q(-308,-146,156,39,'@brass',8)
q(-249,-108,21,69,'@brass',3)
h('M-240 -58V-2h31','fcdfab',6)
for x,y,z in [(99,-421,.82),(-417,128,1.12),(218,137,.88)]:
    g(x,y,0,z)
    e(0,0,55,12,'a56832')
    q(-43,-111,86,111,'@ruby',8)
    for j in range(24):
        h(f'M-42 {-110+4*j}l83 {r(-3,12)}','ffc57a',1.4,.58)
    e(0,-111,56,12,'@brass');e(0,-114,21,6,ink);end()
h('M99 -496L-247 -437V-152L-240 -9Q-171 31 -285 43T-408 89','ce4334',3)
end()
finish()
# A kettle with a singing lid
start('炭炉上的冬夜','冬天 热水壶 炉火 爷爷泡的茶 冬夜 冬日','142238 26273d 773833',True)
window('3c2630')
for i in range(108):
    d=r(1,6)
    e(r(923,1601),r(0,568),d,d,'fcebcf',o=r(.28,.68))
table(698,'9c5434 5e2e2d 381f29')
g(1232,628)
shadow(0,165,368,80)
e(0,22,472,520,'@shine',o=.8)
q(-226,-64,452,238,'@jade',34,ink,6)
q(-174,-17,348,155,ink,8,'bd9248',5)
q(-160,-6,320,133,grad('ember','731c1d e3531d ffdb4d'),11)
for j in range(12):
    x=-142+j*25
    g(x,116,0,.54,r(.3,.98))
    p('M0 0 Q-32 -16 -8 -66Q2 -86 -8 -114Q52 -77 31 -32Q57 -52 60 -71Q69 -32 37 0',random.choice(['fffcae','ff9b1c','ffec70']))
    end()
for x in range(-136,159,47): q(x,-20,12,161,ink)
q(-265,-97,530,48,ink,15)
q(-256,-88,512,7,'b27442',4)
h('M-159 -290 C-190 -600 206 -624 167 -291',ink,29)
h('M-105 -469 Q0 -562 110 -472','a96b3a',37)
for i in range(-8,9):
    g(i*12,-515+i*i*.59,6*i)
    q(-3,-16,7,32,'e8b55e',2);end()
p('M-157 -112C-231 -162 -232 -300 -131 -348H126C246 -284 212 -139 140 -104Q0 -80 -157 -112','@ruby',ink,6)
p('M-111 -194Q-234 -159 -285 -318L-337 -360L-251 -387Q-218 -273 -149 -292Z','@ruby',ink,4)
e(-295,-376,53,11,ink,light,4)
e(0,-355,142,24,'@brass')
p('M-138 -360Q0 -459 138 -360Q0 -335 -138 -360','@ruby')
e(0,-416,38,22,ink)
h('M154 -273Q183 -199 138 -152','ffdc8e',12,.58)
steam(-320,-382,.67)
end()
cloth(722,885,11,.65,'773536')
cup(769,797,.86,'@cream')
steam(727,695,.34)
finish()
# Bear in the armchair
start('故事讲完以前','听妈妈的话 睡前故事 儿时 熊 童话 夜灯','1b243b 2d3049 915141',True)
table(744,'cf9052 7b4538 3f2631')
g(1408,717)
e(0,0,144,31,'@brass')
q(-13,-470,26,475,'@brass',6)
e(0,-448,531,563,'@shine',o=.74)
p('M-99 -637H99L182 -411Q0 -370 -182 -411Z','@cream',light,4)
for i in range(-5,6):h(f'M{i*18} -637L{i*33} -411','c48150',4,.5)
e(0,-410,182,25,'fff2ac')
h('M48 -403v136','6c422d',3)
e(48,-264,9,12,'@brass');end()
g(1109,709)
shadow(0,93,410,82)
for x in (-215,215):q(x-20,-21,40,126,'@wood',8)
q(-242,-491,484,493,'@jade',114,ink,7)
for i in range(-2,3):
    for j in range(3):
        x=i*75;y=-390+j*81
        h(f'M{x-31} {y-31}l62 62M{x+31} {y-31}l-62 62',ink,2,.45)
        e(x,y,9,9,'@brass')
for x in (-242,242):q(x-60,-215,120,232,'@jade',51,ink,4)
q(-219,-95,438,147,'@jade',42,ink,4)
h('M-196 -58H197','ffdfa1',3)
grad('bear','ffd58a df9851 a25b32','d')
for x in (-103,103):
    e(x,-351,56,56,'@bear',ink,3)
    e(x,-351,36,34,'975939')
    e(x,-150,56,93,'@bear',ink,4)
e(0,-133,110,129,'@bear',ink,4)
e(0,-276,141,114,'@bear',ink,4)
e(0,-244,74,53,'ffda94')
e(0,-257,29,18,'513235')
h('M0 -254v18q-17 22 -33 0M0 -236q17 22 33 0','563235',4)
for x in (-62,62):
    e(x,-291,13,16,ink)
    e(x-4,-296,4,5,light)
p('M0 -163L-78 -196L-67 -133L0 -155L67 -133L78 -196Z','ba322d')
e(0,-160,19,18,'@ruby')
for x in (-104,104):
    e(x,-52,66,78,'@bear',ink,3)
    e(x,-47,43,47,'be7046')
    for i in range(3):e(x-21+i*21,-98,7,10,'9f5938')
end()
book(763,815,-4,.87,'b94935')
book(740,758,5,.79,'23545b')
book(744,700,-1,.81,'b06a3a')
finish()
# Steamed buns
start('早市第一笼','早餐 早市 包子 蒸笼 厨房 晨光','fbf0cf f6d3a5 d39167')
rays();window('9e5a3b')
for j in range(3):twig(1648,470-j*72,-38+j*19,.98)
table(629)
g(1230,649)
shadow(0,52,402,111)
grad('bamboo','aa652c f7bd67 d28a43 904723','h')
for y in (2,-149):
    g(0,y)
    p('M-321 -167H321V0Q0 162 -321 0Z','@bamboo','733a28',4)
    for j in range(22):
        h(f'M-317 {-j*7}q317 160 634 0','ffd78b',r(.8,3),r(.1,.59))
    for x in (-237,0,237):
        q(x-9,-106-x*x*.0008,18,163,'@bamboo',5,'885529',2)
    e(0,-167,321,85,'6d3423','e6a151',15)
    end()
for x,y,z in [(-117,-346,.74),(77,-357,.8),(197,-315,.83),(-202,-308,.83),(-10,-281,1)]:
    g(x,y,0,z)
    p('M-100 0Q-148 -90 0 -160Q136 -91 102 0Q0 56 -100 0','@cream','d49152',3)
    for i in range(-4,5):
        h(f'M{i*19} -71Q{i*21} -111 0 -145','dd9a5a',4,.68)
    e(0,-144,16,9,'d3985e')
    end()
steam(-138,-422,.87);steam(113,-460,.81)
end()
cup(876,754,.75,'@jade')
plate(1216,834,.43)
e(1216,834,109,29,'7f2e1c')
for j in range(34):e(r(1143,1283),r(814,850),5,3,random.choice(['ef4b23','dca94e','88a546']))
for y in (810,844):h(f'M1410 {y}L1632 {y-121}','622920',16)
finish()
# A glass at the ice cream parlour
start('初夏的樱桃杯','甜甜的 园游会 冰淇淋 樱桃 甜品 夏天','feeacb f7d9b6 eab9ac')
rays()
for i in range(5):
    x=910+i*154
    c=['c8544a','fff1ce'][i%2]
    q(x,-30,155,170,c)
    e(x+77,139,77,63,c)
    h(f'M{x+13} 142q64 91 129 0',light,3,.6)
table(703,'f4c783 dc9b72 b7624c')
cloth(1273,827,8,1.19,'cc4346')
spoon(1336,849,-5,.88)
g(1210,766)
shadow(0,40,292,64)
e(0,24,150,31,'@cream',light,4)
p('M-80 -100Q-23 -11 -99 14Q0 46 99 14Q23 -11 80 -100Z','@cream')
p('M-224 -314Q-190 -57 0 -75Q190 -57 224 -314Z','@ruby',light,7)
for i in range(-4,5):
    h(f'M{i*48} -275Q{i*44} -191 {i*21} -96','ffebb9',8,.66)
g(113,-408,25)
q(-40,-212,80,288,'cc762a',6,'aa511d',4)
for j in range(10):
    h(f'M-36 {-173+j*24}l72 -34M36 {-173+j*24}l-72 -34','fac477',4)
end()
for i,(x,y,c) in enumerate([(6,-432,'fff8cc e8ad68 b0683b'),(-115,-324,'ffefd3 f98684 c5475b'),(116,-329,'e3eca8 9fb967 487657'),(0,-295,'dfa576 94522c 5d302d')]):
    g(x,y)
    e(0,0,119,110,grad('ice'+str(i),c,'d'))
    for j in range(70):
        t=r(0,6.3);k=r(.17,.93)
        e(k*103*math.cos(t),k*97*math.sin(t),r(2,5),r(2,4),'fff4ca',o=r(.19,.47))
    end()
for i in range(18):e(-213+i*25,-236-61*((i-8.5)/8.5)**2,21,23,'@cream')
h('M-33 -529Q-11 -636 63 -663','517239',6)
e(-36,-519,46,43,'@ruby')
e(-47,-535,12,7,'ffd887')
p('M3 -610Q-70 -677 -124 -606Q-84 -578 3 -610','@leaf')
end()
berry(941,815,.93,-65);berry(835,778,.75,21)
finish()
assert len(index)==18
(out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
