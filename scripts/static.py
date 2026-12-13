import random, os
from rpg import *
OUT=os.path.join(HERE,'..','rpg'); os.makedirs(OUT,exist_ok=True)
def save(name,s): open(os.path.join(OUT,name),'w').write(s)
R=random.Random(4)
# ---------- PLAYER CARD ----------
W,H=490,420
b=[window(4,12,W-8,H-16,'PLAYER')]
b.append(f'<rect x="34" y="50" width="140" height="140" fill="{C["ink"]}"/><rect x="38" y="54" width="132" height="132" fill="#24101C"/>'+sprite(HERO,40,56,8))
b.append(f'<text x="194" y="74" font-size="24" class="b gold">Sanjaiy</text>')
rows=[('Class','Red Team Lead'),('Guild','Offensive Security'),('Title','The attacker you hire first')]
for i,(k,v) in enumerate(rows):
    b.append(f'<text x="194" y="{104+i*24}" font-size="15" class="dim">{k}</text><text x="262" y="{104+i*24}" font-size="15">{v}</text>')
for i,(k,frac,col) in enumerate([('HP',1,C['red']),('MP',.72,C['blue'])]):
    y=180+i*20
    b.append(f'<text x="194" y="{y+9}" font-size="14" class="b">{k}</text>'+bar(226,y,230,frac,col,8))
b.append(f'<text x="34" y="226" font-size="14" class="h gold">STATS</text>')
stats=[('Recon',.95),('Exploitation',.9),('Lateral movement',.88),('Evasion',.82),('Reporting',.97)]
for i,(k,v) in enumerate(stats):
    y=246+i*30
    b.append(f'<text x="34" y="{y+11}" font-size="15">{k}</text>'+bar(214,y,200,v,C['gold'],10)+f'<text x="456" y="{y+11}" text-anchor="end" font-size="14" class="gold">{int(v*99)}</text>')
save('player.svg',svg(W,H,''.join(b)))
# ---------- QUEST LOG ----------
b=[window(4,12,W-8,H-16,'QUEST LOG')]
b.append(f'<text x="34" y="62" font-size="15" class="red h">★ MAIN QUEST</text>')
b.append(f'<text x="34" y="86" font-size="17" class="b">Reach domain admin unseen</text><text x="456" y="86" text-anchor="end" font-size="14" class="grn">CLEARED</text>')
b.append(f'<text x="34" y="110" font-size="17" class="b">Help the blue team lock it down</text><text x="456" y="110" text-anchor="end" font-size="14" class="gold blink">ACTIVE</text>')
b.append(f'<rect x="34" y="128" width="422" height="2" fill="{C["inner"]}"/>')
b.append(f'<text x="34" y="156" font-size="15" class="gold h">◆ SIDE QUESTS</text>')
quests=[('nil','Wipe drives so nothing comes back',True),('Sanjaiy-portfolio','Build my personal portfolio',False),('iconic-salon','Launch a salon website',False),
        ('Chez-Renata','Serve a restaurant site',False),('Lydian-js-site','Ship a JavaScript site',False),('The-Rebel-Site','Raise The Rebel Site',False)]
for i,(r,d,active) in enumerate(quests):
    y=180+i*37
    if active:
        b.append(f'<rect x="28" y="{y-17}" width="434" height="36" fill="#3A1426" stroke="{C["gold"]}" stroke-width="1"/>')
    b.append(f'<text x="34" y="{y}" font-size="16" class="b{" gold" if active else ""}">{r}</text><text x="34" y="{y+16}" font-size="13" class="dim">{d}</text>')
    b.append(f'<text x="456" y="{y+7}" text-anchor="end" font-size="13" class="gold blink">ACTIVE</text>' if active else f'<text x="456" y="{y+7}" text-anchor="end" font-size="14" class="grn">✓</text>')
save('quests.svg',svg(W,H,''.join(b)))
# ---------- INVENTORY ----------
ICONS={
'sword':["........WW","......WWW.",".....WWW..","....WWW...","Y..WWW....",".YYWW.....","..YY......",".BYY......","BB..Y.....","B........."],
'shield':["RRRRRRRRRR","RWWWRRWWWR","RWRRRRRRWR","RWRRYYRRWR","RWRRYYRRWR",".RWRRRRWR.",".RWRRRRWR.","..RWRRWR..","...RWWR...","....RR...."],
'lens':["..WWWW....",".W....W...","W..BB..W..","W.B....W..","W......W..",".W....W...","..WWWWYY..","......YYY.",".......YYY","........YY"],
'paw':["..R....R..",".RRR..RRR.",".RRR..RRR.","R..R..R..R","RR......RR","RR.RRRR.RR","..RRRRRR..",".RRRRRRRR.",".RRRRRRRR.","..RRRRRR.."],
'fin':["..........","....B.....","...BB.....","..BBB.....","..BBBB....",".BBBBB....","BBBBBBB.B.","WWBWWBWWBW","W.WW.WW.WW",".........."],
'dragon':["....RR....","...RYYR...","..RYYYYR..","..RYWWYR..",".RYYWWYYR.",".RYYYYYYR.","RYYRYYRYYR","RYR.RR.RYR","RR......RR",".........."],
'book':[".BBBBBBBB.","BYYYYYYYYB","BYWWWWWWYB","BYYYYYYYYB","BYWWWWYYYB","BYYYYYYYYB","BYWWWWWWYB","BYYYYYYYYB","BBBBBBBBBB","WWWWWWWWWW"],
'scroll':["WWWWWWWW..","W......WW.",".W.YYY..W.",".W......W.",".W.YYYY.W.",".W......W.",".W.YY...W.",".W......W.","WW.....W..",".WWWWWWW.."],
'gem':["...BBBB...","..BWWBBB..",".BWBBBBBB.","BBBBBBBBBB",".BBBBBBBB.","..BBBBBB..","...BBBB...","....BB....","..........",".........."],
'term':["WWWWWWWWWW","W........W","W.G......W","W..G.....W","W...G....W","W..G.....W","W.G..GGG.W","W........W","WWWWWWWWWW","...WWWW..."]}
IP={'W':'#F1E4CC','Y':'#F6C453','B':'#5EA8FF','R':'#FF3D51','G':'#5BD69B'}
items=[('sword','Metasploit','Weapon'),('shield','Burp Suite','Armor'),('lens','Nmap','Tool'),('paw','BloodHound','Companion'),('fin','Wireshark','Tool'),
       ('dragon','Kali Linux','Mount'),('book','Python','Spellbook'),('scroll','JavaScript','Spellbook'),('gem','HTML / CSS','Gem'),('term','Bash','Spellbook')]
W,H=1000,280
b=[window(4,12,W-8,H-16,'INVENTORY')]
for i,(ic,name,kind) in enumerate(items):
    col,row=i%5,i//5; x=34+col*190; y=44+row*110
    b.append(f'<rect x="{x}" y="{y}" width="64" height="64" fill="{C["ink"]}"/><rect x="{x+3}" y="{y+3}" width="58" height="58" fill="#24101C" stroke="{C["inner"]}" stroke-width="2"/>')
    for j,rw in enumerate(ICONS[ic]):
        for k,ch in enumerate(rw):
            if ch!='.': b.append(f'<rect x="{x+7+k*5}" y="{y+7+j*5}" width="5" height="5" fill="{IP[ch]}"/>')
    b.append(f'<text x="{x+76}" y="{y+28}" font-size="16" class="b">{name}</text><text x="{x+76}" y="{y+48}" font-size="13" class="dim">{kind}</text>')
save('inventory.svg',svg(W,H,''.join(b)))
# ---------- SAVE POINT BUTTONS ----------
def button(name,label,icon):
    W,H=240,64
    b=[window(2,2,W-4,H-4)]
    b.append(f'<text x="30" y="40" font-size="18" class="b gold">{icon}</text><text x="56" y="40" font-size="18" class="b">{label}</text>')
    save(name,svg(W,H,''.join(b)))
button('btn-portfolio.svg','Portfolio','►')
button('btn-repos.svg','All quests','►')
button('btn-follow.svg','Join party','►')
# ---------- GAME OVER / FOOTER ----------
W,H=1000,150
b=[f'<rect width="{W}" height="{H}" fill="{C["ink"]}"/>']
b.append(f'<text x="500" y="58" text-anchor="middle" font-size="34" class="h gold">THANKS FOR PLAYING</text>')
b.append(f'<text x="500" y="96" text-anchor="middle" font-size="20">Continue?</text>')
b.append(f'<text x="452" y="126" text-anchor="middle" font-size="20" class="b"><tspan class="blink red">►</tspan> YES</text><text x="560" y="126" text-anchor="middle" font-size="20" class="dim">NO</text>')
b.append(f'<text x="976" y="138" text-anchor="end" font-size="12" class="dim">Progress saved.</text>')
save('footer.svg',svg(W,H,''.join(b)))
import extras  # title screen, dialogue, boss battle, skill tree
print('ok')
