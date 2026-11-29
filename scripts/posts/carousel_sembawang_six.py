import pathlib, asyncio
from playwright.async_api import async_playwright
FM='/root/vid/node_modules/@fontsource/'
import base64
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
FLY=open('/root/vid/fly.svg').read().replace('width="60" height="60"','width="100%" height="100%"')
CSS=f"""
@font-face{{font-family:Fr;src:url(data:font/woff2;base64,{b64(FM+'fraunces/files/fraunces-latin-600-normal.woff2')});font-weight:600}}
@font-face{{font-family:Fr;src:url(data:font/woff2;base64,{b64(FM+'fraunces/files/fraunces-latin-500-normal.woff2')});font-weight:500}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-500-normal.woff2')});font-weight:500}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-600-normal.woff2')});font-weight:600}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-700-normal.woff2')});font-weight:700}}
*{{box-sizing:border-box}}body{{margin:0}}
.s{{width:1080px;height:1350px;position:relative;overflow:hidden;background:#FFF8EC;color:#3A2C26;font-family:Fi;padding:110px 96px;display:flex;flex-direction:column}}
.s.dark{{background:#262C52;color:#F7EFE2}}
.k{{font:700 30px Fi;letter-spacing:.08em;text-transform:uppercase;color:#B0763A}}.dark .k{{color:#FFD36E}}
h1{{font:600 104px/1.02 Fr;margin:26px 0 0;letter-spacing:-.01em}}h2{{font:600 76px/1.08 Fr;margin:18px 0 6px}}
h1 em,h2 em{{font-style:normal;color:#E39A2A}}.dark h1 em,.dark h2 em{{color:#FFD36E}}
p{{font:500 40px/1.4 Fi;margin:30px 0 0;color:#6E5A4E}}.dark p{{color:#D9CFE6}}
.fly{{position:absolute;width:300px;height:300px}}
.foot{{position:absolute;left:96px;right:96px;bottom:70px;display:flex;justify-content:space-between;font:600 28px Fi;color:#9A7B5F}}.dark .foot{{color:#AFA6CF}}
.dots{{letter-spacing:6px}}
.row{{background:#fff;border:2px solid #EFE3CF;border-radius:30px;padding:24px 36px;margin-top:18px}}
.row b{{font:600 46px Fr;display:block}}.row span{{font:600 30px Fi;color:#7A6658}}
.bar{{height:18px;border-radius:9px;background:#EFE3CF;margin:12px 0 8px;overflow:hidden}}.bar i{{display:block;height:100%;background:#F2B33D;border-radius:9px}}
.note{{font:500 26px/1.4 Fi;color:#9A8B7E;margin-top:auto;padding:20px 0 70px}}
.pill{{display:inline-block;margin-top:44px;background:#F2B33D;color:#3A2C26;font:700 46px Fi;padding:22px 44px;border-radius:99px}}
.big{{font-size:300px;line-height:1;margin:auto 0;text-align:center}}.st h2{{font-size:96px}}.st p{{font-size:52px}}
"""
def page(body,dark=False,n=1,N=1,fly=None,cls=''):
    f=f'<div class="fly" style="{fly}">{FLY}</div>' if fly else ''
    d=''.join('●' if i==n else '○' for i in range(1,N+1))
    return f'<div class="s{" dark" if dark else ""} {cls}">{body}{f}<div class="foot"><span>TOP Already?</span><span class="dots">{d}</span></div></div>'
def bto(name,done,total,est):
    pct=0 if not total else done/total*100
    st=f'{done} of {total} blocks completed' if total else 'no blocks on HDB’s list yet'
    return f'<div class="row"><b>{name}</b><div class="bar"><i style="width:{max(pct,2):.0f}%"></i></div><span>{st} · est. {est}</span></div>'
SRC='<div class="note">Estimated dates from HDB (via BTO HQ). Block counts from HDB’s official list of completed blocks on data.gov.sg, as of 7 Nov 2026. Dates can change.</div>'
BUB=".bub{{background:#fff;border:2px solid #EFE3CF;border-radius:36px 36px 36px 8px;padding:34px 40px;font:500 46px/1.35 Fi;color:#3A2C26;margin-top:56px;max-width:860px}}.bub small{{display:block;font:700 28px Fi;color:#2E9C6B;margin-bottom:10px}}"

EXTRA="""
.vs{display:flex;gap:30px;margin-top:60px;flex:1}
.col{flex:1;background:#fff;border:2px solid #EFE3CF;border-radius:36px;padding:44px 36px;display:flex;flex-direction:column;align-items:center;text-align:center}
.col.f{background:#262C52;color:#F7EFE2;border-color:#262C52}
.col .who{font:700 30px Fi;letter-spacing:.08em;text-transform:uppercase;color:#B0763A}.col.f .who{color:#FFD36E}
.col .e{font-size:190px;line-height:1;margin:40px 0}
.col .t{font:600 50px/1.2 Fr}
.todo{margin-top:40px}
.todo div{display:flex;gap:28px;align-items:flex-start;background:#fff;border:2px solid #EFE3CF;border-radius:30px;padding:30px 36px;margin-top:20px;font:600 44px/1.25 Fi}
.todo div i{font-style:normal;flex:none;width:64px;height:64px;border-radius:50%;background:#F2B33D;font:700 36px/64px Fi;text-align:center}
.todo small{display:block;font:500 30px Fi;color:#7A6658;margin-top:6px}
.stat{margin-top:34px;font:600 40px/1.35 Fi;color:#3A2C26}.stat b{color:#E39A2A;font:600 56px Fr}
.huge{font:600 520px/1 Fr;color:#E39A2A;margin:10px 0 0;text-align:center}
.bub2{align-self:flex-end;background:#F2B33D;border-radius:36px 36px 8px 36px;padding:34px 40px;font:600 46px/1.35 Fi;color:#3A2C26;margin-top:30px;max-width:820px}
.bub2 small{display:block;font:700 28px Fi;color:#6B4A12;margin-bottom:10px}
"""
CSS+=BUB.replace('{{','{').replace('}}','}')+EXTRA
import io, json
from PIL import Image as _I
import os
SHOTS=pathlib.Path(os.environ.get('SHOTS','/home/claude/shots'))/'2026-11-29'  # from the repo's "screens" branch
def img(rel,w=1100):
    im=_I.open(SHOTS/rel).convert('RGB');im.thumbnail((w,w*3));b=io.BytesIO();im.save(b,'JPEG',quality=90)
    return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def satf(slug,date):
    f=[x for x in json.load(open(SHOTS/slug/'meta.json'))['frames'] if x['date']==date][0];return img(f'{slug}/{f["file"]}',760)
CSS+="""
.tn{display:flex;gap:34px;margin-top:26px;align-items:center}
.tn img{width:456px;height:456px;border-radius:34px;display:block;border:3px solid #EFE3CF}
.tn div{flex:1}.tn b{display:block;font:600 76px/1 Fr}.tn span{display:block;font:600 34px/1.3 Fi;color:#7A6658;margin-top:14px}
.tn+.tn{margin-top:22px}
.s.sat{padding-top:76px}.s.sat h2{font-size:64px;margin:10px 0 0}
.cred{position:absolute;left:96px;right:96px;bottom:120px;font:500 21px/1.35 Fi;color:#9A8B7E}
.phone{position:absolute;width:470px;border-radius:54px;border:12px solid #1c2040;box-shadow:0 30px 70px rgba(0,0,0,.35);overflow:hidden;background:#fff}
.phone img{width:100%;display:block}
.dark .phone{border-color:#F7EFE2}
.left{max-width:420px}.left h2{font-size:70px}.left p{font-size:36px}
"""




# "the fly's sunday rounds: sembawang got 6 BTOs one". Facts from data.json checked 29 Nov 2026 09:45:
# Sembawang Beacon launched Jul 2025 est Mar 2029; Deck Feb 2026 est Sept 2029; Voyage Feb 2026 est Jun 2030;
# Portico Jun 2026 est Sept 2029; Brook Jun 2026 est Dec 2029; Anchor Nov 2026 est Mar 2030. None delayed, none in overrides.
# 23% / 19% and "No delay announced" are what the app's own sheets show. Photo dates from meta.json (2026-11-29).
N=6
ASOF='29 Nov 2026'
CR='Imagery: Esri, Vantor, Earthstar Geographics, via World Imagery Wayback.'
SEN='Contains modified Copernicus Sentinel data 2026 (Sentinel-2, European Space Agency).'
CSS+="""
.s.g{padding-top:84px}
.ph{flex:none;border-radius:50px;border:11px solid #1c2040;box-shadow:0 26px 60px rgba(0,0,0,.3);overflow:hidden;background:#fff}
.dark .ph{border-color:#F7EFE2}
.ph img{width:100%;display:block}
.row2{display:flex;gap:40px;margin-top:34px;align-items:flex-start}.row2 .tx{flex:1}
.tx p{font-size:40px;margin-top:28px}.tx p b{color:#3A2C26}.dark .tx p b{color:#FFD36E}
.cred2{position:absolute;left:96px;right:96px;bottom:118px;font:500 21px/1.35 Fi;color:#9A8B7E}
.dark .cred2{color:#AFA6CF}
.rc{display:flex;justify-content:space-between;align-items:baseline;background:#fff;border:2px solid #EFE3CF;border-radius:26px;padding:20px 32px;margin-top:14px}
.rc b{font:600 42px Fr}.rc span{font:600 29px Fi;color:#7A6658;text-align:right}
.rc span em{font-style:normal;color:#3A2C26}
.pair{display:flex;gap:16px;align-items:center;margin-top:14px}
.pair img{width:250px;height:250px;border-radius:26px;display:block;border:3px solid #EFE3CF;object-fit:cover}
.pair .lab{flex:1;padding-left:14px;font:600 30px/1.3 Fi;color:#7A6658}.pair .lab b{display:block;font:600 44px/1.05 Fr;color:#3A2C26;margin-bottom:8px}
.pair i{font-style:normal;font:700 34px Fi;color:#E39A2A}
"""
def ph(rel,style,crop=None):
    from PIL import Image as I
    im=I.open(SHOTS/rel).convert('RGB')
    if crop: w,h=im.size;im=im.crop((0,int(h*crop[0]),w,int(h*crop[1])))
    im.thumbnail((900,2000));b=io.BytesIO();im.save(b,'JPEG',quality=90)
    return f'<div class="ph" style="{style}"><img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"></div>'
def meta(sl): return json.load(open(SHOTS/sl/'meta.json'))
def space(sl):
    from PIL import Image as I
    im=I.open(SHOTS/sl/'space.png').convert('RGB');w,h=im.size;t=int(h*0.235)
    im=im.crop((0,t,w,t+w));im.thumbnail((700,700));bb=io.BytesIO();im.save(bb,'JPEG',quality=92)
    return 'data:image/jpeg;base64,'+base64.b64encode(bb.getvalue()).decode()
S=[]
# 1 hook: the map
S.append(page('<div class="k">the fly’s sunday rounds</div>'
  '<h2 style="font-size:84px">sembawang got <em>6 BTOs</em> one 😵‍💫</h2>'
  '<div class="row2"><div class="tx"><p style="margin-top:10px">launched between Jul 2025 and Nov 2026.</p>'
  '<p>1 fly. 6 sites.<br>one by one also must check.</p><p>swipe →</p></div>'
  + ph('sembawang-deck/map.png','width:430px',(0,0.80)) + '</div>'
  + '<div class="cred2">Real screenshot of the app’s map around Sembawang Deck. Launch dates from HDB (via BTO HQ).</div>',
  dark=True,n=1,N=N,cls='g',fly='right:60px;top:40px;width:170px;height:170px;transform:rotate(12deg)'))
# 2 roll call
rows=[('Sembawang Beacon','Jul 2025','Mar 2029'),('Sembawang Deck','Feb 2026','Sept 2029'),('Sembawang Voyage','Feb 2026','Jun 2030'),
      ('Sembawang Portico','Jun 2026','Sept 2029'),('Sembawang Brook','Jun 2026','Dec 2029'),('Sembawang Anchor','Nov 2026','Mar 2030')]
S.append(page('<div class="k">roll call 📋</div><h2 style="font-size:66px">kaypoh fly taking attendance</h2>'
  + ''.join(f'<div class="rc"><b>{a.replace("Sembawang ","")}</b><span>launched {l}<br><em>est. {e}</em></span></div>' for a,l,e in rows)
  + f'<div class="cred2" style="bottom:116px">All six are “Sembawang ___”. Launch and estimated completion dates from HDB (via BTO HQ), as of {ASOF}. No delay announced for any of them. Estimates can change.</div>',
  n=2,N=N,cls='g'))
# 3 Sept 2025 photo vs latest from space, three sites
def pair(sl,short):
    m=meta(sl);f=[x for x in m['frames'] if x['date']=='Sept 2025'][0]
    return (f'<div class="pair"><img src="{img(sl+"/"+f["file"],660)}"><i>→</i><img src="{space(sl)}">'
            f'<div class="lab"><b>{short}</b>Sept 2025 photo<br>→ {m["space"]["date"]}</div></div>')
S.append(page('<div class="k">then vs “latest from space”</div><h2 style="font-size:60px">last year: green field.<br>now: <em>brown liao</em> 👀</h2>'
  + pair('sembawang-deck','Deck') + pair('sembawang-voyage','Voyage') + pair('sembawang-portico','Portico')
  + f'<div class="cred2">Left: satellite photos as shown in the app, date on each. {CR} Right: the app’s “Latest from space” (blurrier, wider view, each dot ~10 m). {SEN}</div>',
  n=3,N=N,cls='g sat'))
# 4 one site, big: deck
m=meta('sembawang-deck');f=[x for x in m['frames'] if x['date']=='Sept 2025'][0]
S.append(page('<div class="k">zoom in: Sembawang Deck</div>'
  f'<div class="two" style="display:flex;gap:28px;margin-top:34px"><div style="flex:1"><img style="width:100%;border-radius:30px;border:3px solid #EFE3CF;display:block" src="{img("sembawang-deck/"+f["file"],800)}"><b style="display:block;font:600 42px Fr;margin-top:14px">Sept 2025 photo</b></div>'
  f'<div style="flex:1"><img style="width:100%;border-radius:30px;border:3px solid #EFE3CF;display:block" src="{space("sembawang-deck")}"><b style="display:block;font:600 42px Fr;margin-top:14px">{m["space"]["date"]}</b></div></div>'
  '<p style="font-size:42px;color:#3A2C26">green grass → lots of bare brown ground around it.</p>'
  '<p style="font-size:38px;margin-top:18px">blur blur one, but the fly can see got something going on 🪰</p>'
  f'<div class="cred2">Left: {CR} Right: “Latest from space” as shown in the app (wider view). {SEN}</div>',
  n=4,N=N,cls='g sat'))
# 5 the app: sheet + aerial
S.append(page('<div class="k">ur turn</div><h2 style="font-size:64px">open ur sembawang one</h2>'
  '<div style="display:flex;gap:36px;margin-top:30px;justify-content:center">'
  + ph('sembawang-deck/sheet.png','width:410px',(0.05,0.82)) + ph('sembawang-voyage/aerial.png','width:410px',(0.04,0.81)) + '</div>'
  '<p style="font-size:36px;margin-top:26px">left: ur % of the estimated timeline + any delay news<br>right: drag “From above” back to 2012</p>'
  f'<div class="cred2" style="bottom:112px">Real screenshots of the app, Sembawang Deck and Sembawang Voyage, as of {ASOF}. {CR}</div>',
  n=5,N=N,cls='g'))
# 6 CTA
S.append(page('<div class="k">ur bto also can</div><h1>search ur BTO,<br>scroll to <em>From above</em></h1>'
  '<p style="font-size:44px;margin-top:44px">then scroll a bit more for<br>“Latest from space” 🛰️</p>'
  '<div><span class="pill">link in bio 🪰</span></div>'
  '<p style="font-size:40px;margin-top:56px">which sembawang one is urs?<br>tag ur future neighbour 👇</p>',
  dark=True,n=6,N=N,fly='right:90px;bottom:190px;width:250px;height:250px;transform:rotate(-8deg)'))
posts={'sembawang-six':S}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1080,'height':1350})
        for name,slides in posts.items():
            out=pathlib.Path(name);out.mkdir(exist_ok=True)
            for i,s in enumerate(slides,1):
                await pg.set_content(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{s}</body></html>');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(150)
                await pg.screenshot(path=f'{name}/{i}.png')
                from PIL import Image;Image.open(f'{name}/{i}.png').convert('RGB').save(f'{name}/{name}_{i}.jpg',quality=93)
        await b.close()
asyncio.run(main())
