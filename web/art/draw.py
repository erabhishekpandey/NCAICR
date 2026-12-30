"""Draws the pictures in static/art. Run: python web/art/draw.py"""
import math, random, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','static','art'); os.makedirs(OUT,exist_ok=True)
F=lambda v:f"{v:.1f}".rstrip('0').rstrip('.')
def poly(pts,fill,extra=''): return f'<path d="M{"L".join(F(x)+" "+F(y) for x,y in pts)}Z" fill="{fill}" {extra}/>'
def smooth(pts):
    d=f"M{F(pts[0][0])} {F(pts[0][1])}"
    for i in range(len(pts)-1):
        p0=pts[max(i-1,0)];p1=pts[i];p2=pts[i+1];p3=pts[min(i+2,len(pts)-1)]
        d+=f"C{F(p1[0]+(p2[0]-p0[0])/6)} {F(p1[1]+(p2[1]-p0[1])/6)} {F(p2[0]-(p3[0]-p1[0])/6)} {F(p2[1]-(p3[1]-p1[1])/6)} {F(p2[0])} {F(p2[1])}"
    return d
def hill(pts,bottom,fill,extra=''): return f'<path d="{smooth(pts)}V{bottom}H{F(pts[0][0])}Z" fill="{fill}" {extra}/>'
def grad(id,stops,v=True): return f'<linearGradient id="{id}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{o}" stop-color="{c}"'+(f' stop-opacity="{a}"' if a is not None else '')+'/>' for o,c,a in stops)+'</linearGradient>'
def save(n,w,h,body,defs='',attr=''):
    open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {attr}><defs>{defs}</defs>{body}</svg>')
R=random.Random(11)
def jag(a,b,n,amp):
    pts=[]
    for i in range(1,n):
        t=i/n; pts.append((a[0]+(b[0]-a[0])*t+R.uniform(-amp,amp), a[1]+(b[1]-a[1])*t+R.uniform(-amp,amp)*.8))
    return pts
def peak(x,y,wl,wr,base,c,snow=True):
    """c: rock lit, rock shade, snow lit, snow shade. Light comes from the right."""
    top=(x,y);L=(x-wl,base);Rr=(x+wr,base)
    ls=jag(top,L,7,wl*.045);rs=jag(top,Rr,7,wr*.045);sp=jag(top,(x+wl*.05,base),6,wl*.07)
    o=poly([top]+rs+[Rr,(x+wl*.05,base)]+sp[::-1],c[0])+poly([top]+ls+[L,(x+wl*.05,base)]+sp[::-1],c[1])
    if snow:
        r=rs[:4];s=sp[:3];l=ls[:4]
        edge=[(r[3][0]-wr*.05,r[3][1]-14),(r[2][0]-wr*.06,r[3][1]+6),(r[1][0]-wr*.02,r[2][1]+4),(s[2][0]+wr*.08,r[3][1]+10)]
        o+=poly([top]+r+edge+s[::-1],c[2])
        e2=[(l[3][0]+wl*.06,l[3][1]-12),(l[2][0]+wl*.05,l[3][1]+4),(l[1][0]+wl*.05,l[2][1]),(s[2][0]-wl*.06,l[3][1]+6)]
        o+=poly([top]+l+e2+[s[2]]+s[:2][::-1],c[3])
    return o
def tree(x,y,s,c1='#2f7a46',c2='#22613a'):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-3 0L-2-30H2L3 0Z" fill="#6b4a2c"/><path d="M-26-34c-8-14 4-28 14-28 4-14 24-14 28 0 14-2 20 16 12 28-8 12-46 12-54 0z" fill="{c2}"/><path d="M-8-40c-4-10 6-22 14-20 6-6 20 0 20 10 8 6 4 18-4 20-12 4-26 0-30-10z" fill="{c1}"/></g>'
def house(x,y,s):
    return f'''<g transform="translate({x} {y}) scale({s})"><path d="M-6 0L-110 14H10z" fill="#0003"/><path d="M-60-52H34V0H-60z" fill="#f4e6cf"/><path d="M-60-20H34V0H-60z" fill="#c8693a"/><path d="M34-52L72-58V-6L34 0z" fill="#fff6e4"/><path d="M34-20L72-24V-6L34 0z" fill="#dd7d49"/>
<path d="M-74-46L-46-92H46L42-46z" fill="#7d4a2f"/><path d="M42-46L46-92 86-52z" fill="#a8683f"/><path d="M-70-52L-44-92H46" fill="none" stroke="#d99a62" stroke-width="2.5"/>
<path d="M-20-34H-2V0H-20z" fill="#5b3520"/><path d="M-48-38h16v14h-16zM8-38h16v14H8z" fill="#2f5d62"/><path d="M-40-38v14M16-38v14" stroke="#f4e6cf" stroke-width="2"/><path d="M48-42l12-2v16l-12 2z" fill="#3d7278"/></g>'''
def panel(x,y,s):
    g=''.join(f'<path d="M{-50+i*20-0} 0L{-34+i*20} -44" stroke="#8fc0dc" stroke-width="1.6"/>' for i in range(1,5))
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-46 30L-120 40H30L50 30z" fill="#0002"/><path d="M-20 0V30M30-10V30" stroke="#5a6b6e" stroke-width="5"/><path d="M-50 0L-34-44H66L50 0z" fill="#1d4f86"/><path d="M8-44H66L50 0H-24z" fill="#2f6fae"/>{g}<path d="M-42-22H58" stroke="#8fc0dc" stroke-width="1.6"/><path d="M-50 0L-34-44H66L50 0z" fill="none" stroke="#dfeaf0" stroke-width="3"/></g>'
SKIN='#a8683f'
def farmer(x,y,s,shirt,lower,hat='topi',flip=1):
    h={'topi':'<path d="M-9-79L-6-91 8-89 10-79z" fill="#c23b3b"/><path d="M-7-86l15 3" stroke="#f3d9a0" stroke-width="2"/>','straw':'<path d="M-22-78Q0-104 22-78Q0-84-22-78z" fill="#e7bd68"/><path d="M0-96Q14-92 22-78Q10-82 0-82z" fill="#f6d68c"/>','shawl':'<path d="M-12-66C-14-92 12-94 12-74L4-82-6-78-8-62z" fill="#d9483b"/>'}[hat]
    return f'''<g transform="translate({x} {y}) scale({s*flip} {s})"><path d="M-8 2Q-60 8-84 6-50-4 8-2z" fill="#0003"/><path d="M-13-34H12L15-2H4L0-24-5-2H-16z" fill="{lower}"/><path d="M-14-62Q0-68 13-62L14-30H-14z" fill="{shirt}"/><path d="M2-65Q9-65 13-62L14-30H4z" fill="#fff3"/><path d="M12-60Q26-48 28-34" fill="none" stroke="{shirt}" stroke-width="8" stroke-linecap="round"/><circle cx="28" cy="-32" r="4" fill="{SKIN}"/><path d="M-13-59Q-20-46-15-34" fill="none" stroke="{shirt}" stroke-width="8" stroke-linecap="round"/><circle cx="0" cy="-74" r="10" fill="{SKIN}"/>{h}</g>'''
def planter(x,y,s,shirt,lower,hat,flip=1):
    return f'''<g transform="translate({x} {y}) scale({s*flip} {s})"><ellipse cx="4" cy="3" rx="38" ry="5" fill="#0003"/><path d="M-16-36L-4-38 0 0H-8L-10-20-14 0H-22z" fill="{lower}"/><path d="M-20-40Q-14-58 14-52L20-42Q0-34-14-30z" fill="{shirt}"/><path d="M12-48Q22-30 22-10" fill="none" stroke="{shirt}" stroke-width="7" stroke-linecap="round"/><path d="M22-12V-4" stroke="{SKIN}" stroke-width="6" stroke-linecap="round"/><circle cx="25" cy="-50" r="9" fill="{SKIN}"/>{'<path d="M6-52Q24-78 44-50Q26-58 6-52z" fill="#f0ca78"/>' if hat=='straw' else '<path d="M14-50C14-68 36-66 34-52L26-58z" fill="#e2b13c"/>'}<path d="M22 0q-6-10-8-14M22 0q0-10 0-18M22 0q6-8 10-14" stroke="#8fce5a" stroke-width="2.5" fill="none"/></g>'''
def tuft(x,y,s,c): return f'<path d="M{F(x)} {F(y)}q{F(-2*s)} {F(-6*s)} {F(-5*s)} {F(-9*s)}M{F(x)} {F(y)}q0 {F(-7*s)} 0 {F(-12*s)}M{F(x)} {F(y)}q{F(2*s)} {F(-6*s)} {F(5*s)} {F(-9*s)}" stroke="{c}" stroke-width="{F(1.6*s**.5)}" fill="none" stroke-linecap="round"/>'
def terraces(shape,x0,x1,y0,y1,n,pal,wob,cid):
    """Bands of paddy that follow the slope, clipped to a hill."""
    o=f'<clipPath id="{cid}"><path d="{shape}"/></clipPath><g clip-path="url(#{cid})">'
    for k in range(n):
        t=k/n; y=y0+(y1-y0)*t**1.15
        pts=[(x, y+wob*math.sin(x/95+k*.45)+wob*.6*math.sin(x/41+k*.8)+ (x-(x0+x1)/2)**2/((x1-x0)*5.2)) for x in range(x0,x1+41,40)]
        d=smooth(pts)
        o+=f'<path d="{d}V{y1+400}H{x0}Z" fill="{pal[k%len(pal)]}"/><path d="{d}" fill="none" stroke="#1d5a35" stroke-opacity=".55" stroke-width="{2+3*t:.1f}" transform="translate(0 {2+2*t:.1f})"/><path d="{d}" fill="none" stroke="#e8f2a6" stroke-opacity=".75" stroke-width="{1.2+t:.1f}"/>'
    return o+'</g>'
SN=('#8aa9ae','#5f858f','#ffffff','#c3dbe2')
def range_(peaks,base,c): return ''.join(peak(x,y,a,b,base,c) for x,y,a,b in peaks)

# ---------------- hero
W,H=1600,760
defs=grad('sky',[(0,'#0d3b25',0),(.25,'#1c5a4c',.9),(.5,'#5f9a86',1),(.72,'#f2c46a',1),(1,'#ffe3a1',1)])+grad('mist',[(0,'#ffe3a1',0),(1,'#ffe3a1',.75)])+grad('water',[(0,'#ffe0a0',None),(1,'#6fb3b0',None)])+'<radialGradient id="glow"><stop offset="0" stop-color="#fff3c9" stop-opacity=".95"/><stop offset="1" stop-color="#ffd67a" stop-opacity="0"/></radialGradient>'
b='<rect width="1600" height="470" fill="url(#sky)"/><circle cx="1215" cy="235" r="210" fill="url(#glow)"/><circle cx="1215" cy="235" r="46" fill="#fff6d8"/>'
b+=range_([(60,300,190,170),(330,262,170,190),(560,285,160,170),(1480,270,180,190),(1330,300,150,160)],480,('#9db9b4','#7fa3a3','#fdf3dc','#cfe0dc'))
b+=range_([(190,235,180,190),(455,205,170,200),(720,170,210,220),(905,212,170,190),(1080,268,170,180)],500,SN)
b+='<rect y="330" width="1600" height="170" fill="url(#mist)"/>'
b+=hill([(0,392),(160,360),(330,398),(520,362),(700,402),(900,372),(1090,408),(1290,366),(1460,398),(1600,370)],760,'#6fa083')
b+=hill([(0,430),(200,412),(420,446),(640,418),(860,452),(1060,430),(1300,440),(1600,412)],760,'#4d8b66')
L=smooth([(-40,430),(80,400),(230,408),(390,462),(560,520),(760,560)])+'V760H-40Z'
b+=terraces(L,-80,800,398,700,13,['#8fbf4f','#6fae49','#a9cc5c','#5c9c45'],7,'hl')
Rr=smooth([(860,560),(1010,512),(1160,440),(1320,396),(1470,404),(1640,380)])+'V760H860Z'
b+=terraces(Rr,840,1680,392,700,13,['#7db54b','#a4ca58','#5fa046','#93c152'],7,'hr')
b+=house(1385,470,.72)+house(1490,486,.55)+tree(1300,470,.75)+tree(1545,480,.8)+tree(1440,452,.5)+house(150,470,.6)+tree(85,470,.8)+tree(215,480,.6)
# plain
b+=hill([(0,592),(260,566),(560,556),(820,560),(1080,556),(1360,566),(1600,588)],760,'#4e9440')
def quad(pts,f): return poly(pts,f)
for xs in [(-60,250,'#83ba4a',0),(265,560,'url(#water)',1),(575,860,'#9ccb55',0),(875,1150,'url(#water)',1),(1165,1640,'#79b347',0)]:
    a,c,f,w=xs; vx=800; k=.78
    y0,y1=580,640; pr=lambda x,y:(vx+(x-vx)*(k+(1-k)*(y-y0)/(y1-y0)),y)
    b+=quad([pr(a,y0),pr(c,y0),pr(c,y1),pr(a,y1)],f)
for a,c,f in [(-200,180,'url(#water)'),(200,720,'#a6d058'),(742,1290,'url(#water)'),(1312,1900,'#8cc24d')]:
    y0,y1=650,775;k=.8;pr=lambda x,y:(800+(x-800)*(k+(1-k)*(y-y0)/(y1-y0)),y)
    b+=quad([pr(a,y0),pr(c,y0),pr(c,y1),pr(a,y1)],f)
    for r,y in enumerate([664,686,712,744]):
        s=.8+r*.28;n=int((c-a)/(26+r*5))
        for i in range(n):
            x=a+14+(c-a-28)*i/max(n-1,1)
            if 'url' in f and (R.random()<.28 or (c==1290 and i>n*.55 and r<3)): continue
            X,_=pr(x,y);
            if -20<X<1620: b+=tuft(X+R.uniform(-3,3),y,s,'#3f8f3a' if 'url' in f else R.choice(['#4c9437','#3b8234','#6db044']))
for a,c in [(265,560),(875,1150)]:
    for y in (594,608,624):
        for i in range(16):
            x=a+8+(c-a-16)*i/15; X=800+(x-800)*(.78+.22*(y-580)/60)
            if R.random()>.2:b+=tuft(X,y,.55,'#4d9a45')
b+=panel(1090,618,.95)+planter(985,722,1.15,'#d9483b','#28506b','straw')+planter(1075,704,1.0,'#e58a2b','#7a2f4f','shawl')+farmer(640,690,1.05,'#f2efe6','#3b5a72','topi')+planter(1165,730,1.2,'#2b7f86','#4a3a5c','straw',-1)
b+='<path d="M500 250q9-9 17 0 8-9 17 0M560 275q7-7 13 0 6-7 13 0M590 238q6-6 11 0 5-6 11 0" stroke="#24564a" stroke-width="3" fill="none" stroke-linecap="round"/>'
save('hero',W,H,b,defs,'preserveAspectRatio="xMidYMax slice"')

# ---------------- card scenes, 600 x 380
S6=grad('s',[(0,'#bfe0dc',None),(1,'#fdeec4',None)]); SKY='<rect width="600" height="380" fill="url(#s)"/>'
def back(sun=(470,80),peaks=True):
    o=SKY+f'<circle cx="{sun[0]}" cy="{sun[1]}" r="30" fill="#fff8dd"/>'
    if peaks:o+=range_([(110,110,110,120),(270,80,120,130),(420,120,110,120),(560,105,110,110)],230,('#a9c2c1','#84a6aa','#ffffff','#d3e4e6'))
    return o+hill([(0,205),(120,185),(260,212),(400,188),(600,210)],380,'#7fb08c')+hill([(0,232),(180,220),(360,242),(600,222)],380,'#5a9a62')
leaf=lambda x,y,s,c='#3f8f3a',d='#2c6f33':f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0V-26" stroke="{d}" stroke-width="3"/><path d="M0-10Q-22-10-24-30-4-30 0-10z" fill="{d}"/><path d="M0-14Q22-14 24-36 4-36 0-14z" fill="{c}"/><path d="M0-24Q-10-34-2-48 10-38 0-24z" fill="{c}"/></g>'
# solar
b=back()+hill([(0,268),(300,258),(600,270)],380,'#8cc04f')
b+=panel(170,262,1.25)+panel(330,262,1.25)
b+='<path d="M0 320Q300 296 600 330V380H0z" fill="#9b6b3e"/><path d="M0 334Q300 310 600 344V362Q300 330 0 354z" fill="#5fb0c4"/><path d="M0 338Q300 314 600 348" stroke="#d7f1f2" stroke-width="3" fill="none"/>'
b+='<path d="M440 300V246h52" stroke="#4e6468" stroke-width="13" fill="none"/><path d="M440 300V246h52" stroke="#a9bcbf" stroke-width="5" fill="none"/><path d="M490 246q26 4 28 76" stroke="#8fd3df" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M490 246q26 4 28 76" stroke="#e6fafa" stroke-width="4" fill="none" stroke-linecap="round"/><rect x="418" y="286" width="44" height="28" rx="5" fill="#c23b3b"/><rect x="418" y="286" width="44" height="9" rx="4" fill="#e2665a"/>'
b+=''.join(leaf(20+i*58,378,.8) for i in range(11)); save('solar',600,380,b,S6)
# mulch
b=back((120,70))+'<path d="M0 262Q300 250 600 262V380H0z" fill="#6fae49"/>'
b+='<path d="M95 268H268L236 380H-10z" fill="#8a5a34"/><path d="M95 268H150L70 380H-10z" fill="#734829"/><path d="M332 268H505L610 380H364z" fill="#d9b45f"/><path d="M332 268H390L440 380H364z" fill="#bf9648"/>'
for i in range(90):
    t=R.random()**.7;y=272+t*104;x=340+t*28+R.random()*(160+t*76);a=R.uniform(-9,9);b+=f'<path d="M{F(x)} {F(y)}l{F(12+t*8)} {F(a)}" stroke="{R.choice(["#f4dc97","#a67c34","#ecca78"])}" stroke-width="2.4" stroke-linecap="round"/>'
b+=''.join(f'<path d="M{x} {y}l10 7 9-6 8 8" stroke="#4f2f19" stroke-width="2" fill="none"/>' for x,y in[(120,300),(70,340),(180,350),(160,318),(210,292)])
for y,s,o1,o2 in [(296,.65,0,0),(330,.95,-14,14),(372,1.3,-34,36)]:
    for i in range(3):
        b+=leaf(128+o1+i*52+(i-1)*s*8,y,s*.8,'#8aa94a','#6d8a3a')+leaf(372+o2+i*50+(i-1)*s*10,y,s*1.15)
b+=farmer(300,350,1.25,'#d9483b','#28506b','straw');save('mulch',600,380,b,S6)
# calendar with farmers
b=back((90,80))+hill([(0,262),(300,250),(600,262)],380,'#9ac955')
b+='<path d="M470 330Q476 240 462 160H500Q492 240 512 330z" fill="#6b4a2c"/><path d="M484 160h16q-8 80 12 170h-16q-14-90-12-170z" fill="#8a6440"/><path d="M350 130c-20-44 26-80 62-66 14-42 92-42 108 0 44-14 92 24 78 66-14 40-60 44-84 30-24 20-64 18-84 2-28 14-68 2-80-32z" fill="#22613a"/><path d="M400 100c0-28 30-42 54-28 18-24 66-18 74 10 30-2 48 24 36 46-20 26-60 14-70 4-22 16-52 12-60-2-18 4-34-8-34-30z" fill="#3a8a4e"/>'
b+='<ellipse cx="300" cy="352" rx="270" ry="24" fill="#5c9c45"/><path d="M196 176H352V292H196z" fill="#fff"/><path d="M196 176H352V204H196z" fill="#c23b3b"/><path d="M196 176H352V292H196z" fill="none" stroke="#6b4a2c" stroke-width="5"/><path d="M216 292l-14 56M332 292l14 56" stroke="#6b4a2c" stroke-width="6"/>'
for r in range(3):
    for c in range(6):
        b+=f'<rect x="{208+c*22.5}" y="{214+r*25}" width="18" height="18" rx="3" fill="{("#e8efe4","#17603a","#f3b02c","#b4cfe9")[(r*2+c)//3%4]}"/>'
b+=farmer(150,356,1.35,'#2b7f86','#4a3a5c','topi')+farmer(70,362,1.25,'#e58a2b','#7a2f4f','shawl')+farmer(398,358,1.35,'#d9483b','#28506b','straw',-1)+farmer(462,364,1.3,'#f2efe6','#3b5a72','topi',-1);save('calendar',600,380,b,S6)
# tools: a phone standing in a field
b=back((500,76))+hill([(0,270),(300,252),(600,270)],380,'#a6d058')
for r,y in enumerate((290,318,350,382)):
    b+=''.join(tuft(8+i*(22+r*5),y,1.2+r*.35,R.choice(['#4c9437','#3b8234'])) for i in range(28-r*4))
b+='<path d="M212 352L120 366H330L392 352z" fill="#0003"/><rect x="212" y="44" width="180" height="314" rx="24" fill="#14301f"/><rect x="222" y="54" width="160" height="294" rx="16" fill="#fff"/><path d="M222 70a16 16 0 0 1 16-16H366a16 16 0 0 1 16 16V98H222z" fill="#17603a"/><path d="M240 76h70" stroke="#fff" stroke-width="7" stroke-linecap="round"/><circle cx="358" cy="76" r="9" fill="#f3b02c"/>'
b+=''.join(f'<rect x="{238+i*19}" y="{200-h}" width="13" height="{h}" rx="3" fill="{"#2a6fb5" if i==4 else "#b4cfe9"}"/>' for i,h in enumerate((14,22,40,62,80,58,30)))+'<path d="M236 201H368" stroke="#d5dfd6" stroke-width="2"/>'
b+=''.join(f'<path d="M238 {y}h30" stroke="#9db0a3" stroke-width="6" stroke-linecap="round"/><path d="M{a} {y}h{w}" stroke="{c}" stroke-width="10" stroke-linecap="round"/>' for y,a,w,c in((226,284,34,'#17603a'),(226,340,22,'#f3b02c'),(248,300,24,'#17603a'),(248,346,18,'#f3b02c'),(270,282,18,'#17603a'),(270,322,34,'#f3b02c')))+'<rect x="238" y="294" width="128" height="34" rx="9" fill="#f3b02c"/><path d="M272 311h60" stroke="#3a2a00" stroke-width="6" stroke-linecap="round"/>'
b+=farmer(490,364,1.55,'#d9483b','#28506b','straw',-1)+tree(90,290,1.25)
save('tools',600,380,b,S6)
# office
b=back((90,76))+hill([(0,272),(300,262),(600,272)],380,'#8cc04f')
b+='<path d="M150 330L40 350H470L520 330z" fill="#0002"/><path d="M160 150H440V332H160z" fill="#f4e6cf"/><path d="M160 270H440V332H160z" fill="#c8693a"/><path d="M440 150L500 138V318L440 332z" fill="#fff6e4"/><path d="M440 270L500 258V318L440 332z" fill="#dd7d49"/><path d="M136 158L176 96H444L446 158z" fill="#17603a"/><path d="M446 158L444 96 522 146z" fill="#2f8a57"/><path d="M176 96H444" stroke="#8cc79f" stroke-width="4"/>'
b+=''.join(f'<rect x="{x}" y="196" width="44" height="46" fill="#2f5d62"/><path d="M{x+22} 196v46M{x} 219h44" stroke="#f4e6cf" stroke-width="4"/>' for x in(184,372))+'<path d="M272 232H328V332H272z" fill="#5b3520"/><path d="M300 232H328V332H300z" fill="#74472c"/><rect x="238" y="172" width="124" height="38" rx="5" fill="#fff" stroke="#17603a" stroke-width="4"/><text x="300" y="198" font-family="Arial,sans-serif" font-weight="800" font-size="20" text-anchor="middle" fill="#0d3b25">NCAICR</text>'
b+=tree(80,320,1.6)+tree(560,330,1.4)+farmer(236,362,1.3,'#2b7f86','#3b3a5c','topi')+farmer(352,362,1.3,'#d9483b','#7a2f4f','shawl',-1);save('office',600,380,b,S6)
# two plots
b=back((300,64))+'<path d="M0 252H600V380H0z" fill="#6fae49"/><path d="M40 262H280L270 380H-30z" fill="#8a5a34"/><path d="M320 262H560L630 380H330z" fill="#8a5a34"/><path d="M280 262H320L330 380H270z" fill="#a6d058"/>'
for ox,sg in((60,1),(330,1)):
    for y,s in((290,.8),(334,1.1),(378,1.45)):
        for i in range(4):
            x=ox+i*56+(0 if ox>200 else -s*14)+ (s*8 if ox>200 else 0)
            b+=leaf(x+10,y,s)+f'<circle cx="{F(x+4)}" cy="{F(y-16*s)}" r="{F(4.5*s)}" fill="#dc3b2a"/><circle cx="{F(x+18)}" cy="{F(y-10*s)}" r="{F(4*s)}" fill="#e8553f"/>'
def drum(x,n,c1,c2): return f'<path d="M{x-34} 250V176H{x+34}V250Q{x} 264 {x-34} 250z" fill="{c1}"/><path d="M{x+8} 258V176H{x+34}V250Q{x+22} 256 {x+8} 258z" fill="{c2}"/><ellipse cx="{x}" cy="176" rx="34" ry="9" fill="#dff3f5"/><ellipse cx="{x}" cy="177" rx="28" ry="6" fill="#5fb0c4"/><path d="M{x-34} 202Q{x} 214 {x+34} 202M{x-34} 226Q{x} 238 {x+34} 226" stroke="#0003" stroke-width="3" fill="none"/><path d="M{x+34} 236h26q8 0 8 10v26" stroke="#4e6468" stroke-width="{n}" fill="none"/><path d="M{x+68} 272v22" stroke="#9fdde6" stroke-width="{n}" stroke-linecap="round"/>'
b+=drum(130,14,'#1d5f9c','#2f7fc0')+drum(420,6,'#1d5f9c','#2f7fc0');save('plots',600,380,b,S6)

# ---------------- icons, 64 x 64
G,D,S,B,P,E,W_='#4ea05a','#17603a','#f3b02c','#2a6fb5','#dcebd8','#9b6b3e','#fff'
base='<circle cx="32" cy="32" r="31" fill="#e3efdf"/>'
drop=lambda x,y,s,c=B:f'<path transform="translate({x} {y}) scale({s})" d="M0-10C7-1 8 3 8 6A8 8 0 0 1-8 6C-8 3-7-1 0-10z" fill="{c}"/>'
sprout=lambda x,y,s:f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0V-16" stroke="{D}" stroke-width="3" stroke-linecap="round"/><path d="M0-8C-13-6-16-14-16-20-6-21 0-16 0-8z" fill="{D}"/><path d="M0-11C12-9 17-18 17-25 6-26 0-20 0-11z" fill="{G}"/></g>'
sun=lambda x,y,r:f'<circle cx="{x}" cy="{y}" r="{r}" fill="{S}"/>'+''.join(f'<path d="M{F(x+math.cos(a)*(r+3))} {F(y+math.sin(a)*(r+3))}L{F(x+math.cos(a)*(r+6.5))} {F(y+math.sin(a)*(r+6.5))}" stroke="{S}" stroke-width="2.6" stroke-linecap="round"/>' for a in[i*math.pi/4 for i in range(8)])
cloud=lambda x,y,s,c=W_:f'<path transform="translate({x} {y}) scale({s})" d="M-14 8a8 8 0 0 1 0-16 11 11 0 0 1 21-2 9 9 0 0 1 5 18z" fill="{c}" stroke="{D}" stroke-width="2"/>'
I={
'calendar':f'<rect x="14" y="16" width="36" height="34" rx="5" fill="#fff" stroke="{D}" stroke-width="2.4"/><path d="M14 26V21a5 5 0 0 1 5-5H45a5 5 0 0 1 5 5v5z" fill="{D}"/><path d="M23 12v8M41 12v8" stroke="{S}" stroke-width="4" stroke-linecap="round"/>'+sprout(32,46,.75),
'rain':sun(43,20,7)+cloud(31,29,1.05)+drop(21,47,.55)+drop(32,51,.55)+drop(43,47,.55),
'chat':f'<path d="M12 18a6 6 0 0 1 6-6H46a6 6 0 0 1 6 6V38a6 6 0 0 1-6 6H30L20 53V44H18a6 6 0 0 1-6-6z" fill="{D}"/>'+f'<g transform="translate(32 39) scale(.85)"><path d="M0 0V-16" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M0-8C-13-6-16-14-16-20-6-21 0-16 0-8z" fill="#fff"/><path d="M0-11C12-9 17-18 17-25 6-26 0-20 0-11z" fill="{S}"/></g>',
'water':f'<path d="M12 24H34a8 8 0 0 1 8 8v4" stroke="#6d8387" stroke-width="8" fill="none"/><path d="M12 21.500H34" stroke="#b9c8ca" stroke-width="2.500"/><rect x="22" y="13" width="14" height="5" rx="2" fill="{S}"/><path d="M29 18v5" stroke="#6d8387" stroke-width="4"/><rect x="35.500" y="35" width="13" height="4" rx="1" fill="#4e6468"/>'+drop(42,48,.7)+sprout(20,54,.7),
'bag':f'<path d="M18 20Q32 26 46 20L50 48Q32 58 14 48z" fill="#f7ecd2" stroke="{D}" stroke-width="2.4"/><path d="M34 23Q42 23 46 20L50 48Q44 52 36 53z" fill="#e6d2a2"/><path d="M18 20Q20 12 26 14 32 9 38 14 45 12 46 20 32 26 18 20z" fill="{S}" stroke="{D}" stroke-width="2.400"/>'+sprout(31,46,.8),
'solar':sun(44,18,7)+f'<path d="M10 44L18 26H46L42 44z" fill="{B}" stroke="{D}" stroke-width="2.4"/><path d="M14 35H44M27 26L24 44M36.500 26L33 44" stroke="#cfe3f3" stroke-width="1.800"/><path d="M26 45V53M18 53H36" stroke="{D}" stroke-width="3.500" stroke-linecap="round"/>',
'tractor':f'<path d="M22 32V17H38L41 32z" fill="#cfe3f3" stroke="{D}" stroke-width="2.400"/><path d="M14 32H52V43H14z" fill="#d9483b"/><path d="M40 32H52V37H40z" fill="#ef7a63"/><path d="M47 32V20" stroke="{D}" stroke-width="3"/><circle cx="23" cy="43" r="11" fill="#253b30"/><circle cx="23" cy="43" r="5" fill="{S}"/><circle cx="47" cy="47" r="7" fill="#253b30"/><circle cx="47" cy="47" r="3" fill="{S}"/>',
'shield':f'<path d="M32 9L51 16V31C51 43 42 51 32 56 22 51 13 43 13 31V16z" fill="#fff" stroke="{D}" stroke-width="2.600"/><path d="M32 9L51 16V31C51 43 42 51 32 56z" fill="{P}"/>'+sprout(32,46,1.05),
'soil':f'<path d="M9 36H55A23 23 0 0 1 9 36z" fill="{E}"/><path d="M12 44Q22 40 32 44T52 44A23 23 0 0 1 12 44z" fill="#6b4a2c"/><circle cx="22" cy="40" r="1.800" fill="#e6d2a2"/><circle cx="41" cy="40" r="1.800" fill="#e6d2a2"/>'+sprout(28,37,1.05)+drop(48,20,.75),
'research':f'<path d="M27 11H37V25L49 47A5 5 0 0 1 45 54H19A5 5 0 0 1 15 47L27 25z" fill="#fff" stroke="{D}" stroke-width="2.600"/><path d="M22 38H42L47 47.500A3.400 3.400 0 0 1 44 52H20A3.400 3.400 0 0 1 17 47.500z" fill="#8fd3a0"/><path d="M24 11H40" stroke="{D}" stroke-width="4" stroke-linecap="round"/>'+sprout(32,49,.7),
'shop':f'<path d="M15 28H49V52H15z" fill="#fff" stroke="{D}" stroke-width="2.400"/><path d="M12 28L17 14H47L52 28z" fill="{S}"/><path d="M12 28L17 14H25L22 28zM32 14H40L42 28H32z" fill="#d9483b"/><path d="M36 35H45V52H36z" fill="{D}"/><path d="M19 35H31V44H19z" fill="#cfe3f3"/>'+sprout(25,52,.45),
'people':f'<circle cx="19" cy="27" r="6" fill="#a8683f"/><circle cx="45" cy="27" r="6" fill="#8a5233"/><path d="M8 50Q8 36 19 36T30 50z" fill="{B}"/><path d="M34 50Q34 36 45 36T56 50z" fill="#d9483b"/><circle cx="32" cy="20" r="7" fill="#b9774a"/><path d="M18 52Q18 30 32 30T46 52z" fill="{D}"/><path d="M24 18Q25 10 33 11 40 12 40 19 32 15 24 18z" fill="{S}"/>',
'data':f'<path d="M14 50V34H22V50zM27 50V24H35V50zM40 50V39H48V50z" fill="{B}"/><path d="M12 51H52" stroke="{D}" stroke-width="3" stroke-linecap="round"/><path d="M15 26L29 15 40 25 50 13" stroke="{S}" stroke-width="3.600" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
}
for k,v in I.items(): save('icon-'+k,64,64,base+v)
# page heading: terrace lines and a soft ridge
b=''
for k in range(9):
    pts=[(x,40+k*30+14*math.sin(x/110+k*.4)+(x-520)**2/2600) for x in range(0,901,60)]
    b+=f'<path d="{smooth(pts)}V400H0Z" fill="{["#dcead3","#cfe3c6","#c3dcb9","#d6e7cc"][k%4]}"/><path d="{smooth(pts)}" fill="none" stroke="#8dbb83" stroke-width="1.6"/>'
b=f'<g mask="url(#m)">{sun(700,40,0) if 0 else ""}{b}</g>'
save('terraces',900,300,b,grad('f',[(0,'#000',None),(.55,'#fff',None)],False)+'<mask id="m"><rect width="900" height="300" fill="url(#f)"/></mask>','preserveAspectRatio="none"')
# footer ridge
b=range_([(120,60,150,160),(380,34,160,180),(640,14,190,200),(900,40,170,180),(1150,24,180,190),(1430,44,170,200)],140,('#1c5a3c','#164a31','#e8f2ea','#b9d3c3'))+hill([(0,112),(260,96),(560,118),(880,98),(1200,118),(1600,100)],141,'#0d3b25')
save('ridge',1600,140,b,'','preserveAspectRatio="xMidYMax slice"')

# ---------------- zones, 600 x 380
def buffalo(x,y,s): return f'<g transform="translate({x} {y}) scale({s})"><path d="M-46 4Q-90 10-110 8-70-2 30 0z" fill="#0003"/><path d="M-44-36Q-20-48 20-42L38-34V-16L30-12V2H20V-12H-22V2H-32V-14L-44-20z" fill="#3b4446"/><path d="M-40-37Q-20-48 20-42L38-34-36-28z" fill="#5a6669"/><path d="M34-38Q50-44 56-32L60-18Q52-12 46-18L34-24z" fill="#2f3739"/><path d="M42-40Q34-56 50-58 42-50 48-40z" fill="#d9c9a4"/><circle cx="50" cy="-31" r="2" fill="#fff"/><path d="M-44-34Q-54-24-50-8" stroke="#2f3739" stroke-width="4" fill="none"/></g>'
b=SKY+'<circle cx="455" cy="92" r="34" fill="#fff8dd"/>'+hill([(0,196),(150,186),(320,200),(480,184),(600,194)],380,'#a9c9b0')+hill([(0,212),(200,206),(400,214),(600,208)],380,'#6fa878')
b+=''.join(tree(x,222,s) for x,s in((30,.8),(80,.6),(330,.6),(540,.85),(585,.7)))+house(190,226,.75)
b+='<path d="M0 220H600V380H0z" fill="#8cc04f"/><path d="M0 232H250L170 292H0z" fill="#f2c332"/><path d="M270 232H600V292H195z" fill="url(#w)"/><path d="M0 304H600V380H0z" fill="#a6d058"/>'
for i in range(120):
    x,y=R.uniform(0,235),R.uniform(236,290)
    if x<250-(y-232)*1.35-6: b+=f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(R.uniform(1.6,3))}" fill="{R.choice(["#ffe36b","#d9a514","#7fae3a"])}"/>'
for y in(246,262,282): b+=''.join(tuft(300-(y-232)*1.1+i*27,y,.6+(y-240)/90,'#3f8f3a') for i in range(13) if R.random()>.15)
for y in(326,350,378): b+=''.join(tuft(6+i*24,y,1.4+(y-320)/50,R.choice(['#4c9437','#3b8234'])) for i in range(26))
b+=buffalo(420,330,1.15)+farmer(300,344,1.25,'#2b7f86','#f2efe6','topi');save('zone-terai',600,380,b,S6+grad('w',[(0,'#fdeec4',None),(1,'#7fbfc2',None)]))
b=back((110,66))
Z=smooth([(-20,330),(90,250),(230,196),(380,168),(520,150),(640,160)])+'V400H-20Z'
b+=terraces(Z,-40,700,160,360,10,['#8fbf4f','#6fae49','#a9cc5c','#5c9c45'],6,'z')+house(440,214,.95)+tree(360,214,.9)+tree(530,206,1)+house(250,276,.7)+tree(200,284,.7)+farmer(120,356,1.3,'#d9483b','#28506b','shawl')+planter(330,352,1.15,'#e58a2b','#7a2f4f','straw');save('zone-midhill',600,380,b,S6)
b=SKY+'<circle cx="500" cy="70" r="28" fill="#fff8dd"/>'+range_([(120,60,150,160),(330,30,170,180),(540,84,150,140)],300,SN)+hill([(0,268),(160,236),(330,262),(480,232),(600,250)],380,'#8fa37a')+hill([(0,300),(200,282),(420,300),(600,280)],380,'#7f9a5a')
b+='<path d="M0 340Q300 318 600 336V380H0z" fill="#6c8a48"/><path d="M170 214H290V296H170z" fill="#b9b2a4"/><path d="M290 214L330 206V288L290 296z" fill="#d8d2c5"/><path d="M160 206H296L338 198V210L296 220H160z" fill="#7a4a30"/><path d="M182 236h22v20h-22zM222 236h22v20h-22z" fill="#5b3520"/><path d="M258 252h22v44h-22z" fill="#5b3520"/><path d="M170 228H290M176 270h30M214 276h34M180 286h24" stroke="#968f80" stroke-width="2"/>'
b+='<path d="M330 200Q420 236 520 176" stroke="#5a6b6e" stroke-width="2" fill="none"/><path d="M520 172V300" stroke="#6b4a2c" stroke-width="5"/>'+''.join(f'<path d="M{x} {y}h15l-1 19h-13z" fill="{c}"/>' for x,y,c in((350,208,'#2a6fb5'),(374,214,'#fff'),(398,216,'#d9483b'),(422,214,'#4ea05a'),(446,209,'#f3b02c'),(470,200,'#2a6fb5'),(494,189,'#fff')))
for x,y,s in((70,318,1.25),(420,326,1.2),(560,334,1.4)):
    b+=tree(x,y,s,'#5b9a4a','#3e7d3c')+''.join(f'<circle cx="{F(x+dx*s)}" cy="{F(y+dy*s)}" r="{F(3.6*s)}" fill="#d9342b"/>' for dx,dy in((-16,-42),(-4,-54),(12,-46),(4,-36),(-10,-32),(18,-34)))
b+=farmer(250,356,1.35,'#7a2f4f','#28506b','topi')+''.join(leaf(330+i*30,374,.6) for i in range(3));save('zone-highhill',600,380,b,S6)
