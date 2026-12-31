"""Eighteen illustrated travel postcards. Run from the project root."""
import random, math, json
from pathlib import Path
out = Path("build/art/wheels")
out.mkdir(parents=True,exist_ok=True)
index=[]
R=random.uniform
pick=random.choice
ink="1c3441"
iv="fff1ce"
red="c64132"
gold="ffa836"
def col(c):
    return c if c.startswith(("url","none")) else "#"+c
def path(d,c,s='none',w=1,o=1):
    add(f'<path d="M{d}" fill="{col(c)}" stroke="{col(s)}" stroke-width="{w}" opacity="{o}"/>')
def line(d,c,w=2,o=1): path(d,"none",c,w,o)
def rect(x,y,a,b,c,r=0,o=1):
    add(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{r}" fill="{col(c)}" opacity="{o}"/>')
def dot(x,y,r,c,ry=None,o=1):
    add(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" fill="{col(c)}" opacity="{o}"/>')
def group(x=0,y=0,z=1,a=0,sy=None):
    add(f'<g transform="translate({x} {y}) rotate({a}) scale({z} {sy or z})">')
def end():add("</g>")
def grad(name,*colors,a=0,b=1):
    add(f'<linearGradient id="{name}" x2="{a}" y2="{b}">'+''.join(f'<stop offset="{i/(len(colors)-1)}" stop-color="{col(c)}"/>' for i,c in enumerate(colors))+'</linearGradient>')
    return f'url(#{name})'
def start(name,tags,sky,horizon,night=False,cloud=1):
    global add,S
    random.seed(711+len(index))
    index.append(dict(title=name,tags=tags,tone='dark' if night else 'light'))
    S=[];add=S.append
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" stroke-linejoin="round" stroke-linecap="round">')
    rect(0,0,1600,900,grad("sky",sky,sky,horizon,horizon) if not night else grad("sky",sky,sky,sky,horizon))
    if night:
        for _ in range(230):
            x,y=R(0,1600),R(0,580)
            dot(x,y,R(.4,2),iv,o=R(.15,.5) if x<840 else R(.2,.98))
    for _ in range(int(cloud*27)):
        x,y=R(-150,1600),R(60,615)
        group(x,y,R(.5,1.55),-5,R(.24,1))
        path("-120 12Q-60 2 0 0Q16 -13 41 -10 Q58 -54 92 -32 Q125 -37 136 -4 Q220 1 282 7L18 14Z","ffffff",o=R(.07,.24) if x<850 else R(.26,.63))
        line("-30 25L175 17","ffffff",2,.42)
        end()
def save():
    add('<pattern id="paper" width="213" height="211" patternUnits="userSpaceOnUse">')
    for c in ("ffffff","151b26"):
        for k in range(4):
            d=" ".join(f'M{R(0,213):.1f} {R(0,211):.1f}l{R(.4,2.8):.1f} {R(-1,1):.1f}' for _ in range(575))
            add(f'<path d="{d}" stroke="#{c}" opacity="{.035+.023*k}" stroke-width="1.05"/>')
    add('</pattern>');rect(0,0,1600,900,"url(#paper)")
    add('</svg>')
    (out/f'{len(index)-1:02}.svg').write_text(''.join(S))
def sun(x,y,r,c='ffde89'):
    for i in range(6,0,-1):dot(x,y,r*(1+i*.27),c,o=.055)
    dot(x,y,r,c)
def birds(x,y,n,c=ink):
    for i in range(n):
        group(x+R(-120,120),y+R(-50,50),R(.45,1.15),R(-18,18))
        path("-26 -11Q-13 -12 0 -3 Q9 -14 24 -13Q5 -6 0 3 Q-8 -6 -26 -11",c);end()
def mountain(points,c,d,snow=None):
    coords=[points[0]]
    for (x,y),(u,v) in zip(points,points[1:]):
        m=int((u-x)/9)+1
        for i in range(1,m):
            coords.append((round(x+(u-x)*i/m),round(y+(v-y)*i/m+R(-7,7))))
        coords.append((u,v))
    path('L'.join('%s %s'%p for p in coords)+'V910H0Z',c)
    for i in range(2,len(coords)-2):
        x,y=coords[i];u,v=coords[i+2]
        if v>y:
            path(f"{x} {y}L{coords[i+1][0]} {coords[i+1][1]}L{u} {v}l{R(-90,40):.0f} {R(20,180):.0f}Z",d,o=R(.2,.72))
    if snow:
        for (x,y),(u,v),(xx,yy) in zip(points,points[1:],points[2:]):
            if v<min(y,yy)-60:
                group(u,v)
                path(f"0 0L{.56*(xx-u)} {.56*(yy-v)}L26 39L37 74L8 25L-22 80L-16 39L{.52*(x-u)} {.52*(y-v)}Z",snow);end()
def hills(h,c,d):
    mountain([(0,h),(250,h-27),(450,h+18),(740,h-35),(900,h-26),(1050,h-95),(1170,h-65),(1440,h-190),(1610,h-157)],c,d)
def water(y,c,d,l=iv):
    rect(0,y,1600,900-y,grad("water",c,d))
    for _ in range(435):
        x,v=R(0,1600),R(y,900)
        line(f"{x:.1f} {v:.1f}h{R(5,95):.1f}",pick([l,l,d]),R(.6,3.5),R(.2,.8))
def pine(x,y,h,c):
    group(x,y,h/100)
    path("-2 0V-25L-27 -19L-13 -32L-23 -31L-11 -49L-17 -46L-8 -65L-13 -62L0 -100L11 -65L7 -68L17 -48L12 -52L21 -34L14 -37L28 -19L2 -25V0Z",c);end()
def forest(y,c,m=140):
    rect(0,y,1600,900-y,c)
    for j in range(126):
        x=R(0,1620);pine(x,y+20,R(45,m*(1 if x>880 else .68)),c)
def grass(y,c,d,f=None):
    rect(0,y,1600,900-y,c)
    for j in range(360):
        x=R(0,1610);v=R(y+8,905);h=R(22,94)
        group(round(x),round(v),h/80,R(-32,18))
        path("0 0Q-6 -39 -32 -57Q-9 -44 0 -25L-2 -78L5 -24Q14 -51 31 -58Q10 -37 8 1",pick([c,d]),o=.83)
        if f and R(0,1)<.29:
            dot(0,-78,R(4,13),pick(f),R(4,9));dot(-1,-77,2,gold)
        end()
def building(x,y,w,h,c,shade,roof,windows,light=iv):
    group(x,y)
    rect(0,-h,w,h,c);rect(w*.77,-h,.23*w,h,shade)
    path(f"-5 {-h}l{w*.25} -22h{w*.68}l{w*.07+10} 22Z",roof)
    rect(0,-h,w,6,ink,o=.2)
    for v in range(20,h-10,38):
        for i in range(10,int(w*.75)-10,25):
            rect(i,v-h,12,19,windows,1)
            if R(0,1)<.32:rect(i+2,v-h+3,8,15,light)
            rect(i-2,v-h+19,16,3,shade)
    end()
def wheel(x,y,r,c=ink):
    dot(x,y,r,c);dot(x,y,.63*r,'8e9390');dot(x,y,.49*r,iv);dot(x,y,.3*r,c);dot(x-2,y-2,.16*r,'c9c7b9')
def windows(x,y,n,w,h,c=ink):
    for i in range(n):
        a=x+(w+6)*i
        rect(a-2,y-2,w+4,h+4,iv,3)
        rect(a,y,w,h,c,2)
        path(f"{a+3} {y+h-2}l{.35*w} {-h+3}h{w*.31}l{-.35*w} {h-3}Z","ffffff",o=.2)
        rect(a,y+h*.65,w,2,ink,o=.4)
def car(x,y,z,a,c):
    group(x,y,z,a)
    dot(0,2,151,ink,10,o=.3)
    path("-150 -24L-146 -63L-113 -73Q-94 -103 -62 -116Q-24 -126 30 -115L88 -71Q138 -65 146 -52L151 -19L-148 -16Z",c)
    path("-102 -77Q-74 -117 -27 -111L-21 -78Z M-14 -111Q27 -116 72 -75L-12 -78Z",ink,iv,3)
    path("-64 -80L-37 -110H-50L-83 -80M54 -78L15 -109H-6L30 -78","abc8bc",o=.68)
    line("-140 -63L112 -61L139 -53",iv,3)
    line("-16 -71L-14 -26H54L65 -67",ink,2,.6)
    rect(-5,-65,18,4,iv);dot(62,-72,11,c,6)
    rect(-156,-27,312,10,"dfd6ba",5);rect(-147,-57,14,18,"961c1d",4);dot(140,-46,8,iv,13)
    for u in (-91,92):
        dot(u,-21,35,ink,32);wheel(u,-20,28)
    end()
def spokes(x,y,r):
    dot(x,y,r,ink);dot(x,y,r*.92,"d2dbce")
    dot(x,y,r*.88,"768e89")
    for i in range(16):
        group(x,y,1,22.5*i);line(f"0 0V{-r*.89}",iv,1.4,.86);end()
    dot(x,y,r*.14,ink)
def luggage(x,y,w,h,c,a=0):
    group(x,y,1,a)
    line(f"{w*.41} 0v-15h{w*.18}v15","684539",8)
    rect(-3,-3,w+6,h+6,"5a3b31",10);rect(0,0,w,h,c,7)
    rect(0,h*.67,w,h*.33,"5e3531",6,.32)
    rect(1,8,w-2,3,iv,o=.6)
    for u in [w*.17,w*.79]:
        rect(u,0,w*.06,h,"6c4231")
        rect(u-2,h*.36,w*.06+4,15,"efb962",2)
        rect(u+2,h*.36+4,w*.06-4,7,"61422e")
    for u,v in [(0,0),(0,h-14),(w-20,0),(w-20,h-14)]: rect(u,v,20,14,"744534",4)
    end()
# 00 • Bernina
start("冰川下的红色慢车","列车 雪山 火车叨位去 稻香 旅行","b8deed","fff5d7")
sun(1125,246,96,iv)
mountain([(0,612),(260,578),(520,627),(835,561),(1020,330),(1120,411),(1365,135),(1510,295),(1610,230)],"91b1c1","5f7d9c","fffbee")
mountain([(0,647),(240,610),(445,680),(820,609),(1110,485),(1290,554),(1610,334)],"588996","255772")
forest(789,"305962",171)
group(0,715,1,-5)
rect(-20,0,1640,42,'906257')
for x in range(-5,1610,206):
    group(x,37)
    path("0 300V0H207V300H181V118C181 3 25 3 25 118V300Z","ae7962")
    line("18 245V116C18 -9 188 -9 188 116V245","ecc891",12)
    path("0 0H207V13H12V300H0Z","663e41")
    end()
line("0 0H1620",ink,12)
for x in range(673,1570,218):
    group(x,-6)
    rect(0,-52,213,50,red,6);rect(4,-59,204,9,ink,5)
    windows(9,-43,7,22,19)
    rect(1,-17,211,4,iv)
    for u in [22,162]:rect(u,-5,31,10,ink,4)
    end()
for x in range(100,1570,238):
    rect(x,-102,5,102,ink);line(f"{x-15} -94h45l-28 21",ink)
line("0 -92Q180 -73 338 -92T814 -92T1290 -92T1766 -92",ink)
end()
for _ in range(85):
    x=R(0,1610);pine(x,922,R(120,340) if x>1400 or x<280 else R(40,132),pick(['142f43','234748','ac542e','cf7628']))
save()
# 01 • Amalfi
start("发卡弯上的柠檬黄","公路 汽车 山海 一路向北 自由","bfdfeb","fff3cb")
sun(1050,326,85);birds(1240,330,6)
hills(616,"a1bec3","73989e");water(627,"77bebd","257d90")
path("825 701L983 653L1024 570L1140 538L1220 508L1310 410L1408 441L1599 323V901H697Z","aabd73")
for i in range(13):
    x=R(1060,1570);y=603-(x-1060)*.32
    building(x,y,54,random.randint(34,70),pick([iv,"ffc790","ecc36a"]),"bd7654","b84e31",ink)
for x,y,h in [(1002,626,109),(1320,542,193),(1513,508,230),(1565,519,292),(920,687,78)]:
    dot(x,y-h/2,17,"204e4e",h/2);dot(x-6,y-h/2,9,"37685b",h/2-10)
path("0 865Q406 650 1331 620L1620 540V905H0Z","6c803e")
path("129 908C250 694 924 729 1364 621Q1485 598 1317 568L1237 551Q1812 594 1337 709Q943 786 832 910Z","646577",iv,10)
line("441 900Q479 817 1007 723T1447 599",iv,5,.86)
for x in range(360,1270,98):
    y=770-(x-360)*.118;rect(x,y-33,10,40,iv);rect(x,y-27,10,11,red)
car(1168,694,.94,-9,"ffb611");grass(894,"36543d","a69b38",[iv,red]);save()
# 02 • Himalayan coach
start("穿过茶园的长途巴士","老巴士 远方 茶园 梯田 旅行","dfdfcd","fff1c4")
sun(1110,284,119,"f6b86f")
hills(605,"c6b892","a99879")
mountain([(0,685),(390,619),(640,665),(986,535),(1190,550),(1450,347),(1610,301)],"819e82","587e70")
for x,y,z in [(1040,540,.86),(1436,427,.53),(965,562,.4)]:
    group(x,y,z);rect(-36,-101,72,110,"b86336")
    for i in range(3):
        group(0,-48*i,1-.18*i)
        path("-79 -27Q-19 -39 0 -69Q23 -39 79 -27H-79","4a4942")
        rect(-40,-26,80,30,"e3ad63");windows(-30,-22,3,16,19);end()
    line("0 -132V-175",ink,4);end()
path("0 706Q290 555 650 680Q1124 731 1605 450V900H0Z","62835c")
for j in range(6):
    line(f"0 {689+29*j}Q270 {592+28*j} 650 {668+32*j}Q1140 {743+17*j} 1620 {460+31*j}","abb351",13)
path("0 902L1602 686V902Z","b38d69")
group(1235,761,1,-7)
dot(0,3,264,ink,14,o=.5)
rect(-236,-201,468,179,"b23529",25);rect(-236,-185,468,118,"f1c767",14)
rect(-233,-206,460,16,iv,7)
windows(-220,-170,9,32,61);windows(128,-171,1,89,74)
rect(127,-96,92,64,"21505a");line("172 -169V-97",iv,4)
rect(-233,-92,349,10,red);rect(-238,-35,480,13,"c0baa0",5)
for u in [-153,143]:wheel(u,-23,39)
for u in [-179,-72,38]:luggage(u,-250,98,42,pick(["875137","946653","cf8831"]))
line("-205 -205V-230H175V-205M-210 -214H190",ink,5)
dot(216,-57,12,iv);line("216 -150H247V-136",ink,5);rect(240,-140,14,24,ink,4)
end();grass(873,"254d41","8a9b44",["f3bd59"]);save()
# 03 • cafe racer
def city(y,c,lit,decay=1):
    x=-20
    while x<1610:
        w=random.randint(40,105)
        h=random.randint(85,int((195 if x<850 else 380)*decay))
        rect(x,y-h,w,h,c)
        if R(0,1)<.5:
            rect(x+6,y-h-14,w*.6,14,c);rect(x+17,y-h-52,3,48,c)
            dot(x+18,y-h-52,2,red)
        for i in range(5,w-10,14):
            for j in range(10,h-10,19):
                if R(0,1)<.46:rect(x+i,y-h+j,8,9,pick(lit),o=R(.22,1))
        x+=w+R(1,13)
start("夜风掠过高架桥","机车 摩托 夜曲 漂移 逆鳞","182340","d57a75",True,0)
sun(1053,298,89,"ffd19c")
city(749,"414163",["ed8572","ffba83","83bbce"])
city(780,"232f4e",["e0b25a","99dbda"],.77)
rect(0,733,1600,180,"121b30");line("0 685H1600M0 713H1600","6b6b85",9)
for x in range(0,1600,137):rect(x,677,11,73,"32384d")
for _ in range(98):
    x,y=R(-200,1490),R(688,900)
    line(f"{x} {y}h{R(46,330)}",pick(["e39071","fac093","8582a0"]),R(1,6),.37)
group(1192,710,1.12)
dot(8,55,271,"090f1c",12)
path("174 -60L461 -107V68L165 -42Z","ffd473",o=.25)
for x in [-122,141]:
    wheel(x,0,57,"101827")
    line(f"{x-54} -17q42 -83 110 -9","eb5134",8)
line("-121 0L-18 -8L100 -94L144 0M-124 1L-56 -69H68L23 0Z","9eacb4",13)
path("-190 -95L-44 -78Q10 -132 63 -109L110 -77L48 -47L-39 -31L-177 -72Z",red)
line("-170 -81L-12 -59L53 -69",gold,5)
line("-143 13L31 0","3f5365",23);line("-143 8L18 -4","b2c1c5",4)
dot(106,-78,18,iv,13)
# rider crouched into the wind
line("-51 -88L13 -63L-41 -7H-15","151932",26)
path("-84 -93Q-68 -150 18 -170L33 -141Q-4 -132 -21 -87Z","dc5d32")
line("4 -154L19 -99L95 -99","282d43",20)
dot(50,-161,36,"ffb939");path("30 -175L82 -170L86 -149L43 -143Z","17233f")
line("53 -164L84 -163",iv,4)
path("13 -161Q-36 -141 -77 -166T-249 -144Q-165 -167 -98 -146T13 -147Z","d23939")
dot(-178,-83,7,"ff7542");end()
line("0 840H1600","eeb174",8);save()
# 04 • summer bike
start("风车停在夏天里","单车 脚踏车 花田 晴天 简单爱 麦芽糖","c4e6e9","fff3cf")
birds(1104,345,7,"537f80")
hills(633,"a9c8b0","80b2a6")
path("0 634Q310 574 717 648Q1250 538 1600 557V900H0Z","b7bb5c")
for i in range(23):
    line(f"{R(-300,1800)} 900L913 628",pick(["ffcf66","dcc342","709454"]),R(9,44))
group(1386,590)
path("-76 0L-36 -196H36L76 0Z","fff0c7");path("35 -196L76 0H16L11 -196Z","cc9975")
path("-58 -193L0 -256L60 -193Z","924138")
rect(-15,-41,30,41,"633f36",9)
for a in range(28,360,90):
    group(0,-179,1,a)
    line("0 0V-163","613935",6);rect(-33,-167,32,125,"fff7d6")
    for y in range(-167,-40,14):line(f"-33 {y}H0","9d6139",2)
    line("-33 -167V-42","985430",3);end()
dot(0,-179,13,"583d32");end()
grass(803,"638549","86a050",["db502e","ffdf8d"])
group(1105,684,1.09,-4)
for x in [-126,132]:spokes(x,0,86)
line("-126 0L-48 -112L1 17L-126 0M-48 -111H100L1 17M132 0L81 -169L51 -182","b93829",10)
line("-48 -112L-62 -149M78 -168Q59 -200 29 -178",ink,8)
line("-95 -153L-37 -148",ink,15)
line("-127 12L-3 33Q44 34 19 2L-126 -8Z",ink,4)
dot(0,16,20,ink);dot(0,16,13,iv);line("-7 -14L8 48H28",ink,6)
line("-217 -58H-109L-127 1",ink,5)
path("103 -117L111 -70L187 -70L199 -117Z","ab6936",ink,3)
for v in range(-110,-72,7):line(f"111 {v}h76","edb668",3)
for i in range(32):
    x=R(110,197);y=R(-197,-123)
    line(f"142 -119L{x} {y}","386845",2)
    dot(x,y,R(4,11),pick([iv,iv,gold,red,"dd613a"]))
end();grass(890,"345338","73862f",["ef5133",iv,gold]);save()
# 05 • terminus
start("月台上最后一盏灯","蒸汽火车 车站 等待 伦敦 夜曲 说好不哭","12253c","947068",True,0)
city(804,"374553",["f8c27a","e88c68"],.83)
for i in range(52):
    dot(1210-i*11,442-i*2+R(-36,28),R(32,82),"afb4b1",o=.035+i*.002)
rect(0,796,1600,120,"272738")
for x in range(50,1601,172):line(f"{x} 897L982 666","bb9473",5,.43)
group(1162,697)
rect(-513,-152,351,145,"752e34",5)
windows(-506,-134,8,35,64,"e19e59")
rect(-526,-164,374,21,"101c2c",8)
rect(-513,-15,354,41,"101c2c",7)
for u in [-466,-393,-264,-197]:wheel(u,47,39)
rect(-524,86,869,9,"111927")
rect(-182,-216,181,226,"172534");windows(-155,-194,2,53,61,"edb052")
rect(-210,-220,242,11,"455460",4)
rect(-40,-138,274,143,grad("boiler","5b6571","182232","0c1729"),35)
for x in (18,105,170):line(f"{x} -136V0","b27646",6)
for x in (-125,-8,105):
    wheel(x,40,49);dot(x,41,31,"9c4434")
line("-134 41H100L185 13","d49e71",9)
rect(149,-229,45,100,"122130");rect(140,-233,64,19,"b87542",3)
dot(227,-69,78,"172433",95);dot(227,-69,61,"886849",76);dot(227,-69,57,"283240",71)
rect(152,9,159,33,"b73e2d",4)
sun(229,-92,22,"ffdc86");end()
path("884 0H1600V68Q1042 86 997 430L970 677H939V201L878 117Z","101d2b")
line("977 423Q1039 81 1587 47","c19163",7)
line("1063 58H1498V177M1373 66V132",ink,12)
dot(1372,228,119,"0e1726");dot(1372,228,106,"bd8552");dot(1372,228,97,"ffdfac")
for a in range(0,360,30):
    group(1372,228,1,a);rect(-2,-88,4,13,ink);end()
line("1328 194L1372 228L1393 160",ink,9);dot(1372,228,8,red)
for x in (485,782,969):
    h=614-(x-485)*.16;rect(x-4,h,8,800-h,"0e1d29")
    sun(x,h,14,"ffcf6a");path(f"{x-25} {h-8}l25 -24l25 24Z",ink)
save()
# 06 • cherry blossom crossing
def tree(x,y,z,bark,leaves):
    group(x,y,z)
    path("-27 0Q10 -80 -42 -237L-155 -291L-185 -344L-139 -300L-52 -274L-122 -413L-81 -364L-45 -410L-66 -338L-8 -233Q32 -329 16 -430L44 -363L104 -414L44 -338L27 -276L157 -330L101 -275L16 -226Q-4 -126 39 0Z",bark)
    for i in range(35):
        a=R(0,6.28);r=R(.17,1)
        u,v=185*math.cos(a)*r,-372+129*math.sin(a)*r
        c=pick(leaves)
        for k in range(9):dot(round(u+R(-47,48)),round(v+R(-39,35)),R(6,39),c,o=R(.64,.99))
    end()
start("樱花经过平交道","樱花 铁轨 站台 珊瑚海 花海 等你下课","d4eaf4","fff3eb")
mountain([(0,650),(650,615),(1010,463),(1110,307),(1171,307),(1280,454),(1610,630)],"9eabc6","859abc","fffefa")
path("1010 463L1110 307H1171L1280 454L1185 397L1196 426L1146 384L1118 428L1120 389Z","fff5f0")
water(615,"85bfcb","446f99")
for x in range(0,1600,132):
    building(x,R(766,798),122,random.randint(51,103),pick([iv,"e08c77","ece4db"]),"b48773","464960",ink)
tree(1527,788,1.51,"47354b",["cf7a91","fda3ae","ffb9ba","ffd5cc"])
path("0 900V796L1600 643V900Z","565464")
for y in [822,895]:
    line(f"0 {y}l1600 -153",ink,17);line(f"0 {y-7}l1600 -153",iv,4)
for x,y,z in [(674,724,.35),(1214,774,1)]:
    group(x,y,z)
    rect(-13,-378,26,378,"f5ba4d")
    for a in range(0,360,50):rect(-13,-a-22,26,20,ink)
    for a in [47,-47]:
        group(0,-366,1,a);rect(-15,-114,30,228,ink);rect(-15,-70,30,140,gold);end()
    rect(-91,-274,182,87,ink,29)
    for u in [-46,46]:
        dot(u,-231,34,"090f20");dot(u,-231,28,"ff4334" if u<0 else "682831")
        dot(u-7,-243,8,"febca6",5,.6)
    end()
line("0 771L1600 608","252938",6)
for i in range(126):
    dot(R(840,1600),R(256,865),R(2,9),pick(["ffbfc7","fff0e8","e899b6"]),3)
grass(885,"253e43","657252",["eda4ad",iv]);save()
# 07 • barnstormer
start("双翼掠过云脊","飞机 飞行 梦想 超人不会飞 我要夏天","94d7e7","fff3cf")
sun(1392,240,110,"fff8d5")
def clouds(y,c,d):
    for x in range(-50,1750,60):
        u=R(y-50,y+40)
        if x>1360:u-=105
        dot(x,u,139,d);dot(x-17,u-35,121,c)
    rect(0,y-4,1600,905-y,c)
clouds(768,"fff4d2","e0c3ac")
clouds(880,"8ac1c9","76acbc")
for j in range(4):line(f"0 {717+j*37}Q530 {780+j*12} 1052 487",iv,R(3,14),.7)
group(1190,450,1.12,-16)
path("-210 7L-256 -89Q-199 -110 -157 -29L119 -59Q229 -75 214 31Q123 81 -210 7","ce3929")
path("-232 2Q-10 0 184 -6L204 19L-161 15Z",iv)
path("-125 1L-258 26L-287 12L-174 -6Z",red)
path("-81 -39Q-57 -95 -9 -97Q24 -94 24 -46Z","356373",iv,4)
line("-35 -96V-48",iv,4)
for x in (32,121):
    line(f"{x-70} -116l102 167M{x+50} -111L{x-40} 66",ink,5)
path("-172 -123L175 -155Q232 -160 258 -137L-95 -103Z","991d20")
path("-172 -123L124 -164Q176 -171 216 -154L-147 -115Z","ffb439")
path("-177 128L82 26L193 29L-66 143Q-168 161 -177 128","e34128")
line("-150 134L95 31","ffc85a",7)
line("81 50L120 115L156 45",ink,7);wheel(115,112,25)
rect(171,-59,39,102,"233047",12)
dot(222,-8,32,iv,160,.26);line("236 -146L211 130",iv,6,.77);dot(222,-6,27,"e59333",20);end()
birds(1467,644,5,"658499");save()
# 08 • embarkation
start("旧皮箱等一班远洋船","行李箱 轮船 远方 码头 水手怕水","e0e4dc","ffdda6")
sun(1001,434,114,"ffa873");water(630,"6ba8ae","224d5a")
birds(1032,232,6,"7b6659")
group(1180,539,.81)
path("-471 -34H482L358 95H-319Z","233247")
path("-341 74H381L361 95H-321Z",red)
for y,w in [(-100,693),(-157,554),(-216,430)]:
    rect(-w/2,y,w,64,iv,7)
    for x in range(17,w-21,34):rect(x-w/2,y+14,20,29,"305368",3)
    line(f"{-w/2-10} {y}h{w+20}","b53b2c",6)
for x in [-137,0,137]:
    group(x,-216,1,-11);rect(-35,-99,74,102,red);rect(-35,-101,74,28,ink);end()
line("-404 -34V-326L358 -303V-34M-404 -326L-236 -120M358 -303L226 -128",ink,5)
for x in range(-410,436,34):dot(x,1,6,iv)
end()
rect(0,745,1600,160,"986547")
for i in range(-600,1950,129):line(f"{i} 900l{(958-i)*.32} -155","653e32",5)
for x in range(100,1620,491):
    rect(x-27,653,54,151,"683d30",9);dot(x,653,27,"dfa464",8)
    if x<1300:line(f"{x} 676q246 183 491 0","caa275",10)
luggage(1048,662,348,164,"bd6740",1)
luggage(1091,531,272,131,"447974",-2)
luggage(984,593,124,234,"c78747",-9)
dot(1240,525,143,"b47837",27);rect(1153,445,174,77,"e4ab55",29)
rect(1153,489,174,29,red,5);dot(1240,521,148,"f2bd69",14)
path("1204 670L1244 686L1232 739L1180 722Z",iv);dot(1203,680,3,ink);save()
# 09 • Vespa
start("海港午后的薄荷汽水","机车 摩托 港湾 夏天 珊瑚海","b8e6ec","fff2ca")
mountain([(0,620),(550,633),(890,585),(1150,421),(1355,473),(1610,220)],"9db588","57836d")
for k in range(4):
    for x in range(925+k*58,1600,86):
        building(x,637-k*76,85,random.randint(78,138),pick([iv,"f5ab73","f78b64","f4cd78"]),"bf7755","ab3b2b","315460")
water(633,"60b6b6","37878e")
for x in (477,718):
    group(x,719,R(.54,1.1));path("-82 -18H54L29 0H-47Z",ink)
    path("-7 -172V-25H-66ZM2 -113V-25H52Z",iv);end()
rect(0,769,1600,141,"f2dca5")
for j in range(42):rect(R(0,1600),R(786,901),R(17,120),4,"b89a72")
for x in range(0,1610,239):rect(x,679,36,110,"fff6d6")
rect(0,666,1600,21,"fcf1d0")
group(1185,723,1.19)
dot(0,53,243,"7d6551",12,.5)
for x in (-125,136):wheel(x,0,50)
path("-204 1Q-202 -119 -78 -111Q-26 -95 -22 -14H56Q104 -15 86 -194Q161 -105 102 -10Q84 12 53 15H-11Q-118 26 -204 1Z","2b968a",ink,4)
path("-197 -16Q-156 -140 -49 -53L-35 -16Z","68ccad")
path("71 -12Q104 -100 196 -24L152 -38L173 -12Z","42b99e",ink,4)
line("-177 -105L-41 -101","6b3929",19)
line("100 -173L50 -189M92 -173L51 -237",ink,8)
dot(47,-239,19,ink,13);dot(110,-171,23,"268573");dot(127,-171,10,iv,19)
for y in (-56,-44,-32):line(f"-142 {y}h43","246960",5)
line("-164 22H-65","a49687",13)
line("-228 -107H-151L-137 -72",ink,6);luggage(-221,-169,101,59,"bd5737");end()
tree(1644,683,1.55,"664133",["185951","508848","89a83f"]);save()
# 10 • launch
start("倒数后的第一道光","火箭 星空 未来 星晴 宇宙","112039","71558c",True,0)
hills(688,"323552","282b49")
forest(812,"111e32",108)
for x in range(0,1600,67):dot(x,782+R(-8,13),R(1,4),"ffcd77")
for i in range(14):
    v=749-i*29
    dot(1182+R(-52,52),v,170-i*9,pick(["ce987d","eabb9f","dbb5af"]),o=.62)
sun(1188,432,61,"ff9150")
group(1188,353,1.16)
path("-26 0L0 230L26 0Z","ffb137")
path("-19 0L0 136L19 0Z","ffffc4")
path("-28 0V-131Q-25 -179 0 -222Q25 -179 28 -131V0Z",grad("fuse","d29369","ffefd4","9594a7",a=1,b=0))
rect(-28,-109,56,29,ink);rect(-28,-20,56,21,ink)
for s in (-1,1):
    group(0,0,s,0,1)
    path("27 -83L54 -6H27Z",red)
    end()
end()
for i in range(120):
    x=R(600,1720);y=R(774,967)-137*math.exp(-((x-1190)/310)**2)
    dot(x,y,R(35,134),pick(["b78685","5a5774","3e4561","7a6383"]) if y>707 else pick(["ffbf78","f7b67e","ed9475"]),o=.85)
for i in range(145):
    x=R(960,1420);v=R(450,752);line(f"{x} {v}l{(x-1190)/21} 13","ffb771",R(.6,3),.7)
save()
# 11 • tram
start("石板坡的第一班电车","电车 老街 城市 里斯本 手写的从前","c1dfef","fff0ce")
birds(1035,265,4)
for i in range(17):
    x=104*i;h= random.randint(73,142) if x<910 else int(143+(x-910)*.72)
    building(x,733,106,h,pick(["f4c786","e78b58","ffeecc","f3ab8b"]),"b46949","942e2a","394652")
path("0 714L1600 644V905H0Z","c08c69")
for i in range(132):
    x=R(0,1600);y=R(724,900)
    line(f"{x} {y}h{R(12,69)}","805950",4,.4)
for x in [1769,2332]:
    line(f"612 700L{x} 900",ink,11);line(f"612 700L{x} 900","e9cb94",3)
line("0 567L1610 337M892 0L1183 398L1598 482",ink,3)
line("1146 476L1234 406L1154 368L1081 421L1146 476",ink,7)
group(1209,625,1,-3)
rect(-146,68,276,95,ink,11)
path("-155 -171L-328 -53V88L-155 142Z","9e6327",ink,4)
for i in range(6):
    u=-178-26*i
    rect(u,-130+i*15,19,106-i*8,ink)
rect(-154,-178,297,307,"f6b72f",24)
rect(-155,-147,300,157,"fff2b5",14);windows(-142,-128,3,87,113)
rect(-168,-183,326,29,"713928",12)
line("-162 -177L-330 -68",ink,9)
rect(-133,85,265,14,"994330");rect(-151,107,289,21,ink,5)
for x in (-116,112):dot(x,53,11,red)
dot(-6,49,31,ink);sun(-6,49,22,iv)
for x in range(-112,123,21):rect(x,117,9,42,"785739")
end()
path("0 788L665 708L0 742Z",iv);save()
# 12 • desert
start("穿越红沙丘","吉普 沙漠 公路 旅行 以父之名","ffdda7","fff3c9")
sun(1154,361,172,"ff9b51")
mountain([(0,652),(360,604),(540,627),(912,575),(1083,514),(1371,541),(1466,411),(1610,388)],"e4a266","c77851")
path("0 679Q266 521 677 639T1600 555V900H0Z","efb85f")
path("75 900Q533 696 1166 683T1630 521V910Z","bd5935")
path("0 900V757Q324 593 654 686T1600 802V905Z","da8741")
path("0 895Q241 847 834 733T1600 512V920H0Z","ffbd65")
for y in (655,681):
    line(f"0 {y+229}Q667 {y+68} 940 {y+22}L1120 {y-8}","c67937",9)
for j in range(91):
    x=R(504,1090)
    dot(x,764-(x-493)*.17+R(-61,19),R(5,42),"fce2a3",o=.4)
group(1220,592,1.06,-14)
dot(0,12,213,"ac5b36",17)
rect(-183,-103,373,91,"a74928",8)
path("-168 -101V-182H74L117 -102Z","e99943")
windows(-153,-169,3,67,54)
path("66 -169H73L103 -114H66Z",ink)
rect(-185,-92,375,20,"ffe19a")
line("-173 -186H81M-139 -188V-212H27V-188",ink,9)
luggage(-105,-233,94,43,"926447")
rect(-211,-128,39,99,ink,5)
for x in [-107,119]:wheel(x,-5,51)
rect(172,-76,19,28,iv,3);line("139 -42H213",ink,10);end()
for i in range(95):
    x=R(25,1600);y=R(810,900)
    line(f"{x} {y}l{R(20,110)} -8","d1783b",R(1,5),.57)
save()
# 13 • Arctic sled
start("越过极光与针叶林","极光 雪橇 北极 心愿 晚安","101d3a","5276a2",True,0)
for i in range(162):
    x=858+i*5
    y=200+116*math.sin(i/38)
    line(f"{x} {y}q-47 -32 -106 {-R(100,411)}","71ffcf",7,.06+.26*math.sin(i*.072)**2)
sun(1359,308,72,"fff3c4")
mountain([(0,637),(240,581),(567,688),(919,554),(1130,410),(1210,501),(1480,312),(1610,410)],"485685","303b63","c5ddee")
forest(713,"182842",157)
path("0 684Q262 616 589 683T1610 588V916H0Z",grad("snow","e2f2fd","6d92bd"))
for i in range(73):
    x,y=R(0,1600),R(772,908);line(f"{x} {y}l{R(11,80)} -7","feffff",R(1,6),.48)
for x in (17,75,1539,1607):pine(x,811,R(200,423),"152538")
for y in (784,802):line(f"0 {y+125}L981 {y}",iv,7,.6)
group(938,800,1.02,-2)
line("-84 10H94Q130 9 132 -18","342439",10)
line("-67 5L-114 -102H-138M-69 0L-71 -29H104L94 2","6b3230",9)
luggage(-8,-77,90,45,"ae5834")
path("-110 -92L-80 -137L-46 -133L-22 -49L-96 -49Z","e74432")
dot(-65,-150,24,ink);dot(-49,-146,12,"efbc93")
path("-96 -150Q-80 -204 -42 -164L-35 -147Z","ea4731")
line("-81 -112L-24 -83L25 -94",red,17)
line("-55 -46L-36 -13H-16",ink,18)
line("20 -94Q155 -29 475 -31",ink,3)
for x,y in [(198,-28),(322,-32),(469,-43)]:
    group(x,y,.92)
    path("-53 -17Q-94 -62 -84 -28Q-61 -27 -50 -2L-48 10L-95 35L-70 34L-28 13L23 13L53 33L76 33L37 5L62 -26L79 -30L61 -40L59 -52L46 -41L32 -56L34 -34L7 -13Z","17253a")
    path("45 -38L59 -30L32 8L16 15Z","dce9ef")
    line("17 -15L30 4",red,6);end()
end()
save()
# 14 • vanishing point
start("向山谷深处延伸的铁轨","铁路 信号灯 秋天 一路向北 枫","ebd8c0","ffe4ae")
sun(1090,471,108,"f9a54d")
hills(618,"bf957d","bd7855");forest(713,"805449",173)
path("0 669Q687 753 1096 648L1600 530V910H0Z","b06a37")
path("0 875L1096 641L1311 904H0Z","604743")
for i in range(41):
    t=(i/40)**2
    x=1096-1100*t;y=641+254*t
    line(f"{x} {y}l{1240*t} {42*t}","b58661",1+15*t)
for x in (189,1117):
    path(f"1096 640L{x} 906h49Z",ink)
    path(f"1096 640L{x} 906h18Z","f6c897")
for i in range(7):
    z=.82**i;u=1091-746*z;v=647+106*z
    group(u,v,z);rect(-6,-212,12,213,"633c33")
    line("-51 -194H51M-45 -211V-179M45 -211V-179",ink,6)
    line("43 -207Q104 -157 172 -182",ink,2);end()
tree(1541,814,1.53,"472827",["d83d22","f0ad26","c94422","e07224"])
rect(1300,382,21,445,ink)
rect(1246,268,128,265,ink,58)
for y,c in [(335,"a73832"),(409,"9a6d31"),(482,"4df3a6")]:
    dot(1310,y,39,"111d26");dot(1310,y,28,c)
    dot(1304,y-13,10,iv,4,.55)

for i in range(147):
    x=R(650,1627);y=R(586,906)
    group(x,y,1,R(-44,45));dot(0,0,R(4,14),pick(["e89327","aa351d","f6ad35"]),3);end()
save()
# 15 • approach lights
start("落地前的蓝色时刻","飞机 机场 归来 世界末日 说走就走","18244a","fa8753",True,0)
city(770,"343047",["ef815d","f9dc95","35839d"],.71)
rect(0,747,1600,155,"181d37")
for y in [763,821,881]:
    for x in range(0,1600,68):
        dot(x,y,6,"f4d88e",3)
        dot(x,y+19,3,"e98952",13,.43)
group(1422,743)
path("-42 0L-23 -258H20L42 0Z","0d162c")
path("-48 -221L-80 -287H84L53 -221Z","142039")
windows(-59,-274,4,26,32,"df904b")
rect(-90,-304,180,15,ink,5);rect(-15,-342,30,48,ink)
line("0 -392V-335",ink,5);dot(0,-392,7,"fb6158");end()
sun(1223,356,109,"ec9f6d")
group(1121,367,1.03,-10)
for direction in (-1,1):
    group(0,0,direction,0,1)
    path("0 14L88 0L304 -53L335 -80L330 -39L168 26L0 48Z","243454")
    path("0 31L333 -51L330 -39L88 44L0 53Z","111a32")
    path("0 -3L128 -32L150 -27L0 22Z","152544")
    end()

path("-14 22L-5 -94H5L14 22Z","31405c")
dot(0,35,35,"141f3a",45)
for x in (-113,113):
    dot(x,44,29,"1b263f");dot(x,45,21,"0e162c")
    line(f"{x*.42} 49v38","0b1327",7);rect(.42*x-10,76,19,25,"0b1327",4)
    sun(x*.68,37,6,"fffbd5")
dot(-332,-74,6,"fd3f35");dot(332,-74,6,"67ffdf")
line("-18 13L-2 8L17 12","e49f86",4);end()
save()
# 16 • canal
start("运河桥下的水上人家","小船 运河 阿姆斯特丹 半岛铁盒 旅行","d4e1dc","fff5db")
birds(1223,203,7)
for x in range(0,1600,112):
    h= random.randint(60,113) if x<875 else random.randint(232,382)
    c=pick(["9f4840","42696c","cc855d","773d3c"])
    building(x,693,108,h,c,"744332","533533",ink)
    if h>200:
        group(x,693-h)
        path("0 0V-23H16V-47H30V-75H45V-94H68V-75H82V-47H95V-23H108V0Z",c)
        rect(42,-52,24,35,iv);rect(46,-49,15,28,ink);end()
water(684,"78aaa5","1e575f")
path("0 758V649Q340 567 838 628L1075 664V746H792Q688 564 493 741H357Q238 589 0 758Z","754734")
line("0 645Q374 548 1075 655","e7ba87",14)
tree(904,661,.91,"583732",["51704a","9b9c2e","efab31"])
group(1176,757,1.18)
dot(0,65,296,"123944",17,.65)
path("-337 -37H291L217 53H-240Z","163746")
path("-333 -32H281L266 -13H-313Z",red)
rect(-206,-132,356,93,"d5985e",7)
windows(-185,-118,6,46,56,"294550")
rect(-222,-146,392,17,iv,5)
rect(113,-218,21,76,ink)
rect(107,-222,35,9,ink)
for x in [-190,-73,47,163]:
    dot(x,-13,22,ink);dot(x,-13,12,"b86346")
for i in range(46):
    x=R(-178,80);dot(x,R(-176,-149),R(5,14),pick([red,gold,"4e7547","db6237"]))
line("199 -46V-92H265V-45",iv,4)
end();save()
# 17 • dawn balloons
start("热气球之上的黎明","热气球 告白气球 梦想 远方 土耳其","bbd9e5","ffdfbc")
sun(1010,493,114,"fbb37e")
hills(651,"ca967e","b67872")
for y,c,d in [(731,"bb7260","98504c"),(847,"824958","623949"),(982,"442e43","272744")]:
    for i in range(23):
        x=R(-90,1640);h=R(61,197 if x>850 else 136)
        group(x,y,h/137)
        path("-92 33Q-14 -66 -26 -105L0 -132L29 -103L45 -39L108 34Z",c)
        path("0 -132L29 -103L45 -39L108 34H37L14 -32L17 4L-12 -27Z",d)
        path("-37 -96Q-16 -134 0 -144L40 -98Z",d);end()
    rect(0,y,1600,max(1,910-y),c)
def balloon(x,y,z,c,d,e):
    group(x,y,z)
    for xx in [-36,-12,12,36]:line(f"{xx} 185L{xx*.62} 252",ink,3)
    path("-26 242H26L21 275H-21Z","7c402a");rect(-27,242,54,9,"d38645")
    path("-38 196C-64 141 -180 67 -180 -39C-180 -233 180 -233 180 -39C180 67 64 141 38 196Z",c)
    for a,colr in [(1,d),(.66,e),(.27,c)]:
        group(0,0,a,0,1)
        path("-21 195C-44 118 -130 62 -128 -43C-128 -235 128 -235 128 -43C130 62 44 118 21 195Z",colr);end()
    path("-179 -49Q-36 15 179 -49L175 -3Q23 47 -175 -3Z",e,o=.75)
    rect(-38,188,76,17,"864035",7)
    for a in (-1,1):dot(11*a,233,7,ink)
    end()
balloon(893,469,.31,"8c724d","ffc96c","fcdba5")
balloon(1511,435,.45,"426777","68aaaa",iv)
balloon(1195,308,1.09,"a53332","eb582c","ffd079")
birds(1052,572,6,"844843")
save()
(out/"index.json").write_text(json.dumps(index,ensure_ascii=False,indent=2))
