"""Dot-matrix printout kit: continuous paper, tractor holes, green bars, two inks, print-head reveal."""
import os, html
HERE=os.path.dirname(os.path.abspath(__file__))
FONT=open(os.path.join(HERE,'printfont.css')).read()
OUT=os.path.join(HERE,'..','print'); os.makedirs(OUT,exist_ok=True)
W=1000; LH=17; CW=7.2; X0=76          # line height, char advance at 12px Plex Mono, text left edge
INK='#24221F'; RED='#C8231B'; FADE='#8C8A82'; PAPER='#FBFBF4'; BAR='#E3EFDC'
COLS=int((W-2*X0)/CW)
def esc(s): return html.escape(s,quote=False)
def paper(rows,top=34,bottom=26):
    H=top+rows*LH+bottom
    o=[f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']
    for r in range(0,rows+4,6):    # green bars every 3 lines
        y=top+(r)*LH-LH*.72
        o.append(f'<rect x="50" y="{y:.1f}" width="{W-100}" height="{3*LH}" fill="{BAR}"/>')
    for side in (0,W-50):
        o.append(f'<rect x="{side}" y="0" width="50" height="{H}" fill="#F4F4EA"/>')
    o.append(f'<line x1="50" x2="50" y1="0" y2="{H}" stroke="#C9C7B8" stroke-dasharray="2 4"/><line x1="{W-50}" x2="{W-50}" y1="0" y2="{H}" stroke="#C9C7B8" stroke-dasharray="2 4"/>')
    y=14
    while y<H:
        for cx in (25,W-25): o.append(f'<circle cx="{cx}" cy="{y}" r="6.5" fill="#E6E4D8" stroke="#CFCDBF"/>')
        y+=34
    return H,''.join(o)
def line(r,text,color=INK,x=X0,top=34,weight=400,size=12,cls=''):
    return f'<text x="{x}" y="{top+r*LH}" fill="{color}" font-size="{size}" font-weight="{weight}" class="{cls}" xml:space="preserve">{esc(text)}</text>'
def spans(r,parts,top=34,x=X0):
    """parts: list of (text,color)."""
    inner=''.join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t,c in parts)
    return f'<text x="{x}" y="{top+r*LH}" font-size="12" xml:space="preserve">{inner}</text>'
def doc(rows,body,extra_css='',top=34,speed=.045,delay=.2):
    """Wrap body in paper and a print-head reveal that prints line by line."""
    H,pp=paper(rows,top)
    dur=max(.6,rows*speed)
    css=f"""{FONT}
text{{font-family:'MO',monospace;text-rendering:geometricPrecision}} .dt{{font-family:'DT',monospace;font-weight:800}}
.reveal{{animation:rv {dur:.2f}s steps({rows}) {delay}s both}}@keyframes rv{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
.head{{animation:hd {dur:.2f}s steps({rows}) {delay}s both}}@keyframes hd{{from{{transform:translateY(0);opacity:1}}99%{{opacity:1}}to{{transform:translateY({rows*LH}px);opacity:0}}}}
.ink{{opacity:.93}}
@media (prefers-reduced-motion:reduce){{.reveal,.head{{animation:none}}.head{{opacity:0}}}}{extra_css}"""
    clip=f'<clipPath id="pr"><rect x="0" y="0" width="{W}" height="{top+rows*LH-LH+6}" class="reveal" style="transform-origin:0 {top-LH}px"/></clipPath>'
    head=(f'<g class="head"><rect x="56" y="{top-LH-2}" width="{W-112}" height="{LH+4}" fill="#2B2A27" opacity=".08"/>'
          f'<rect x="{W/2-40}" y="{top-LH-6}" width="80" height="{LH+12}" rx="3" fill="#3A3935"/><rect x="{W/2-34}" y="{top-LH}" width="68" height="3" fill="{RED}"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><style>{css}</style><defs>{clip}</defs>'
            f'{pp}<g clip-path="url(#pr)" class="ink">{body}</g>{head}</svg>')
def save(name,s): open(os.path.join(OUT,name),'w').write(s)
