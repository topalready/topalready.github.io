import asyncio, base64, subprocess, json, pathlib
from playwright.async_api import async_playwright
OUT=pathlib.Path('/home/claude/reel');SRC='/home/claude/rec2/2026-12-03-woodgrove-share/screen.mp4';SHARE='/home/claude/rec2/2026-12-03-woodgrove-share/share.mp4'
FM='/root/vid/node_modules/@fontsource/'
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
FLY=open('/root/vid/fly.svg').read().replace('width="60" height="60"','width="100%" height="100%"')
CSS=f"""@font-face{{font-family:Fr;src:url(data:font/woff2;base64,{b64(FM+'fraunces/files/fraunces-latin-600-normal.woff2')})}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-600-normal.woff2')});font-weight:600}}
@font-face{{font-family:Fi;src:url(data:font/woff2;base64,{b64(FM+'figtree/files/figtree-latin-700-normal.woff2')});font-weight:700}}
*{{box-sizing:border-box}}body{{margin:0;background:transparent}}
.s{{width:1080px;height:1920px;position:relative;background:#262C52;color:#F7EFE2;font-family:Fi;overflow:hidden}}
.bub{{position:absolute;left:60px;right:320px;top:80px;background:#FFF8EC;color:#3A2C26;border-radius:44px 44px 44px 10px;padding:30px 38px;font:700 56px/1.15 Fi}}
.bub small{{display:block;font:600 34px/1.3 Fi;color:#7A6658;margin-top:10px}}
.ph{{position:absolute;left:{(1080-692)//2}px;top:384px;width:692px;height:1460px;border-radius:70px;background:#12142b;box-shadow:0 30px 80px rgba(0,0,0,.45)}}
.tag{{position:absolute;left:0;right:0;top:1856px;text-align:center;font:600 22px Fi;color:#AFA6CF}}
.cr{{position:absolute;left:60px;right:330px;top:318px;font:600 20px/1.3 Fi;color:#AFA6CF}}
.end{{display:flex;flex-direction:column;justify-content:center;padding:0 90px}}
.end h1{{font:600 100px/1.05 Fr;margin:0}}.end h1 em{{font-style:normal;color:#FFD36E}}
.end p{{font:600 48px/1.35 Fi;color:#D9CFE6;margin:44px 0 0}}
.pill{{display:inline-block;margin-top:56px;background:#F2B33D;color:#3A2C26;font:700 56px Fi;padding:26px 52px;border-radius:99px}}
.k{{font:700 34px Fi;letter-spacing:.08em;text-transform:uppercase;color:#FFD36E;margin-bottom:30px}}
"""
SAT='Satellite photos: Esri, Vantor, Earthstar Geographics, via World Imagery Wayback.'
CAP={
 'c1':('ur friend got BTO? send them this 👇','',''),
 'c2':('search their BTO','woodgrove acres · HDB est. sept 2030',''),
 'c3':('press play: 2012 → now 👀','',SAT),
 'c4':('1 tap: 🎬 share timelapse video','',SAT),
 'c5':('ur friend gets this 🥹','real video made by the app',''),
}
SEG=[(3.56,6.67,2,'c1'),(6.67,11.11,3,'c1'),(11.11,12.6,1,'c2'),(15.15,18.16,3,'c3'),(18.16,27.5,2,'c3'),(28.0,39.9,4,'c4')]
def bg(k):
    t,s,cr=CAP[k]
    return (f'<div class="s"><div class="bub">{t}{f"<small>{s}</small>" if s else ""}</div>'
            f'{f"<div class=cr>{cr}</div>" if cr else ""}<div class="ph"></div>'
            '<div class="tag">real screen recording of topalready.github.io</div></div>')
def bgclip(k):
    t,s,cr=CAP[k]
    return f'<div class="s"><div class="bub">{t}<small>{s}</small></div><div class="tag">the actual video the app makes · topalready.github.io</div></div>'
END=('<div class="s end"><div class="k">make one for ur kaki</div><h1>search ur BTO → <em>From above</em> → 🎬 share</h1>'
     '<p>takes like 10 seconds only</p><div><span class="pill">link in bio 🪰</span></div>'
     '<p style="font-size:42px;margin-top:70px">tag the friend who<br>just balloted 👇</p></div>')
async def render():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1080,'height':1920})
        async def shot(html,path,omit=False,clip=None):
            await pg.set_content(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{html}</body></html>')
            await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(100)
            await pg.screenshot(path=str(path),omit_background=omit,clip=clip)
        for k in CAP: await shot(bg(k),OUT/f'bg_{k}.png')
        await shot(bgclip('c5'),OUT/'bg_clip.png')
        await shot('<div style="width:200px;height:200px;border-radius:50%;border:12px solid #FFD36E;background:rgba(255,211,110,.25)"></div>',OUT/'tap.png',True,{'x':0,'y':0,'width':200,'height':200})
        await shot(END,OUT/'end.png')
        await shot(f'<div style="width:300px;height:300px">{FLY}</div>',OUT/'fly.png',True,{'x':0,'y':0,'width':300,'height':300})
        # rounded-corner mask for the screen
        await shot('<div style="width:660px;height:1428px;background:#000"><div style="width:660px;height:1428px;border-radius:56px;background:#fff"></div></div>',OUT/'mask.png',False,{'x':0,'y':0,'width':660,'height':1428})
        await b.close()
asyncio.run(render())
X,Y=(1080-660)//2,384+16
clips=[]
for i,(a,e,sp,k) in enumerate(SEG):
    out=OUT/f'seg{i:02d}.mp4';clips.append(out)
    fc=(f"[0:v]trim={a}:{e},setpts=(PTS-STARTPTS)/{sp},fps=30,scale=660:1428:flags=lanczos,format=rgba[sv];"
        f"[3:v]format=gray,scale=660:1428[m];[sv][m]alphamerge[sr];"
        f"[1:v][sr]overlay={X}:{Y}[t];"
        f"[t][2:v]overlay=x=770+8*sin(t*2.1):y=50+12*sin(t*3.3):shortest=1,format=yuv420p[o]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-loop','1','-framerate','30','-i',str(OUT/f'bg_{k}.png'),
        '-loop','1','-framerate','30','-i',str(OUT/'fly.png'),'-loop','1','-i',str(OUT/'mask.png'),
        '-filter_complex',fc,'-map','[o]','-t',f'{(e-a)/sp:.3f}','-r','30','-c:v','libx264','-crf','18','-preset','veryfast',str(out)],check=True)
# tap ring where "Share timelapse video" is (box from events.json, 390px viewport -> 660px screen)
s=660/390;cx=X+(30+165)*s;cy=Y+(583.16+19)*s
i=len(SEG)-1;seg=OUT/f'seg{i:02d}.mp4';tmp=OUT/'segtap.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(seg),'-i',str(OUT/'tap.png'),'-filter_complex',f"[0:v][1:v]overlay={cx-100:.0f}:{cy-100:.0f}:enable='between(t,0.03,0.6)',format=yuv420p[o]",'-map','[o]','-c:v','libx264','-crf','18','-preset','veryfast',str(tmp)],check=True)
tmp.replace(seg)
out=OUT/'segclip.mp4';clips.append(out)
subprocess.run(['ffmpeg','-v','error','-y','-i',SHARE,'-loop','1','-framerate','30','-i',str(OUT/'bg_clip.png'),'-loop','1','-framerate','30','-i',str(OUT/'fly.png'),
  '-filter_complex',"[0:v]setpts=PTS/1.6,fps=30,scale=780:1387:flags=lanczos[v];[1:v][v]overlay=150:400[t];[t][2:v]overlay=x=770+8*sin(t*2.1):y=50+12*sin(t*3.3):shortest=1,format=yuv420p[o]",
  '-map','[o]','-t',f'{9.9/1.6:.2f}','-r','30','-c:v','libx264','-crf','18','-preset','veryfast',str(out)],check=True)
out=OUT/'segend.mp4';clips.append(out)
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-i',str(OUT/'end.png'),'-loop','1','-framerate','30','-i',str(OUT/'fly.png'),
  '-filter_complex','[0:v][1:v]overlay=x=700+10*sin(t*2.1):y=1380+16*sin(t*3.3),format=yuv420p[o]','-map','[o]','-t','2.6','-r','30',
  '-c:v','libx264','-crf','18','-preset','veryfast',str(out)],check=True)
(OUT/'list.txt').write_text(''.join(f"file '{c}'\n" for c in clips))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'list.txt'),'-f','lavfi','-t','40','-i','anullsrc=r=44100:cl=stereo',
  '-map','0:v','-map','1:a','-shortest','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(OUT/'fly-reel-share.mp4')],check=True)
print('done')
