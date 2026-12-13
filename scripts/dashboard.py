"""Live graphics for the anime dashboard edition: isometric 3D contribution calendar and a 31-day line graph."""
import os, datetime, math
from stats import fetch, streaks
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','anime')
FONT="font-family:'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
def shade(h,k):
    r,g,b=(int(h[i:i+2],16) for i in (1,3,5)); return '#%02X%02X%02X'%(min(255,int(r*k)),min(255,int(g*k)),min(255,int(b*k)))
def iso(s,days):
    W,H=560,330; S=8.2; ox,oy=40,96
    counts=sorted(d['contributionCount'] for d in days if d['contributionCount']>0)
    mx=max(counts) if counts else 1
    TOP=['#1E1620','#5A1426','#8E1A2E','#C9223A','#FF3D51']
    q=[counts[int(len(counts)*f)] if counts else 1 for f in (.25,.5,.75)]
    def lvl(c): return 0 if c==0 else 1+sum(c>t for t in q)
    cells=[]
    for wi,w in enumerate(s['weeks']):
        for d in w: cells.append((wi,d['weekday'],d['contributionCount']))
    cells.sort(key=lambda c:(c[0]+c[1]))
    o=[f'<rect width="{W}" height="{H}" rx="10" fill="#0D1117"/>']
    cx,cy=math.cos(math.pi/6)*S, math.sin(math.pi/6)*S
    for wi,wd,c in cells:
        L=lvl(c); h=3+ (c/mx)*46 if c else 2
        x=ox+(wi+ (6-wd))*cx*.0+ (wi*cx) + (wd*cx)
        y=oy+ (wd*cy) - (wi*cy) + 26*cy
        x=ox+(wi+wd)*cx; y=oy+(wd-wi)*cy+52*cy
        top=TOP[L]
        p0=(x,y-h); p1=(x+cx,y-h-cy); p2=(x+2*cx,y-h); p3=(x+cx,y-h+cy)
        o.append(f'<polygon points="{x:.1f},{y:.1f} {x+cx:.1f},{y+cy:.1f} {p3[0]:.1f},{p3[1]:.1f} {p0[0]:.1f},{p0[1]:.1f}" fill="{shade(top,.62)}"/>')
        o.append(f'<polygon points="{x+cx:.1f},{y+cy:.1f} {x+2*cx:.1f},{y:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" fill="{shade(top,.8)}"/>')
        o.append(f'<polygon points="{p0[0]:.1f},{p0[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" fill="{top}"/>')
    cur,best=streaks(days); hi=max((d['contributionCount'] for d in days),default=0); avg=s['total']/max(1,len(days))
    o.append(f'<text x="20" y="28" style="{FONT}" font-size="15" font-weight="600" fill="#FF3D51">Contributions calendar</text>')
    lines=[f'{s["total"]} contributions in the last year',f'Current streak {cur} days',f'Best streak {best} days',f'Highest in a day {hi}',f'Average per day ~{avg:.2f}']
    for i,l in enumerate(lines): o.append(f'<text x="{W-20}" y="{H-92+i*18}" text-anchor="end" style="{FONT}" font-size="12" fill="{"#C9D1D9" if i else "#FF8A96"}">{l}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'+''.join(o)+'</svg>'
def graph(days, accent='#FF3D51', title_col='#FF3D51', line='#FFFFFF', bg='#0D1117', name="Sanjaiy's Contribution Graph"):
    last=days[-31:]; W,H=1000,330; L,R,T,B=70,30,50,60
    vals=[d['contributionCount'] for d in last]; mx=max(4,max(vals)); mx=math.ceil(mx/4)*4
    pw,ph=W-L-R,H-T-B
    def X(i): return L+i*pw/(len(vals)-1)
    def Y(v): return T+ph-(v/mx)*ph
    o=[f'<rect width="{W}" height="{H}" rx="10" fill="{bg}"/>']
    o.append(f'<text x="{W/2}" y="30" text-anchor="middle" style="{FONT}" font-size="17" font-weight="600" fill="{title_col}">{name}</text>')
    for k in range(5):
        v=mx*k/4; y=Y(v); o.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#21262D"/><text x="{L-10}" y="{y+4:.1f}" text-anchor="end" style="{FONT}" font-size="11" fill="#8B949E">{int(v)}</text>')
    for i,d in enumerate(last):
        o.append(f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{T}" y2="{T+ph}" stroke="#161B22"/>')
        o.append(f'<text x="{X(i):.1f}" y="{T+ph+18}" text-anchor="middle" style="{FONT}" font-size="10" fill="#8B949E">{int(d["date"][8:])}</text>')
    # smooth path
    pts=[(X(i),Y(v)) for i,v in enumerate(vals)]
    dpath=f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(1,len(pts)):
        x0,y0=pts[i-1]; x1,y1=pts[i]; mxp=(x0+x1)/2
        dpath+=f' C{mxp:.1f} {y0:.1f} {mxp:.1f} {y1:.1f} {x1:.1f} {y1:.1f}'
    o.append(f'<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{accent}" stop-opacity=".35"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></linearGradient></defs>')
    o.append(f'<path d="{dpath} L{pts[-1][0]:.1f} {T+ph} L{pts[0][0]:.1f} {T+ph}Z" fill="url(#ar)"/>')
    o.append(f'<path d="{dpath}" fill="none" stroke="{line}" stroke-width="2.5"/>')
    for x,y in pts: o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{accent}" stroke="#fff" stroke-width="1.5"/>')
    o.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" style="{FONT}" font-size="12" fill="#8B949E">Days</text>')
    o.append(f'<text transform="translate(22 {T+ph/2}) rotate(-90)" text-anchor="middle" style="{FONT}" font-size="12" fill="#8B949E">Contributions</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'+''.join(o)+'</svg>'
def main():
    s=fetch(); days=[d for w in s['weeks'] for d in w]
    open(os.path.join(OUT,'isometric.svg'),'w').write(iso(s,days))
    open(os.path.join(OUT,'graph.svg'),'w').write(graph(days))
    open(os.path.join(HERE,'..','mono','graph.svg'),'w').write(graph(days,accent='#9A9A9A',title_col='#EDEDED',line='#FFFFFF',bg='#161B22',name="sanjaiy003's Contribution Graph"))
if __name__=='__main__': main()
