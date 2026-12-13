"""Static pages of the printout edition."""
import math, pyfiglet
from printkit import *

def fig(text,font='roman'):
    ls=pyfiglet.figlet_format(text,font=font,width=400).rstrip('\n').split('\n')
    while ls and not ls[-1].strip(): ls.pop()
    while ls and not ls[0].strip(): ls.pop(0)
    return [l.rstrip() for l in ls]

# ---------- ASCII globe frames ----------
GR,GC,R=31,66,13.5           # rows, cols, radius in rows
ASP=LH/CW
L=(-.55,.6,.6); ln=math.sqrt(sum(v*v for v in L)); L=tuple(v/ln for v in L)
RAMP=' .,:-=+*#%'
NODES=[(.3,.2),(.5,1.1),(.1,2.0),(-.35,2.6),(-.1,3.5),(.45,4.3),(-.5,5.0),(.2,5.7)]
PATH=[0,1,2,3,4]   # hops of the attack path (indices into NODES); last one is the crown
def sph(lat,lon): return (math.cos(lat)*math.sin(lon), math.sin(lat), math.cos(lat)*math.cos(lon))
def arc(a,b,n=40):
    A,B=sph(*NODES[a]),sph(*NODES[b]); out=[]
    for k in range(n+1):
        t=k/n; v=[A[i]*(1-t)+B[i]*t for i in range(3)]; m=math.sqrt(sum(x*x for x in v)); out.append(tuple(x/m for x in v))
    return out
PATHPTS=[p for i in range(len(PATH)-1) for p in arc(PATH[i],PATH[i+1])]
def frame(rot):
    cy,cx=GR/2,GC/2; grid=[[(' ',INK) for _ in range(GC)] for _ in range(GR)]
    def put(x,y,z,ch,col,front_only=True):
        if front_only and z<0.05: return
        j=int(round(cx+x*R*ASP)); i=int(round(cy-y*R))
        if 0<=i<GR and 0<=j<GC: grid[i][j]=(ch,col)
    def rotv(v):
        x,y,z=v; c,s=math.cos(rot),math.sin(rot); return (x*c+z*s, y, -x*s+z*c)
    for i in range(GR):
        for j in range(GC):
            x=(j-cx)/(R*ASP); y=(cy-i)/R; d=x*x+y*y
            if d>1: continue
            z=math.sqrt(1-d)
            # back-rotate to globe space
            c,s=math.cos(-rot),math.sin(-rot); gx,gz=x*c+z*s,-x*s+z*c
            lat=math.asin(max(-1,min(1,y))); lon=math.atan2(gx,gz)
            l=max(0,x*L[0]+y*L[1]+z*L[2]); l2=.12+.88*l
            g_lat=abs(lat/(math.pi/6)-round(lat/(math.pi/6)))<.07
            g_lon=abs(lon/(math.pi/6)-round(lon/(math.pi/6)))<.075 and abs(lat)<1.25
            k=min(len(RAMP)-1,int(l2*(len(RAMP)-1)+.35))
            ch=RAMP[k]
            if g_lat or g_lon: ch=RAMP[k+3] if k<=3 else RAMP[max(1,k-4)]
            grid[i][j]=(ch,INK)
    # attack path
    for v in PATHPTS:
        x,y,z=rotv(v); put(x,y,z,'*',RED)
    for k,(la,lo) in enumerate(NODES):
        x,y,z=rotv(sph(la,lo))
        if k==PATH[-1]: put(x,y,z,'@',RED)
        else: put(x,y,z,'O' if k in PATH else 'o',RED if k in PATH else INK)
    # orbit ring (tilted ellipse), hidden behind the globe
    for k in range(260):
        t=2*math.pi*k/260; ex,ey=1.75*math.cos(t),.26*math.sin(t); ez=math.sin(t)
        tx=ex*math.cos(-.18)-ey*math.sin(-.18); ty=ex*math.sin(-.18)+ey*math.cos(-.18)-.25
        if ez<0 and tx*tx+ty*ty<1: continue
        j=int(round(cx+tx*R*ASP*.56)); i=int(round(cy-ty*R))
        if 0<=i<GR and 0<=j<GC and (ez>=0 or grid[i][j][0]==' '): grid[i][j]=('=' if ez>=0 else '-',RED)
    return grid
def grid_svg(grid,row0,col0,cls=''):
    out=[]
    for i,row in enumerate(grid):
        parts=[]; cur=None; buf=''
        for ch,col in row:
            if col!=cur and buf: parts.append((buf,cur)); buf=''
            cur=col; buf+=ch
        if buf: parts.append((buf,cur))
        inner=''.join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t,c in parts)
        out.append(f'<text x="{X0+col0*CW:.1f}" y="{34+(row0+i)*LH}" font-size="12" xml:space="preserve">{inner}</text>')
    return f'<g class="{cls}">'+''.join(out)+'</g>'

# ---------- PAGE 1: hero ----------
b=[]; r=0
b.append(line(r,'PROFILE.PRT'.ljust(40)+'PAGE 001'.center(37)+'PRINTED ON A RED TEAM PRINTER'.rjust(40),FADE)); r+=2
first=fig('SANJAIY'); last=fig('ANBALAGAN','roman')
for l in first: b.append(line(r,l.center(COLS)[:COLS])); r+=1
r+=1
lw=max(map(len,last))
for l in last: b.append(f'<text x="{(W-lw*6.0)/2:.1f}" y="{34+r*LH-4}" fill="{RED}" font-size="10" xml:space="preserve">{esc(l)}</text>'); r+=1
r+=1
b.append(line(r,'-'*COLS,FADE)); r+=2
g0=r
N=24
frames=[grid_svg(frame(2*math.pi*k/N),g0,0,f'gf g{k}') for k in range(N)]
b+=frames
right=[('SUBJECT','Sanjaiy Anbalagan'),('ROLE','Red team lead'),('SPECIALTY','Adversary emulation'),('TERRAIN','Active Directory, web, people'),('STATUS','Engaged. Authorized targets only.')]
rr=g0+3
for k,v in right:
    b.append(spans(rr,[(k.ljust(12,'.')+' ',FADE),(v,INK)],x=X0+69*CW)); rr+=1
rr+=1
for l in ['This page was printed by the person who will','break into your network, with your permission,','before anyone else does. Then I help you close','every door I walked through.']:
    b.append(line(rr,l,x=X0+69*CW)); rr+=1
rr+=2
b.append(spans(rr,[('FIG. 1  ',RED),('Target organisation, rotating.',INK)],x=X0+69*CW)); rr+=1
b.append(spans(rr,[('        o ',INK),(' host on the network',FADE)],x=X0+69*CW)); rr+=1
b.append(spans(rr,[('        O ',RED),(' host I compromised',FADE)],x=X0+69*CW)); rr+=1
b.append(spans(rr,[('        * ',RED),(' my route between them',FADE)],x=X0+69*CW)); rr+=1
b.append(spans(rr,[('        @ ',RED),(' domain controller. Game over.',FADE)],x=X0+69*CW)); rr+=1
r=g0+GR+1
b.append(line(r,'-'*COLS,FADE)); r+=1
rows=r+1
seg=100/N; T=N*.16
css=f".gf{{opacity:0;animation:gf {T:.2f}s steps(1) infinite}}"+''.join(f".g{k}{{animation-delay:{k*.16:.2f}s}}" for k in range(N))+f"@keyframes gf{{0%{{opacity:1}}{seg:.3f}%,100%{{opacity:0}}}}"
save('p1-hero.svg',doc(rows,''.join(b),css))
print('hero rows',rows,'name widths',max(map(len,first)),max(map(len,last)))

# ---------- PAGE 2: operator file + padlock ----------
b=[]; r=0
b.append(line(r,'SECTION 1'.ljust(20)+'OPERATOR FILE',RED,weight=600)); r+=2
tbl=[('HANDLE','sanjaiy003'),('NAME','Sanjaiy Anbalagan'),('ROLE','Red team lead'),('DISCIPLINE','Adversary emulation'),
     ('TERRAIN','Active Directory, web apps, cloud, people'),('MOTTO','Every wall has a door nobody watches.'),('RULE NO. 1','Authorized targets only. Always.')]
bar='+'+'-'*16+'+'+'-'*46+'+'
b.append(line(r,bar)); r+=1
for k,v in tbl:
    b.append(spans(r,[('| ',INK),(k.ljust(15),FADE),('| ',INK),(v.ljust(45),RED if k=='RULE NO. 1' else INK),('|',INK)])); r+=1
b.append(line(r,bar)); r+=1
lock=["        .-------.","       /  .---.  \\","      |  /     \\  |","      |  |     |  |","      '--'     |  |","  .------------'--'--.","  |   ___________   |","  |  |    .-.    |  |","  |  |   (   )   |  |","  |  |    | |    |  |","  |  |    '-'    |  |","  |  '-----------'  |","  '-----------------'","      OPEN. LOGGED."]
for i,l in enumerate(lock): b.append(line(2+i,l,RED if i>=13 or i<5 else INK,x=X0+70*CW))
save('p2-file.svg',doc(max(r,2+len(lock))+1,''.join(b)))

# ---------- PAGE 3: engagement log ----------
b=[]; r=0
b.append(line(r,'SECTION 2'.ljust(20)+'ENGAGEMENT LOG',RED,weight=600)); b.append(line(r,'sample run, fictional target'.rjust(COLS),FADE)); r+=2
log=[('08:52','RECON  ','124 hosts mapped. 3 forgotten subdomains still answering.'),
     ('09:40','PHISH  ','1 of 40 staff opened the "overdue invoice".'),
     ('10:15','ACCESS ','Foothold on FIN-LT-07. Nobody noticed.'),
     ('11:02','PRIVESC','Kerberoasted svc_backup. Password cracked in 6 minutes.'),
     ('13:30','MOVE   ','svc_backup -> FILE01 -> DC01.'),
     ('14:12','CROWN  ','DOMAIN ADMIN.'),
     ('14:13','REPORT ','Every step written down for the blue team.'),
     ('+2 wks','RETEST ','Same route attempted. Blocked at step 2. Good.')]
for i,(t,tag,msg) in enumerate(log):
    hot=tag.strip() in ('CROWN',)
    b.append(spans(r,[(t.ljust(9),FADE),('['+tag+'] ',RED),(msg,RED if hot else INK)])); r+=1
r+=1
b.append(line(r,'TIME TO DOMAIN ADMIN',FADE)); r+=1
bars=[('recon',58),('phish',48),('access',35),('privesc',47),('move',148),('crown',42)]
tot=sum(v for _,v in bars); segs=[]; labels=''
for name,v in bars:
    w=max(len(name)+2,round(v/tot*96)); segs.append(('#'*(w-1)+' ',RED if name=='crown' else INK)); labels+=name.ljust(w)
b.append(spans(r,segs+[('  5h 20m',INK)])); r+=1
b.append(line(r,labels,FADE)); r+=1
save('p3-log.svg',doc(r+1,''.join(b)))

# ---------- PAGE 4: arsenal ----------
b=[]; r=0
b.append(line(r,'SECTION 3'.ljust(20)+'ARSENAL',RED,weight=600)); r+=2
left=[('Nmap','recon'),('Amass','recon'),('Burp Suite','web'),('ffuf','web'),('BloodHound','active directory'),('Impacket','active directory'),('Rubeus','active directory')]
right=[('Metasploit','exploitation'),('Sliver','command and control'),('Wireshark','traffic'),('Kali Linux','home base'),('Python, Bash','automation'),('JavaScript, HTML, CSS','what I ship on GitHub'),('MITRE ATT&CK','the map')]
for i in range(max(len(left),len(right))):
    parts=[]
    if i<len(left): n,u=left[i]; parts+= [(n+' ',INK),('.'*(30-len(n)),FADE),(' '+u.ljust(22),FADE)]
    if i<len(right): n,u=right[i]; parts+= [('   ',INK),(n+' ',INK),('.'*(34-len(n)),FADE),(' '+u,FADE)]
    b.append(spans(r,parts)); r+=1
save('p4-arsenal.svg',doc(r+1,''.join(b)))

# ---------- PAGE 6: end of report, torn edge ----------
b=[]; r=0
b.append(line(r,'*'*COLS,FADE)); r+=2
b.append(line(r,'END OF REPORT'.center(COLS),RED,weight=600)); r+=2
for l in ['Want your network printed out like this?','Find me on GitHub. Bring a scope and a signed authorization.']:
    b.append(line(r,l.center(COLS))); r+=1
r+=1
b.append(line(r,'github.com/sanjaiy003'.center(COLS),INK,weight=600)); r+=2
b.append(line(r,'*'*COLS,FADE)); r+=1
rows=r+1
body=''.join(b)
svg_=doc(rows,body)
# torn bottom edge
import random
rr=random.Random(3); H=34+rows*LH+26; pts=[]; x=0
while x<=W: pts.append(f'{x},{H-14+rr.uniform(-6,6):.1f}'); x+=rr.uniform(8,18)
tear=f'<polygon points="0,{H} {" ".join(pts)} {W},{H}" fill="#ffffff00"/>'
svg_=svg_.replace(f'height="{H}" viewBox="0 0 {W} {H}">',f'height="{H}" viewBox="0 0 {W} {H}"><defs><clipPath id="torn"><polygon points="0,0 {W},0 {W},{H-14} {" ".join(reversed(pts))} 0,{H-14}"/></clipPath></defs><g clip-path="url(#torn)">',1)
svg_=svg_.replace('</svg>','</g></svg>')
save('p6-end.svg',svg_)
print('pages ok')
