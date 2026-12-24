import sys, json, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
W,H,S,FPS=1280,720,2,24
INK=(30,22,36); SKIN=(248,205,172)
LINES=["At Crestfall Academy, your rank is your whole life. Mine was F.",
"My power? I can rewind three seconds. That's it.",
"Everyone laughed. Rex, our only S rank, laughed the loudest.",
"Then came the rank duel. Me, against him.",
"His first fireball hit me square in the chest.",
"So I rewound.",
"This time, I stepped left.",
"He threw ten more. Somehow, I knew where every one would land.",
"Rex stopped laughing.",
"Then my nose started to bleed. That only happens when I've rewound too much.",
"Under my sleeve were tally marks, scratched in my own handwriting.",
"Thousands of them. And one note. Don't save her this time.",
"That's when the roof cracked above the front row, right over Mia.",
"I had three seconds. I used them anyway.",
"When the dust cleared, Mia pulled up her sleeve. Her tally was longer than mine.",
"Stop saving me, she said. Every time you do, you die."]
def dur():
    try: return json.load(open('dur.json'))
    except Exception: return [max(2.2,len(l.split())/2.6+.5) for l in LINES]
def lerp(a,b,p): return a+(b-a)*p
def ease(p): p=min(1,max(0,p)); return p*p*(3-2*p)
def seg(t,a,b): return ease((t-a)/(b-a))
def shade(c,k=.78): return tuple(int(v*k) for v in c)
class C:
    def __init__(s,cam):
        s.im=Image.new('RGB',(W*S,H*S)); s.d=ImageDraw.Draw(s.im); s.z,s.cx,s.cy=cam; s.rot=None
    def P(s,x,y):
        if s.rot:
            px,py,a=s.rot; c,n=math.cos(a),math.sin(a); x,y=px+(x-px)*c-(y-py)*n, py+(x-px)*n+(y-py)*c
        return ((x-s.cx)*s.z+W/2)*S, ((y-s.cy)*s.z+H/2)*S
    def poly(s,pts,c,w=3):
        q=[s.P(*p) for p in pts]; s.d.polygon(q,fill=c)
        if w: s.d.line(q+q[:2],fill=INK,width=max(1,int(w*s.z*S)),joint='curve')
    def ell(s,x,y,rx,ry,c,w=3):
        s.poly([(x+rx*math.cos(i/28*6.283),y+ry*math.sin(i/28*6.283)) for i in range(28)],c,w)
    def rect(s,x,y,x2,y2,c,w=3): s.poly([(x,y),(x2,y),(x2,y2),(x,y2)],c,w)
    def line(s,pts,c,w):
        q=[s.P(*p) for p in pts]; k=max(1,int(w*s.z*S)); s.d.line(q,fill=c,width=k,joint='curve')
        for x,y in (q[0],q[-1]): s.d.ellipse([x-k/2,y-k/2,x+k/2,y+k/2],fill=c)
    def limb(s,pts,c,w): s.line(pts,INK,w+7); s.line(pts,c,w)
    def text(s,x,y,t,size,c,stroke=3):
        f=ImageFont.truetype('DejaVuSans-Bold.ttf',max(8,int(size*s.z*S)))
        s.d.text(s.P(x,y),t,font=f,fill=c,anchor='mm',stroke_width=int(stroke*s.z*S),stroke_fill=INK)
ARLO=dict(hair=(52,38,44),top=(58,96,170),pants=(46,50,72),eye=(90,160,210),style=0)
REX=dict(hair=(222,84,44),top=(170,44,52),pants=(50,34,40),eye=(230,160,40),style=1)
MIA=dict(hair=(120,72,168),top=(230,226,236),pants=(72,62,110),eye=(130,90,190),style=2)
def person(c,x,y,k,who,face='calm',a=(.15,-.15),e=(.1,-.1),walk=None,lean=0,fall=0,look=0,t=0,blood=0):
    c.rot=(x,y,fall) if fall else None
    b=math.sin(t*2.4)*2*k
    def Q(dx,dy): return (x+dx*k+lean*k*(-dy/200), y+dy*k)
    hair,top=who['hair'],who['top']
    if who['style']==2:
        sw=math.sin(t*2)*7
        c.poly([Q(-60,-285),Q(60,-285),Q(72+sw,-150),Q(40,-160),Q(-40,-160),Q(-72+sw,-150)],shade(hair))
    for i,sx in enumerate((-22,22)):
        ph=math.sin(walk+i*math.pi) if walk is not None else 0
        knee=Q(sx*1.15+ph*30,-52-max(0,ph)*14); foot=Q(sx*1.3+ph*55,-6-max(0,ph)*26)
        c.limb([Q(sx,-100),knee,foot],who['pants'],30*k); c.ell(foot[0]+6*k,foot[1],25*k,13*k,(44,30,34))
    body=[Q(-46,-198+b/k),Q(46,-198+b/k),Q(36,-92),Q(-36,-92)]
    c.poly(body,top); c.poly([Q(12,-196+b/k),Q(45,-196+b/k),Q(36,-93),Q(8,-93)],shade(top),0)
    c.poly([Q(-16,-199+b/k),Q(0,-170),Q(16,-199+b/k)],(240,240,245),2)
    for i,sx in enumerate((-44,44)):
        sh=Q(sx,-184+b/k); sg=-1 if i==0 else 1; an=a[i]
        el=(sh[0]+math.sin(an)*52*k, sh[1]+math.cos(an)*52*k); an2=an+e[i]
        hd=(el[0]+math.sin(an2)*50*k, el[1]+math.cos(an2)*50*k)
        c.limb([sh,el,hd],top,23*k); c.ell(hd[0],hd[1],13*k,13*k,SKIN)
    hx,hy=Q(look*4,-262+b/k)
    c.limb([Q(0,-198),(hx,hy+40*k)],SKIN,22*k)
    for sg in (-1,1): c.ell(hx+sg*56*k,hy+6*k,11*k,15*k,SKIN)
    head=[(hx+dx*k,hy+dy*k) for dx,dy in ((-56,-24),(-46,-52),(0,-64),(46,-52),(56,-24),(52,22),(30,48),(8,60),(-8,60),(-30,48),(-52,22))]
    c.poly(head,SKIN)
    c.poly([(hx+dx*k,hy+dy*k) for dx,dy in ((34,-36),(55,-18),(50,22),(28,48),(10,57),(30,26),(40,0))],shade(SKIN,.88),0)
    blink=(t%3.3)<.12
    for sg in (-1,1):
        ex,ey=hx+(sg*25+look*5)*k,hy+4*k
        ry={'shock':17,'calm':11,'smirk':8,'angry':9,'sad':11,'laugh':0,'shut':0}[face]*k
        if blink: ry=0
        if ry:
            c.ell(ex,ey,15*k,ry,(255,255,255),2)
            r=min(ry,(5 if face=='shock' else 9)*k)
            c.ell(ex+look*4*k,ey,r,r,who['eye'],1); c.ell(ex+look*4*k,ey,r*.5,r*.5,INK,0); c.ell(ex+look*4*k-3*k,ey-3*k,2.4*k,2.4*k,(255,255,255),0)
            c.line([(ex-16*k,ey-ry*.7),(ex,ey-ry-1*k),(ex+16*k,ey-ry*.7)],INK,4.5*k)
        else: c.line([(ex-13*k,ey+(3 if face=='laugh' else -2)*k),(ex,ey+(-6 if face=='laugh' else 4)*k),(ex+13*k,ey+(3 if face=='laugh' else -2)*k)],INK,4*k)
        inner,outer={'angry':(-13,-27),'sad':(-28,-18),'shock':(-30,-31),'smirk':(-19,-27 if sg>0 else -21)}.get(face,(-21,-23))
        c.line([(ex-sg*13*k,hy+inner*k),(ex+sg*15*k,hy+outer*k)],shade(hair,.7),6*k)
    c.line([(hx+2*k,hy+14*k),(hx+7*k,hy+26*k),(hx,hy+28*k)],shade(SKIN,.7),3*k)
    mx,my=hx+look*3*k,hy+42*k
    if face=='shock': c.ell(mx,my,9*k,12*k,(110,40,50),2)
    elif face=='laugh': c.poly([(mx-20*k,my-7*k),(mx+20*k,my-7*k),(mx+11*k,my+11*k),(mx-11*k,my+11*k)],(120,40,52),2)
    else:
        cur={'calm':1,'smirk':0,'angry':-4,'sad':-5,'shut':2}[face]
        c.line([(mx-13*k,my-cur*k*.6),(mx,my+cur*k*.6),(mx+13*k,my-(cur+(7 if face=='smirk' else 0))*k*.6)],INK,3.5*k)
    if blood: c.line([(hx+5*k,hy+30*k),(hx+7*k,hy+(30+26*blood)*k)],(196,24,40),5*k)
    if who['style']==0: pts=((-60,8),(-72,-34),(-52,-40),(-66,-70),(-30,-62),(-24,-92),(6,-72),(34,-88),(42,-62),(70,-58),(56,-36),(66,10),(46,-14),(36,-34),(20,-18),(8,-38),(-14,-16),(-22,-36),(-44,-14))
    elif who['style']==1: pts=((-58,0),(-64,-44),(-74,-92),(-38,-70),(-28,-116),(-2,-76),(24,-122),(32,-74),(70,-102),(58,-54),(62,0),(44,-28),(20,-40),(-6,-30),(-40,-38))
    else: pts=((-62,44),(-70,-20),(-50,-62),(0,-76),(50,-62),(70,-20),(62,44),(48,-8),(30,-30),(6,-20),(-30,-34),(-48,-4))
    c.poly([(hx+dx*k,hy+dy*k) for dx,dy in pts],hair)
    c.line([(hx-36*k,hy-48*k),(hx-10*k,hy-62*k),(hx+20*k,hy-58*k)],shade(hair,1.5),6*k)
    c.rot=None
def grad(c,a,b,y0=-200,y1=520,n=16):
    for i in range(n):
        p=i/(n-1); c.rect(-600,y0+(y1-y0)*i/n,1900,y0+(y1-y0)*(i+1)/n+2,tuple(int(lerp(u,v,p)) for u,v in zip(a,b)),0)
    c.rect(-600,y1,1900,1100,b,0)
def arena(c,t,cheer=1):
    grad(c,(52,60,120),(240,150,110),-200,330)
    rnd=random.Random(4)
    for row in range(3):
        base=300+row*55
        c.rect(-600,base,1900,base+60,(112-row*14,92-row*12,118-row*14))
        for i in range(-6,26):
            x=i*64+row*30+rnd.random()*14; hop=abs(math.sin(t*6+i*1.7+row))*9*cheer
            col=rnd.choice([(90,110,170),(160,80,90),(80,140,110),(190,150,80),(120,90,160)])
            c.ell(x,base+22-hop,22,24,col,2); c.ell(x,base-6-hop,15,16,rnd.choice([SKIN,(186,130,96),(226,180,140)]),2)
            c.ell(x,base-15-hop,16,9,rnd.choice([(40,30,36),(120,70,40),(200,170,90)]),0)
    for x in (-60,1340):
        c.rect(x-45,40,x+45,520,(196,176,170)); c.rect(x+10,42,x+43,518,(160,140,146),0); c.rect(x-62,20,x+62,62,(214,196,188))
        c.poly([(x-40,80),(x+40,80),(x+40,250),(x,215),(x-40,250)],(170,44,52) if x>0 else (58,96,170))
    c.rect(-600,465,1900,1100,(196,160,128))
    for y in (500,548,612,700): c.line([(-600,y),(1900,y)],(170,134,110),3)
    for x in range(-600,1900,170): c.line([(640+(x-640)*.55,467),(x,760)],(170,134,110),3)
def hall(c,t):
    grad(c,(150,168,204),(200,208,226),-200,500)
    for x in range(-300,1700,330):
        c.rect(x,90,x+170,360,(255,226,170),6); c.line([(x+85,90),(x+85,360)],INK,5); c.line([(x,200),(x+170,200)],INK,5)
    c.rect(-600,500,1900,1100,(150,112,92))
    for x in range(-600,1900,140): c.line([(640+(x-640)*.6,502),(x,760)],(124,90,76),3)
def fire(c,x,y,r,t,d=1):
    for m,col in ((1.5,(236,88,36)),(1.05,(250,160,40)),(.6,(255,236,130))):
        pts=[(x+r*m*math.cos(i/14*6.283)*(1+.18*math.sin(i*3+t*22)),y+r*m*math.sin(i/14*6.283)*(1+.18*math.cos(i*2+t*19))) for i in range(14)]
        pts[7 if d>0 else 0]=(x-d*r*m*2.7,y); c.poly(pts,col,2 if m>1.2 else 0)
def burst(c,x,y,p):
    for i in range(14):
        a=i*.449; c.line([(x+math.cos(a)*40*p*3,y+math.sin(a)*40*p*3),(x+math.cos(a)*(60+160*p),y+math.sin(a)*(60+160*p))],(255,214,90),10*(1-p)+1)
def tally(c,x,y,n,cols,sz=1,col=(120,40,44)):
    for i in range(int(n)):
        gx=x+(i%cols)*34*sz; gy=y+(i//cols)*36*sz
        for j in range(4): c.line([(gx+j*6*sz,gy),(gx+j*6*sz-2,gy+24*sz)],col,2.5*sz)
        c.line([(gx-4*sz,gy+18*sz),(gx+23*sz,gy+5*sz)],col,2.5*sz)
def hit(c,t,d):
    arena(c,t)
    f=seg(t,.15,d*.45); down=seg(t,d*.45,d*.75)
    person(c,1000,610,1.15,REX,'smirk',a=(-1.5*seg(t,0,.3),.2),look=-1,t=t)
    person(c,330-down*90,610,1.15,ARLO,'shock' if f>.3 else 'calm',a=(.2+down*2,-.2-down*2),fall=-down*1.35,look=1,t=t)
    if 0<f<1: fire(c,lerp(900,350,f),390,36,t,-1)
    if .99<=f and down<1: burst(c,350,390,down)
def scene(i,t,d):
    p=t/d
    if i==0:
        c=C((lerp(1,1.14,ease(p)),640,370)); hall(c,t)
        c.rect(700,110,1130,490,(92,66,60),8); c.text(915,150,'RANK BOARD',34,(255,226,120))
        for n,(a,b) in enumerate((('REX','S'),('MIA','A'),('KAI','C'),('ARLO','F'))):
            y=220+n*72; c.rect(730,y-28,1100,y+28,(246,236,214)); c.text(820,y,a,30,(255,255,255)); c.text(1045,y,b,38,(230,60,60) if b=='F' else (80,190,120))
        x=lerp(-80,430,seg(t,0,d*.6)); person(c,x,640,1.2,ARLO,'sad' if p>.6 else 'calm',walk=t*8 if p<.6 else None,look=1,t=t)
    elif i==1:
        c=C((1.25,640,420)); hall(c,t)
        r=seg(p,.62,.95); f=seg(p,.3,.55)-r
        person(c,520,650,1.2,ARLO,'shock' if .3<p<.62 else 'calm',a=(.15,1.3),e=(.1,.5),look=1,t=t)
        cx,cy=lerp(660,760,f),lerp(455,635,f*f)
        c.rot=(cx,cy,f*2.2); c.rect(cx-22,cy-28,cx+22,cy+24,(240,240,246)); c.rot=None
        if p>.62:
            c.ell(800,300,64,64,(120,190,255),6); a=-t*14
            c.line([(800,300),(800+44*math.sin(a),300-44*math.cos(a))],INK,8); c.text(800,200,'-3 SEC',40,(150,215,255))
    elif i==2:
        c=C((lerp(1.25,1,ease(p)),640,380)); arena(c,t,1.6)
        j=abs(math.sin(t*12))*8
        person(c,640,640-j,1.35,REX,'laugh',a=(.5,-2.0-.3*math.sin(t*12)),e=(-1.4,-.2),t=t)
        person(c,240,650,1.0,ARLO,'sad',look=1,t=t)
        for n,(x,y) in enumerate(((900,200),(1030,300),(400,190),(880,420))):
            if p>n*.18: c.text(x,y+6*math.sin(t*9+n),'HA!',44+n*6,(255,226,120))
    elif i==3:
        z=lerp(1,1.12,ease(p)); c=C((z,640,390)); arena(c,t)
        q=seg(t,0,d*.6)
        person(c,lerp(80,330,q),610,1.15,ARLO,'calm',walk=t*8 if q<1 else None,look=1,t=t)
        person(c,lerp(1200,950,q),610,1.15,REX,'smirk',walk=t*8 if q<1 else None,look=-1,t=t)
        if p>.55: c.text(640,230,'VS',int(110*(1+max(0,.65-p)*5)),(255,226,120),6)
    elif i==4: c=C((1,640,370+(random.random()-.5)*26*(1 if .45<p<.6 else 0))); hit(c,t,d)
    elif i==5:
        c=C((1,640,370)); hit(c,(1-ease(p))*3.0,3.0)
        ov=Image.new('RGB',c.im.size,(70,120,220)); c.im=Image.blend(c.im,ov,.34); c.d=ImageDraw.Draw(c.im)
        rnd=random.Random(int(t*FPS))
        for n in range(10):
            y=rnd.randrange(0,H*S-30); h=rnd.randrange(6,30)
            strip=c.im.crop((0,y,W*S,y+h)); c.im.paste(strip,(rnd.randrange(-90,90),y))
        c.d=ImageDraw.Draw(c.im); c.text(640,190,'<< REWIND',76,(200,232,255),5)
    elif i==6:
        c=C((1.05,640,380)); arena(c,t)
        step=seg(p,.18,.42); f=seg(p,.12,.75)
        person(c,1000,610,1.15,REX,'shock' if p>.7 else 'smirk',a=(-1.5,.2),look=-1,t=t)
        if 0<f<1: fire(c,lerp(900,-200,f),390,36,t,-1)
        person(c,lerp(330,250,step),lerp(610,660,step),1.15,ARLO,'calm',lean=-30*step,a=(.5,-.5),walk=step*6.28 if step<1 else None,look=1,t=t)
    elif i==7:
        c=C((1,640,370)); arena(c,t,1.3)
        beat=t*2.6; n=int(beat); u=beat-n; side=1 if n%2 else -1
        x=360+side*90*ease(min(1,u*2.2))-side*45
        person(c,1010,610,1.15,REX,'angry',a=(-1.6+.5*math.sin(beat*6.28),1.2-.5*math.sin(beat*6.28)),look=-1,t=t)
        fire(c,lerp(920,-150,u),330+(n%3)*75,30,t,-1)
        person(c,x,620-70*math.sin(min(1,u*1.6)*3.14)*(n%3==2),1.15,ARLO,'calm',lean=side*26,a=(.9,-.9),look=1,t=t)
        c.text(200,200,f'{min(10,n+1)} / 10',48,(255,255,255))
    elif i==8:
        c=C((lerp(2.1,2.6,ease(p)),960,345)); arena(c,t,0)
        person(c,960,610,1.15,REX,'shock',a=(-.5,.5),look=-1,t=t)
    elif i==9:
        c=C((lerp(2.3,2.9,ease(p)),345,335)); arena(c,t,0)
        person(c,345,610,1.15,ARLO,'shock' if p>.45 else 'calm',t=t,blood=seg(p,.12,.8))
    elif i==10:
        c=C((lerp(1,1.12,ease(p)),640,380)); grad(c,(40,32,62),(96,66,86))
        q=seg(p,.12,.55)
        c.poly([(-100,520),(1400,250),(1400,500),(-100,800)],SKIN,6)
        tally(c,300,500,1,1,0)
        for row in range(3): tally_n=int(seg(p,.3,.95)*22); [tally(c,330+m*42,520-m*8.3+row*50,1,1,1.3) for m in range(min(22,tally_n))]
        edge=lerp(300,1420,q)
        c.poly([(edge,500-edge*.17),(1500,190),(1500,560),(edge+40,820-edge*.17)],(58,96,170),6)
    elif i==11:
        c=C((lerp(1,1.18,ease(p)),640,370)); grad(c,(30,22,44),(74,48,68))
        tally(c,40,40,seg(p,0,.45)*570,35,1,(178,120,124))
        if p>.4:
            u=seg(p,.4,.55); y=lerp(900,370,u)
            c.rot=(640,y,-.05+.01*math.sin(t*3)); c.rect(350,y-150,930,y+150,(244,234,206),6)
            c.text(640,y-55,"DON'T SAVE",64,(150,30,40),2); c.text(640,y+45,'HER THIS TIME.',60,(150,30,40),2); c.rot=None
    elif i in (12,13):
        sh=(random.random()-.5)*(18 if p>.35 else 4)
        c=C((1.08,640+sh,380)); arena(c,t,0)
        push=seg(p,.45,.7) if i==13 else 0
        fy=lerp(-120,150,seg(p,.3,1)) if i==12 else lerp(150,575,seg(p,.1,.92))
        person(c,850+push*260,650,1.05,MIA,'shock',a=(1.9,-1.9) if push else (.4,-.4),fall=push*.9,t=t)
        x=lerp(250,760,push) if i==13 else 300
        person(c,x,650,1.1,ARLO,'angry' if i==13 else 'shock',lean=50 if i==13 and .1<p<.9 else 0,walk=t*16 if i==13 and .4<p<.72 else None,a=(1.5,1.7) if push>.5 else (.3,-.3),look=1,t=t)
        c.rot=(850,fy,.14); c.rect(660,fy-38,1040,fy+38,(150,134,140),6); c.line([(760,fy-36),(800,fy),(780,fy+34)],INK,6); c.rot=None
        for n in range(16): c.ell(700+n*23+9*math.sin(n*5),(t*260+n*97)%520+60,6,6,(170,150,150),2)
        if i==13:
            c.text(190,190,str(max(1,3-int(p*3.2))),120,(255,255,255),7)
            if p>.93: c.rect(-100,-100,1400,900,(255,255,255),0)
    elif i==14:
        c=C((lerp(1.25,1.45,ease(p)),760,430)); arena(c,t,0)
        c.rot=(400,600,-.3); c.rect(230,570,560,635,(150,134,140),6); c.rot=None
        q=seg(p,.35,.65)
        person(c,880,660,1.2,MIA,'sad',a=(.2,-.2-1.5*q),e=(.1,-.9*q),look=-1,t=t)
        person(c,600,665,1.2,ARLO,'shock' if p>.6 else 'calm',look=1,t=t,blood=1)
        if p>.55:
            c.rect(940,300,1190,500,(248,205,172),5); tally(c,958,316,seg(p,.55,.95)*35,7,.95)
        for n in range(14): c.ell(250+n*70,640-((t*30+n*41)%200),10+n%4*5,9+n%3*4,(206,186,176),0)
    else:
        z=lerp(1.5,2.5,ease(p)); c=C((z,lerp(750,880,ease(p)),360)); arena(c,t,0)
        person(c,880,660,1.2,MIA,'sad',look=-1,t=t)
        person(c,640,665,1.2,ARLO,'shock' if p>.55 else 'calm',look=1,t=t,blood=1)
        fade=seg(p,.85,1)
        if fade: c.im=Image.blend(c.im,Image.new('RGB',c.im.size,(0,0,0)),fade); c.d=ImageDraw.Draw(c.im)
    return c.im.reduce(S)
def frame(n,D):
    t=n/FPS; i=0
    while i<len(D)-1 and t>=D[i]: t-=D[i]; i+=1
    im=scene(i,t,D[i]); w=LINES[i].split(); g=[' '.join(w[k:k+6]) for k in range(0,len(w),6)]
    acc=0; tot=sum(len(x) for x in g); cap=g[-1]
    for x in g:
        acc+=len(x)
        if (t/max(.1,D[i]-.3))*tot<=acc: cap=x; break
    ImageDraw.Draw(im).text((W/2,H-34),cap,font=ImageFont.truetype('DejaVuSans-Bold.ttf',26),fill='white',anchor='mm',stroke_width=3,stroke_fill=INK)
    return im
def total(D): return int(sum(D)*FPS)
if __name__=='__main__':
    D=dur(); part,parts=int(sys.argv[1]),int(sys.argv[2]); N=total(D); a,b=N*part//parts,N*(part+1)//parts
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',f'part{part:02d}.mp4'],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(frame(n,D).tobytes())
    p.stdin.close(); p.wait()
