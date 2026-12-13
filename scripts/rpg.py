"""Shared RPG UI kit for the profile SVGs."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
FONT=open(os.path.join(HERE,'font.css')).read()
C=dict(bg='#120911',win1='#2B1020',win2='#170A12',edge='#F1E4CC',inner='#8E2235',text='#F1E4CC',dim='#B9A58C',
       gold='#F6C453',red='#FF3D51',green='#5BD69B',blue='#5EA8FF',ink='#07040A')
BASE=f"""{FONT}
text{{font-family:'PX',monospace;fill:{C['text']}}} .b{{font-weight:700}} .gold{{fill:{C['gold']}}} .dim{{fill:{C['dim']}}} .red{{fill:{C['red']}}} .grn{{fill:{C['green']}}}
 .h{{font-family:'SK',monospace;font-weight:700}} text{{font-variant-ligatures:none}}
.blink{{animation:bl 1.1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""
def svg(w,h,body,css='',defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
            f'<style>{BASE}{css}</style><defs><linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["win1"]}"/><stop offset="1" stop-color="{C["win2"]}"/></linearGradient>{defs}</defs>{body}</svg>')
def window(x,y,w,h,title=None,tw=None):
    """Pixel window: notched corners, light outer edge, crimson inner edge."""
    s=4
    pts=f"{x+s},{y} {x+w-s},{y} {x+w-s},{y+s} {x+w},{y+s} {x+w},{y+h-s} {x+w-s},{y+h-s} {x+w-s},{y+h} {x+s},{y+h} {x+s},{y+h-s} {x},{y+h-s} {x},{y+s} {x+s},{y+s}"
    o=f'<polygon points="{pts}" fill="{C["ink"]}"/>'
    o+=f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" fill="url(#wg)"/>'
    o+=f'<rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" fill="none" stroke="{C["edge"]}" stroke-width="4"/>'
    o+=f'<rect x="{x+11}" y="{y+11}" width="{w-22}" height="{h-22}" fill="none" stroke="{C["inner"]}" stroke-width="2"/>'
    if title:
        tw=tw or len(title)*11+34
        o+=f'<rect x="{x+22}" y="{y-2}" width="{tw}" height="20" fill="{C["ink"]}"/><rect x="{x+24}" y="{y}" width="{tw-4}" height="16" fill="{C["inner"]}"/>'
        o+=f'<text x="{x+22+tw/2}" y="{y+13}" text-anchor="middle" class="h" font-size="13">{title}</text>'
    return o
def bar(x,y,w,frac,color,h=10,seg=4):
    o=f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" fill="{C["ink"]}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#2a1822"/>'
    fw=int(w*frac)
    o+=f'<rect x="{x}" y="{y}" width="{fw}" height="{h}" fill="{color}"/><rect x="{x}" y="{y}" width="{fw}" height="3" fill="#fff" opacity=".35"/>'
    for i in range(seg,w,seg*4): o+=f'<rect x="{x+i}" y="{y}" width="1" height="{h}" fill="{C["ink"]}" opacity=".25"/>'
    return o
# 16x16 hooded rogue (original sprite)
PAL={'k':'#07040A','h':'#8E2235','H':'#C23A50','f':'#1A0B14','e':'#FF3D51','E':'#FFD2D8','c':'#3A1830','C':'#55223F','b':'#F6C453','d':'#DDE6F0','s':'#2a1822'}
HERO=["......kkkk......",
      ".....khhHHk.....",
      "....khhhhHHk....",
      "...khhffffhHk...",
      "...khfffffffk...",
      "...khfeEfeEfk...",
      "...khffffffhk...",
      "....khffffhk....",
      "...kkchhhhcck...",
      "..kccchHHhcCCk..",
      "..kcckbbbbkCCkd.",
      "..kcckccccckkdd.",
      "...kcckcckcck.k.",
      "...kcck..kcck...",
      "...kkkk..kkkk...",
      "................"]
def sprite(rows,x,y,px,pal=PAL,cls=''):
    o=f'<g class="{cls}">'
    for j,row in enumerate(rows):
        assert len(row)==16,(j,row)
        for i,ch in enumerate(row):
            if ch!='.': o+=f'<rect x="{x+i*px}" y="{y+j*px}" width="{px}" height="{px}" fill="{pal[ch]}"/>'
    return o+'</g>'

# walk frame: legs swapped
HERO_WALK=HERO[:12]+["...kcck..kcck...",
                     "..kcck....kcck..",
                     "..kkkk....kkkk..",
                     "................"]
# firewall monster (original sprite)
BOSS_PAL={'k':'#07040A','r':'#B3261E','R':'#E0452B','o':'#F28C38','w':'#F1E4CC','e':'#FF3D51','t':'#F1E4CC','m':'#3A0C10'}
BOSS=["................",
      ".kkkkkkkkkkkkkk.",
      ".krrRrrkrrRrrrk.",
      ".kkkkkkkkkkkkkk.",
      ".kRrrkrrRrrkrRk.",
      ".kwwwkkrrkkwwwk.",
      ".kwekwkRrkwekwk.",
      ".kwwwkrrrkwwwrk.",
      ".kkkkkkkkkkkkkk.",
      ".krmtmtmtmtmtrk.",
      ".krmmmmmmmmmmrk.",
      ".krtmtmtmtmtmrk.",
      ".kkkkkkkkkkkkkk.",
      ".korrkoRrkorrok.",
      ".kkkkkkkkkkkkkk.",
      "................"]
