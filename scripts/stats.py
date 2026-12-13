"""Fetch the player's GitHub stats and draw the Battle Record and World Map panels.
Runs in GitHub Actions with GITHUB_TOKEN; set SAMPLE=1 to draw with fake data."""
import os, json, datetime, random, urllib.request
from rpg import *
USER=os.environ.get('PROFILE_USER','sanjaiy003')
OUT=os.path.join(HERE,'..','rpg')
Q="""query($u:String!){user(login:$u){followers{totalCount}
contributionsCollection{contributionYears totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}
repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100,isFork:false){totalCount nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
def fetch():
    if os.environ.get('SAMPLE'):
        r=random.Random(1); start=datetime.date(2025,12,14)
        weeks=[[{'date':str(start+datetime.timedelta(w*7+d)),'contributionCount':max(0,int(r.gauss(1,3))),'weekday':d} for d in range(7)] for w in range(53)]
        return dict(lifetime=900,since=2021,followers=2,commits=180,prs=6,total=sum(d['contributionCount'] for w in weeks for d in w),weeks=weeks,repos=8,stars=3,
                    langs=[('HTML',40000,'#e34c26'),('Python',30000,'#3572A5'),('CSS',22000,'#563d7c'),('JavaScript',18000,'#f1e05a')])
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':Q,'variables':{'u':USER}}).encode(),
        headers={'Authorization':'bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json'})
    u=json.load(urllib.request.urlopen(req))['data']['user']
    cc=u['contributionsCollection']; langs={}
    for n in u['repositories']['nodes']:
        for e in n['languages']['edges']:
            k=e['node']['name']; langs.setdefault(k,[0,e['node']['color'] or '#999']); langs[k][0]+=e['size']
    yrs=cc['contributionYears']
    yq='query($u:String!){user(login:$u){'+' '.join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{contributionCalendar{{totalContributions}}}}' for y in yrs)+'}}'
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':yq,'variables':{'u':USER}}).encode(),
        headers={'Authorization':'bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json'})
    yu=json.load(urllib.request.urlopen(req))['data']['user']
    lifetime=sum(v['contributionCalendar']['totalContributions'] for v in yu.values())
    return dict(lifetime=lifetime,since=min(yrs) if yrs else datetime.date.today().year,followers=u['followers']['totalCount'],commits=cc['totalCommitContributions'],prs=cc['totalPullRequestContributions'],
                total=cc['contributionCalendar']['totalContributions'],weeks=[w['contributionDays'] for w in cc['contributionCalendar']['weeks']],
                repos=u['repositories']['totalCount'],stars=sum(n['stargazerCount'] for n in u['repositories']['nodes']),
                langs=sorted(((k,v[0],v[1]) for k,v in langs.items()),key=lambda t:-t[1]))
def streaks(days):
    cur=best=run=0
    for d in days:
        run=run+1 if d['contributionCount']>0 else 0; best=max(best,run)
    for d in reversed(days):
        if d['contributionCount']>0: cur+=1
        elif cur==0 and d is days[-1]: continue
        else: break
    return cur,best
def main():
    s=fetch(); days=[d for w in s['weeks'] for d in w]; cur,best=streaks(days)
    level=1+s['lifetime']//20; into=s['lifetime']%20
    # ----- Battle record
    W,H=490,420
    b=[window(4,12,W-8,H-16,'BATTLE RECORD')]
    b.append(f'<text x="34" y="66" font-size="15" class="dim">Level</text><text x="34" y="100" font-size="36" class="h gold">{level}</text>')
    b.append(f'<text x="120" y="66" font-size="15" class="dim">XP  {s["lifetime"]} lifetime contributions</text>'+bar(120,80,330,into/20,C['green'],12)+f'<text x="120" y="116" font-size="13" class="dim">{20-into} XP to level {level+1}  •  adventuring since {s["since"]}</text>')
    tiles=[('Commits',s['commits']),('Pull requests',s['prs']),('Public repos',s['repos']),('Stars',s['stars']),('Streak',f'{cur} days'),('Best streak',f'{best} days')]
    for i,(k,v) in enumerate(tiles):
        x=34+(i%2)*215; y=140+(i//2)*58
        b.append(f'<rect x="{x}" y="{y}" width="200" height="48" fill="#24101C" stroke="{C["inner"]}" stroke-width="2"/><text x="{x+12}" y="{y+20}" font-size="13" class="dim">{k}</text><text x="{x+12}" y="{y+40}" font-size="19" class="b">{v}</text>')
    b.append(f'<text x="34" y="334" font-size="13" class="h gold">SPELLS MASTERED</text>')
    langs=s['langs'][:5]; tot=sum(l[1] for l in langs) or 1; x=34
    b.append(f'<rect x="32" y="344" width="426" height="16" fill="{C["ink"]}"/>')
    for n,sz,col in langs:
        w=round(422*sz/tot); b.append(f'<rect x="{x}" y="346" width="{w}" height="12" fill="{col}"/>'); x+=w
    x=34
    for n,sz,col in langs:
        lab=f'{n} {round(100*sz/tot)}%'
        b.append(f'<rect x="{x}" y="372" width="10" height="10" fill="{col}"/><text x="{x+15}" y="382" font-size="13">{lab}</text>'); x+=len(lab)*7.6+34
    open(os.path.join(OUT,'stats.svg'),'w').write(svg(W,H,''.join(b)))

    # ----- Achievements (unlocked from real stats)
    W,H=490,420
    b=[window(4,12,W-8,H-16,'ACHIEVEMENTS')]
    nl=len(s['langs'])
    A=[('First Quest','1 public repo',s['repos'],1),('Web Smith','5 public repos',s['repos'],5),
       ('Polyglot','4 languages used',nl,4),('Century','100 lifetime contributions',s['lifetime'],100),
       ('Iron Will','7-day streak',best,7),('Marathon','30-day streak',best,30),
       ('Star Collector','10 stars earned',s['stars'],10),('Party Leader','10 followers',s['followers'],10)]
    TROPHY=["YYYYYYYY","YWYYYYYY","YWYYYYYY",".YYYYYY.","..YYYY..","...YY...","..YYYY..",".YYYYYY."]
    LOCK=["..GGGG..",".G....G.",".G....G.","GGGGGGGG","GGGDDGGG","GGGDDGGG","GGGGGGGG","GGGGGGGG"]
    pal={'Y':C['gold'],'W':'#FFF3C4','G':'#5a4452','D':C['ink']}
    done=sum(v>=t for _,_,v,t in A)
    b.append(f'<text x="456" y="56" text-anchor="end" font-size="14" class="dim">{done} of {len(A)} unlocked</text>')
    for i,(n,d,v,t) in enumerate(A):
        x=34+(i%2)*215; y=70+(i//2)*80; ok=v>=t
        b.append(f'<rect x="{x}" y="{y}" width="200" height="68" fill="{"#2E1424" if ok else "#1B0D16"}" stroke="{C["gold"] if ok else "#3A2533"}" stroke-width="2"/>')
        icon=TROPHY if ok else LOCK
        for j,row in enumerate(icon):
            for k,ch in enumerate(row):
                if ch!='.': b.append(f'<rect x="{x+12+k*4}" y="{y+18+j*4}" width="4" height="4" fill="{pal[ch]}"/>')
        b.append(f'<text x="{x+54}" y="{y+28}" font-size="15" class="{"gold" if ok else "dim"}">{n}</text>')
        b.append(f'<text x="{x+54}" y="{y+48}" font-size="12" class="dim">{d if ok else f"{min(v,t)} / {t}"}</text>')
        if not ok: b.append(bar(x+54,y+54,130,min(v,t)/t,C['inner'],4,8) if False else f'<rect x="{x+54}" y="{y+55}" width="130" height="3" fill="#3A2533"/><rect x="{x+54}" y="{y+55}" width="{int(130*min(v,t)/t)}" height="3" fill="{C["red"]}"/>')
    open(os.path.join(OUT,'achievements.svg'),'w').write(svg(W,H,''.join(b)))
    # ----- World map
    W,H=1000,260; T=16; X0,Y0=60,70
    b=[window(4,12,W-8,H-16,'WORLD MAP')]
    counts=sorted(d['contributionCount'] for d in days if d['contributionCount']>0)
    q=[counts[int(len(counts)*f)] if counts else 1 for f in (.25,.5,.75)]
    def lvl(c): return 0 if c==0 else 1+sum(c>t for t in q)
    TC=['#22121D','#4A1A2C','#7A1F33','#B8283F','#FF3D51']
    for i,d in enumerate(('Mon','','Wed','','Fri','')): 
        if d: b.append(f'<text x="{X0-10}" y="{Y0+(i+1)*T+12}" text-anchor="end" font-size="12" class="dim">{d}</text>')
    lastm=None
    for wi,w in enumerate(s['weeks']):
        for d in w:
            x=X0+wi*T; y=Y0+d['weekday']*T; L=lvl(d['contributionCount'])
            b.append(f'<rect x="{x}" y="{y}" width="{T-2}" height="{T-2}" fill="{TC[L]}"/>')
            if L>=3: b.append(f'<rect x="{x}" y="{y}" width="{T-2}" height="3" fill="#fff" opacity=".25"/>')
            if L==0 and (wi*7+d['weekday'])%5==0: b.append(f'<rect x="{x+5}" y="{y+6}" width="3" height="3" fill="#3A2030"/>')
        m=w[0]['date'][5:7]
        if m!=lastm:
            b.append(f'<text x="{X0+wi*T}" y="{Y0-10}" font-size="12" class="dim">{datetime.date(2000,int(m),1).strftime("%b")}</text>'); lastm=m
    ld=days[-1]; lx=X0+(len(s['weeks'])-1)*T; ly=Y0+ld['weekday']*T
    b.append(f'<g class="bob">{sprite(HERO,lx-9,ly-34,2)}</g>')
    b.append(f'<text x="{X0}" y="{H-28}" font-size="13" class="dim">Each tile is a day. Hotter tiles, more battles fought.</text>')
    for i,c in enumerate(TC): b.append(f'<rect x="{W-200+i*20}" y="{H-40}" width="14" height="14" fill="{c}"/>')
    b.append(f'<text x="{W-210}" y="{H-28}" text-anchor="end" font-size="12" class="dim">Calm</text><text x="{W-94}" y="{H-28}" font-size="12" class="dim">Intense</text>')
    open(os.path.join(OUT,'map.svg'),'w').write(svg(W,H,''.join(b),".bob{animation:bob 1s steps(2) infinite}@keyframes bob{50%{transform:translateY(-3px)}}"))
if __name__=='__main__': main()
