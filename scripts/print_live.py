"""Live page of the printout edition: contribution year as ASCII ink. Runs daily in Actions."""
import datetime
from printkit import *
from stats import fetch, streaks
def main():
    s=fetch(); days=[d for w in s['weeks'] for d in w]; cur,best=streaks(days)
    counts=sorted(d['contributionCount'] for d in days if d['contributionCount']>0)
    q=[counts[int(len(counts)*f)] if counts else 1 for f in (.25,.5,.75)]
    def lvl(c): return 0 if c==0 else 1+sum(c>t for t in q)
    CH=['..',':: ','++','##','@@']
    b=[]; r=0
    b.append(line(r,'SECTION 4'.ljust(20)+'FIELD ACTIVITY',RED,weight=600)); b.append(line(r,f'live, reprinted daily  {datetime.date.today():%Y-%m-%d}'.rjust(COLS),FADE)); r+=2
    # month labels
    lab=[' ']*(len(s['weeks'])*2); last=None
    for wi,w in enumerate(s['weeks']):
        m=w[0]['date'][5:7]
        if m!=last:
            t=datetime.date(2000,int(m),1).strftime('%b')
            for k,ch in enumerate(t):
                if wi*2+k<len(lab): lab[wi*2+k]=ch
            last=m
    b.append(line(r,'     '+''.join(lab),FADE)); r+=1
    for wd in range(7):
        parts=[(['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][wd].ljust(5) if wd%2 else '     ',FADE)]
        for w in s['weeks']:
            d=next((x for x in w if x['weekday']==wd),None)
            if d is None: parts.append(('  ',INK)); continue
            L=lvl(d['contributionCount'])
            parts.append((['. ',':.','++','##','@@'][L], RED if L>=3 else (INK if L else '#B9B7AC')))
        b.append(spans(r,parts)); r+=1
    r+=1
    stats=[('contributions this year',s['total']),('lifetime',s.get('lifetime','-')),('commits',s['commits']),('public repos',s['repos']),('current streak',f'{cur}d'),('best streak',f'{best}d')]
    b.append(spans(r,sum(([(k+' ',FADE),(str(v),INK),('   ',INK)] for k,v in stats),[]))); r+=1
    b.append(spans(r,[('key  ',FADE),('. ',  '#B9B7AC'),('quiet   ',FADE),(':. ++ ',INK),('busy   ',FADE),('## @@ ',RED),('on fire',FADE)])); r+=1
    langs=s['langs'][:5]; tot=sum(l[1] for l in langs) or 1
    r+=1; b.append(line(r,'LANGUAGES ON GITHUB',FADE)); r+=1
    for n,sz,_ in langs:
        pct=sz/tot; b.append(spans(r,[(n.ljust(14),INK),('#'*max(1,round(pct*60)),RED if n==langs[0][0] else INK),(f' {round(pct*100)}%',FADE)])); r+=1
    save('p5-live.svg',doc(r+1,''.join(b)))
if __name__=='__main__': main()
