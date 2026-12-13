"""Animated extras: title screen, dialogue box, boss battle, skill tree."""
import random, os
from rpg import *
OUT=os.path.join(HERE,'..','rpg')
def save(name,s): open(os.path.join(OUT,name),'w').write(s)
R=random.Random(4)

# ---------- TITLE SCREEN (parallax city, walking hero, shooting star) ----------
W,H=1000,360
def skyline(seed,col,hmin,hmax,lit):
    r=random.Random(seed); x=0; o=''
    while x<W:
        w=r.choice([40,56,72,88]); h=r.randint(hmin,hmax)
        o+=f'<rect x="{x}" y="{H-h}" width="{w}" height="{h}" fill="{col}"/>'
        if r.random()<.3: o+=f'<rect x="{x+w//2-2}" y="{H-h-18}" width="4" height="18" fill="{col}"/><rect x="{x+w//2-3}" y="{H-h-22}" width="6" height="6" fill="{C["red"]}" class="led"/>'
        if lit:
            for yy in range(H-h+10,H-10,14):
                for xx in range(x+6,x+w-8,14):
                    if r.random()<.18: o+=f'<rect x="{xx}" y="{yy}" width="6" height="4" fill="{r.choice([C["red"],C["gold"],C["green"]])}" opacity=".9"/>'
        x+=w+r.choice([0,6,12])
    return o
b=[f'<rect width="{W}" height="{H}" fill="{C["ink"]}"/>']
for i,c in enumerate(['#0B0612','#100716','#16091B','#1D0B1F','#260D23','#311026','#3D1229']): b.append(f'<rect x="0" y="{i*36}" width="{W}" height="{H-i*36}" fill="{c}"/>')
for i in range(110):
    x,y=R.randrange(0,W,4),R.randrange(0,220,4); s=R.choice([2,2,2,4])
    b.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#F1E4CC" class="tw" style="animation-delay:{R.uniform(0,3):.1f}s;opacity:{R.uniform(.3,1):.1f}"/>')
for j,row in enumerate(["...XXXX...","..XXXXXX..",".XXcXXXXX.","XXXXXXcXXX","XXXXXXXXXX","XcXXXXXXXX","XXXXXcXXXX",".XXXXXXXX.","..XXXXXX..","...XXXX..."]):
    for i,ch in enumerate(row):
        if ch!='.': b.append(f'<rect x="{850+i*7}" y="{36+j*7}" width="7" height="7" fill="{"#F6E7C1" if ch=="X" else "#D8C79E"}"/>')
b.append(f'<g class="star"><rect x="0" y="0" width="4" height="4" fill="#fff"/><rect x="-12" y="-4" width="12" height="2" fill="#fff" opacity=".6"/><rect x="-26" y="-8" width="14" height="2" fill="#fff" opacity=".3"/></g>')
far=skyline(11,'#1A0C1C',90,170,False); mid=skyline(5,'#0E0711',60,130,True)
b.append(f'<g class="far"><g>{far}</g><g transform="translate({W} 0)">{far}</g></g>')
b.append(f'<g class="mid"><g>{mid}</g><g transform="translate({W} 0)">{mid}</g></g>')
b.append(f'<rect x="0" y="{H-14}" width="{W}" height="14" fill="#05030A"/>')
for x in range(0,W*2,40): b.append(f'<rect x="{x}" y="{H-8}" width="20" height="3" fill="#2a1822" class="road"/>')
# title plate
def st(x,y,t,size,cls=''):
    return (f'<text x="{x+4}" y="{y+4}" text-anchor="middle" font-size="{size}" class="h" style="fill:{C["ink"]}">{t}</text>'
            f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" class="h {cls}">{t}</text>')
b.append(st(330,104,'SANJAIY',64,'gold')+st(330,152,'ANBALAGAN',36))
b.append(f'<text x="330" y="186" text-anchor="middle" font-size="18" class="dim">Class: Red Team Lead</text>')
b.append(f'<text x="760" y="196" text-anchor="middle" font-size="18" class="h blink">► PRESS START</text>')
b.append(f'<text x="760" y="222" text-anchor="middle" font-size="13" class="dim">1 PLAYER  •  AUTHORIZED TARGETS ONLY</text>')
# walking hero (two frames)
b.append(f'<g transform="translate(560 {H-14-120})"><g class="f1">{sprite(HERO,0,0,8)}</g><g class="f2">{sprite(HERO_WALK,0,0,8)}</g></g>')
css=f""".tw{{animation:tw 2.4s steps(2) infinite}}@keyframes tw{{50%{{opacity:.15}}}}
.led{{animation:tw 1.3s steps(2) infinite}}
.far{{animation:pan 60s linear infinite}}.mid{{animation:pan 24s linear infinite}}.road{{animation:road .5s linear infinite}}
@keyframes pan{{to{{transform:translateX(-{W}px)}}}}@keyframes road{{to{{transform:translateX(-40px)}}}}
.f1{{animation:fa .5s steps(1) infinite}}.f2{{animation:fb .5s steps(1) infinite}}
@keyframes fa{{50%{{opacity:0}}}}@keyframes fb{{0%{{opacity:0}}50%{{opacity:1}}}}
.star{{animation:shoot 7s linear infinite;opacity:0}}@keyframes shoot{{0%{{transform:translate(120px,30px);opacity:0}}3%{{opacity:1}}12%{{transform:translate(520px,150px);opacity:0}}100%{{opacity:0;transform:translate(520px,150px)}}}}"""
save('title.svg',svg(W,H,''.join(b),css))

# ---------- DIALOGUE BOX (typewriter) ----------
W,H=1000,150
b=[window(4,8,W-8,H-12)]
b.append(f'<rect x="28" y="30" width="92" height="92" fill="{C["ink"]}"/><rect x="31" y="33" width="86" height="86" fill="#24101C"/>'+sprite(HERO,35,37,5))
b.append(f'<rect x="138" y="26" width="104" height="22" fill="{C["inner"]}"/><text x="190" y="42" text-anchor="middle" font-size="14" class="h">SANJAIY</text>')
lines=["Every network has a door that nobody is watching.","I find it first, then help you lock it for good."]
for i,l in enumerate(lines):
    b.append(f'<clipPath id="tc{i}"><rect x="138" y="{58+i*32}" width="0" height="30" class="type{i}"/></clipPath>')
    b.append(f'<text x="140" y="{80+i*32}" font-size="21" clip-path="url(#tc{i})">{l}</text>')
b.append(f'<text x="950" y="122" font-size="16" class="gold arrow">▼</text>')
css=""".type0{animation:ty0 9s steps(52) infinite}.type1{animation:ty1 9s steps(50) infinite}
@keyframes ty0{0%{width:0}25%,100%{width:820px}}
@keyframes ty1{0%,27%{width:0}52%,100%{width:820px}}
.arrow{animation:ar 9s steps(1) infinite}@keyframes ar{0%,53%{opacity:0}56%,62%,68%,74%,80%,86%,92%,98%{opacity:1}59%,65%,71%,77%,83%,89%,95%{opacity:0}}"""
save('dialogue.svg',svg(W,H,''.join(b),css))

# ---------- BOSS BATTLE ----------
W,H=1000,330
b=[window(4,12,W-8,H-16,'BOSS BATTLE')]
# arena floor
b.append(f'<rect x="20" y="40" width="{W-40}" height="190" fill="#1B0A14"/>')
for i in range(0,W-40,24): b.append(f'<rect x="{20+i}" y="196" width="12" height="2" fill="#3A1A2A"/>')
b.append(f'<ellipse cx="250" cy="206" rx="80" ry="10" fill="#0D0509"/><ellipse cx="762" cy="200" rx="90" ry="12" fill="#0D0509"/>')
b.append(f'<g class="hero">{sprite(HERO,186,78,8)}</g>')
b.append(f'<g class="boss">{sprite(BOSS,690,58,9,BOSS_PAL)}</g>')
b.append(f'<g class="slash"><rect x="726" y="92" width="8" height="8" fill="#fff"/><rect x="734" y="100" width="8" height="8" fill="#fff"/><rect x="742" y="108" width="8" height="8" fill="#fff"/><rect x="750" y="116" width="8" height="8" fill="#fff"/><rect x="758" y="124" width="8" height="8" fill="{C["gold"]}"/><rect x="766" y="132" width="8" height="8" fill="{C["gold"]}"/></g>')
# boss HP plate
b.append(f'<rect x="400" y="52" width="250" height="44" fill="{C["ink"]}" opacity=".85"/><text x="412" y="72" font-size="15" class="b">FIREWALL  Lv 60</text>')
b.append(f'<rect x="412" y="80" width="226" height="8" fill="#2a1822"/><rect x="412" y="80" width="226" height="8" fill="{C["red"]}" class="bhp"/>')
# hero HP plate
b.append(f'<rect x="40" y="52" width="250" height="44" fill="{C["ink"]}" opacity=".85"/><text x="52" y="72" font-size="15" class="b gold">SANJAIY  Lv 99</text>')
b.append(f'<rect x="52" y="80" width="226" height="8" fill="#2a1822"/><rect x="52" y="80" width="226" height="8" fill="{C["green"]}"/>')
# battle log box
b.append(f'<rect x="20" y="238" width="{W-40}" height="68" fill="{C["ink"]}"/><rect x="24" y="242" width="{W-48}" height="60" fill="none" stroke="{C["edge"]}" stroke-width="2"/>')
msgs=["A wild FIREWALL appears!","Sanjaiy uses Recon. Found 3 open ports.","Sanjaiy uses Phantom Phish! It's super effective.",
      "Sanjaiy uses Privilege Escalation! Critical hit.","FIREWALL fainted. Domain admin obtained!","Sanjaiy writes the report. The blue team levels up."]
for i,m in enumerate(msgs): b.append(f'<text x="44" y="280" font-size="21" class="msg m{i}">{m}</text>')
n=len(msgs); seg=100/n; T=n*2.2
css=f".msg{{opacity:0;animation:msg {T}s steps(1) infinite}}"+''.join(f".m{i}{{animation-delay:{i*2.2}s}}" for i in range(n))
css+=f"@keyframes msg{{0%{{opacity:1}}{seg:.2f}%,100%{{opacity:0}}}}"
hp=[1,1,.62,.22,0,0]
css+=".bhp{transform-origin:412px 0;animation:hp %ss steps(1) infinite}@keyframes hp{"%T+''.join(f"{i*seg:.2f}%{{transform:scaleX({hp[i]})}}" for i in range(n))+"100%{transform:scaleX(1)}}"
# boss: shake on hits, vanish when fainted, return at loop
css+=".boss{animation:boss %ss steps(1) infinite}@keyframes boss{0%%{opacity:1;transform:none}%.2f%%{transform:translateX(6px)}%.2f%%{transform:none}%.2f%%{transform:translateX(-6px)}%.2f%%{transform:none}%.2f%%{opacity:0}100%%{opacity:0}}"%(T,2*seg,2*seg+2,3*seg,3*seg+2,4*seg)
css+=".hero{animation:hero %ss ease-in-out infinite}@keyframes hero{0%%,%.2f%%{transform:none}%.2f%%{transform:translateX(60px)}%.2f%%,%.2f%%{transform:none}%.2f%%{transform:translateX(60px)}%.2f%%,100%%{transform:none}}"%(T,2*seg-3,2*seg,2*seg+4,3*seg-3,3*seg,3*seg+4)
css+=".slash{opacity:0;animation:sl %ss steps(1) infinite}@keyframes sl{0%%{opacity:0}%.2f%%{opacity:1}%.2f%%{opacity:0}%.2f%%{opacity:1}%.2f%%{opacity:0}}"%(T,2*seg,2*seg+3,3*seg,3*seg+3)
save('boss.svg',svg(W,H,''.join(b),css))

# ---------- SKILL TREE ----------
W,H=1000,300
b=[window(4,12,W-8,H-16,'SKILL TREE')]
N={'recon':(90,150,'Recon'),'phish':(250,95,'Phishing'),'web':(250,205,'Web exploits'),'access':(420,150,'Initial access'),
   'priv':(590,150,'Priv. escalation'),'lat':(750,95,'Lateral movement'),'pers':(750,205,'Persistence'),'da':(905,150,'Domain admin')}
E=[('recon','phish'),('recon','web'),('phish','access'),('web','access'),('access','priv'),('priv','lat'),('priv','pers'),('lat','da'),('pers','da')]
for a,c in E:
    x1,y1,_=N[a]; x2,y2,_=N[c]; xm=(x1+x2)//2
    d=f'M{x1} {y1} H{xm} V{y2} H{x2}'
    b.append(f'<path d="{d}" fill="none" stroke="{C["ink"]}" stroke-width="8"/><path d="{d}" fill="none" stroke="{C["red"]}" stroke-width="4" class="wire"/>')
for k,(x,y,lab) in N.items():
    big=k=='da'
    s=24 if big else 18
    b.append(f'<rect x="{x-s}" y="{y-s}" width="{2*s}" height="{2*s}" fill="{C["ink"]}" transform="rotate(45 {x} {y})"/>')
    b.append(f'<rect x="{x-s+4}" y="{y-s+4}" width="{2*s-8}" height="{2*s-8}" fill="{C["gold"] if big else "#3B1426"}" stroke="{C["gold"]}" stroke-width="3" transform="rotate(45 {x} {y})" class="{"crown" if big else ""}"/>')
    b.append(f'<rect x="{x-4}" y="{y-4}" width="8" height="8" fill="{C["ink"] if big else C["gold"]}"/>')
    ty=y+(46 if y>=150 else -30)
    b.append(f'<text x="{x}" y="{ty}" text-anchor="middle" font-size="15" class="{"gold b" if big else ""}">{lab}</text>')

css=".wire{stroke-dasharray:6 6;animation:flow .8s linear infinite}@keyframes flow{to{stroke-dashoffset:-12}}.crown{animation:tw 1.2s steps(2) infinite}@keyframes tw{50%{opacity:.55}}"
save('skilltree.svg',svg(W,H,''.join(b),css))
