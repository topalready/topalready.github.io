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
SHOTS=pathlib.Path(os.environ.get('SHOTS','/home/claude/shots'))/'2026-12-01'  # from the repo's "screens" branch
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




# "condo edition: the fly also kaypoh condos one" (1 Dec 2026). Facts as the app shows them on 1 Dec 2026
# (data.json checked 30 Nov 2026 14:29 + overrides.json "top" entries):
# The Myst TOP obtained 2026 (month not published, dated listings); The Hill @ One North TOP Sept 2026 (agent rental listings);
# Altura (EC) TOP 3 Feb 2026 (HDB's list of EC TOPs), app shows "Early completion" ~13 months ahead of Mar 2027 developer date;
# Pollen Collection TOP Sept 2026 (agent listings). 86 condo/EC rows in data.json.
# Photo dates from meta.json (screens branch, tag 2026-12-01). Descriptions only say what is plainly visible.
N=6
ASOF='1 Dec 2026'
CR='Imagery: Esri, Vantor, Earthstar Geographics, via World Imagery Wayback.'
CSS+="""
.s.g{padding-top:84px}
.ph{flex:none;border-radius:50px;border:11px solid #1c2040;box-shadow:0 26px 60px rgba(0,0,0,.3);overflow:hidden;background:#fff}
.dark .ph{border-color:#F7EFE2}
.ph img{width:100%;display:block}
.cred2{position:absolute;left:96px;right:96px;bottom:118px;font:500 21px/1.35 Fi;color:#9A8B7E}
.dark .cred2{color:#AFA6CF}
.two{display:flex;gap:26px;margin-top:34px}
.two div{flex:1}.two img{width:100%;border-radius:30px;border:3px solid #EFE3CF;display:block}
.dark .two img{border-color:#3A4170}
.two b{display:block;font:600 40px Fr;margin-top:12px}.two span{display:block;font:600 28px Fi;color:#7A6658}
.dark .two span{color:#D9CFE6}
.facts{display:flex;gap:16px;margin-top:26px;flex-wrap:wrap}
.facts span{background:#fff;border:2px solid #EFE3CF;border-radius:99px;padding:12px 26px;font:600 30px Fi;color:#3A2C26}
.facts span.ok{background:#E3F4EA;border-color:#BFE3CD;color:#2E7D55}
"""
def ph(rel,style,crop=None):
    from PIL import Image as I
    im=I.open(SHOTS/rel).convert('RGB')
    if crop: w,h=im.size;im=im.crop((0,int(h*crop[0]),w,int(h*crop[1])))
    im.thumbnail((900,2000));b=io.BytesIO();im.save(b,'JPEG',quality=90)
    return f'<div class="ph" style="{style}"><img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"></div>'
def two(sl,a,la,b,lb):
    return (f'<div class="two"><div><img src="{satf(sl,a)}"><b>{a} photo</b><span>{la}</span></div>'
            f'<div><img src="{satf(sl,b)}"><b>{b} photo</b><span>{lb}</span></div></div>')
def proj(n,kicker,title,sl,a,la,b,lb,facts,joke,src):
    return page(f'<div class="k">{kicker}</div><h2 style="font-size:66px">{title}</h2>'
      + two(sl,a,la,b,lb)
      + '<div class="facts">'+''.join(f'<span class="{c}">{t}</span>' for t,c in facts)+'</div>'
      + f'<p style="font-size:38px;margin-top:26px">{joke}</p>'
      + f'<div class="cred2">Satellite photos as shown in the app, date on each. {CR} {src} As shown in the app on {ASOF}.</div>',
      n=n,N=N,cls='g sat')
S=[]
S.append(page('<div class="k">condo edition 🏙️</div>'
  '<h2 style="font-size:78px;padding-right:170px">not BTO? the fly also <em>kaypoh</em> condos one</h2>'
  + two('the-myst','Apr 2012','two big roofs','Aug 2025','cranes everywhere')
  + '<p style="font-size:38px;margin-top:26px">The Myst. app now says: TOP obtained, 2026.<br>3 more condo/EC glow-ups → swipe</p>'
  + f'<div class="cred2">Satellite photos as shown in the app, date on each. {CR} TOP status as shown in the app on {ASOF}, from dated agent listings (TOP month not published).</div>',
  dark=True,n=1,N=N,cls='g sat',fly='right:70px;top:46px;width:150px;height:150px;transform:rotate(12deg)'))
S.append(proj(2,'2026 TOP club #1','The Hill @ One North','the-hill-one-north','Jun 2012','trees','Oct 2024','red soil + construction',
  [('condo',''),('TOP obtained, Sept 2026','ok')],
  'trees → red soil → TOP obtained.<br>the fly blink one time only 😳','TOP from agent rental listings.'))
S.append(proj(3,'2026 TOP club #2','Altura (EC)','altura','Apr 2012','forest','Aug 2025','blocks up',
  [('EC',''),('TOP obtained, Feb 2026','ok'),('early completion','ok')],
  'app says ~13 months ahead of the developer’s<br>listed date. the fly very proud 🥹','TOP 3 Feb 2026 from HDB’s list of EC TOPs.'))
S.append(proj(4,'2026 TOP club #3','Pollen Collection','pollen-collection','Aug 2022','cleared land','Feb 2025','rows going up',
  [('condo',''),('TOP obtained, Sept 2026','ok')],
  'Jun 2012 was grass btw. 2015 photos all cloud,<br>the fly also cannot see 🌫️','TOP from agent listings.'))
S.append(page('<div class="k">how the fly checks</div><h2 style="font-size:64px">same thing for ur condo</h2>'
  '<div style="display:flex;gap:36px;margin-top:30px;justify-content:center">'
  + ph('altura/sheet.png','width:410px',(0.04,0.81)) + ph('the-hill-one-north/aerial.png','width:410px',(0.05,0.82)) + '</div>'
  '<p style="font-size:36px;margin-top:26px">left: TOP status + where it came from<br>right: drag “From above” back to 2012</p>'
  f'<div class="cred2" style="bottom:112px">Real screenshots of the app, Altura and The Hill @ One North, {ASOF}. {CR}</div>',
  n=5,N=N,cls='g'))
S.append(page('<div class="k">ur turn</div><h1 style="font-size:86px">search ur condo,<br>EC or BTO, scroll to <em>From above</em></h1>'
  '<p style="font-size:44px;margin-top:44px">see what ur home was<br>before it was ur home 👀</p>'
  '<div><span class="pill">link in bio 🪰</span></div>'
  '<p style="font-size:40px;margin-top:56px">which condo should the fly<br>check next? comment 👇</p>',
  dark=True,n=6,N=N,fly='right:90px;bottom:190px;width:250px;height:250px;transform:rotate(-8deg)'))
posts={'condo-edition':S}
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
