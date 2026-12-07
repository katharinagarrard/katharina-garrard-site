"""Build a 2-page press kit PDF per language from the /show/ translations.

Usage: python3 -I build.py SITE_DIR LANG [LANG ...]
"""
import asyncio, base64, html, json, subprocess, sys, io
from pathlib import Path
import qrcode
from playwright.async_api import async_playwright

SITE = Path(sys.argv[1]).resolve()
LANGS = sys.argv[2:]
FONTS = Path('/tmp/fonts/node_modules/@fontsource')
BASE = 'https://katharinagarrard.github.io/katharina-garrard-site'

EXTRA = {
 'stage': {"de":"Auf der Bühne mit","en":"On stage with","fr":"Sur scène avec","it":"Sul palco con","es":"En el escenario con","pt":"No palco com","nl":"Op het podium met","da":"På scenen med","sv":"På scenen med","no":"På scenen med","fi":"Samalla lavalla","pl":"Na scenie z","cs":"Na pódiu s","sk":"Na pódiu s","hu":"Színpadon velük","ro":"Pe scenă alături de","bg":"На сцената с","el":"Στη σκηνή με","hr":"Na pozornici s","sl":"Na odru z","lt":"Scenoje su","lv":"Uz skatuves kopā ar","et":"Laval koos","tr":"Sahneyi paylaştığı isimler","uk":"На сцені з","ar":"على المسرح مع"},
 'web': {"de":"Videos, Musik und alle Infos:","en":"Videos, music and more:","fr":"Vidéos, musique et plus :","it":"Video, musica e altro:","es":"Vídeos, música y más:","pt":"Vídeos, música e mais:","nl":"Video's, muziek en meer:","da":"Videoer, musik og mere:","sv":"Videor, musik och mer:","no":"Videoer, musikk og mer:","fi":"Videot, musiikki ja lisää:","pl":"Filmy, muzyka i więcej:","cs":"Videa, hudba a další:","sk":"Videá, hudba a viac:","hu":"Videók, zene és még több:","ro":"Videoclipuri, muzică și altele:","bg":"Видео, музика и още:","el":"Βίντεο, μουσική και άλλα:","hr":"Videozapisi, glazba i više:","sl":"Videi, glasba in več:","lt":"Vaizdo įrašai, muzika ir daugiau:","lv":"Video, mūzika un vairāk:","et":"Videod, muusika ja muu:","tr":"Videolar, müzik ve daha fazlası:","uk":"Відео, музика та більше:","ar":"فيديوهات وموسيقى والمزيد:"},
}
NAMES = ["Michael Bublé","Helene Fischer","Josh Groban","Roland Kaiser","Alex Christensen","Gregorian","Andrea Bocelli","Jennifer Lopez"]

def load_i18n():
    js = "const w={};const vm=require('vm');const fs=require('fs');" \
         "for(const f of ['i18n-1.js','i18n-2.js','i18n-3.js'])vm.runInNewContext(fs.readFileSync(process.argv[1]+'/show/'+f,'utf8'),{window:w});" \
         "process.stdout.write(JSON.stringify(w.KG_I18N))"
    return json.loads(subprocess.check_output(['node', '-e', js, str(SITE)]))

def img(name):
    return 'data:image/jpeg;base64,' + base64.b64encode((SITE/'assets'/name).read_bytes()).decode()

def qr(url):
    q = qrcode.QRCode(border=0, box_size=10); q.add_data(url); q.make(fit=True)
    b = io.BytesIO(); q.make_image(fill_color='#1d1a18', back_color='white').save(b, format='PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

def font_css():
    parts = []
    for fam, files in [('cormorant-garamond', ['400.css','500.css','400-italic.css']), ('jost', ['300.css','400.css','500.css']), ('noto-naskh-arabic', ['400.css','500.css'])]:
        for f in files:
            css = (FONTS/fam/f).read_text()
            css = css.replace('url(./files/', f'url(file://{FONTS/fam}/files/')
            parts.append(css)
    return '\n'.join(parts)

def fmt(n, lang):
    s = f"{n:,}"
    sep = {'en':',','en-US':',','ar':',','fr':' ','pl':' ','cs':' ','sk':' ','hu':' ','bg':' ','uk':' ','fi':' ','sv':' ','no':' ','lt':' ','lv':' ','et':' ','pt':'.'}.get(lang, '.')
    return s.replace(',', sep)

def page(t, lang):
    e = lambda k: html.escape(t[k])
    base = lang.split('-')[0]
    rtl = lang == 'ar'
    show = f"{BASE}/show/?lang={lang}"
    nums = [(100000,False,'n1'),(420000,True,'n2'),(145000,True,'n3'),(15000,False,'n4')]
    fmts = [('A','a','yt-O9Rb40JxEpk.jpg','center'),('B','b','show-white-violin.jpg','center 30%'),('C','c','yt-iKLfmef4Uq8.jpg','center'),('D','d','portrait-banner.jpg','30% center')]
    title = t['pdf'].replace(' (PDF)', '').replace('(PDF)', '').strip()
    return f"""<!DOCTYPE html><html lang="{'nb' if lang=='no' else lang}" dir="{'rtl' if rtl else 'ltr'}"><head><meta charset="utf-8">
<title>Katharina Garrard · Voice of Violin · {html.escape(title)}</title>
<style>{font_css()}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
:root{{--cream:#f6f1ea;--ink:#1d1a18;--soft:#6d625a;--rose:#c2185b;--line:rgba(29,26,24,.16);
--serif:"Cormorant Garamond","FreeSerif","Noto Naskh Arabic",Georgia,serif;--sans:"Jost","Inter","Noto Naskh Arabic","DejaVu Sans",sans-serif}}
html,body{{margin:0;background:var(--cream);color:var(--ink);font-family:var(--sans);font-weight:300;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pg{{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:var(--cream)}}
.pg:last-child{{page-break-after:auto}}
.eb{{font-size:7.6pt;letter-spacing:.3em;text-transform:uppercase;color:var(--soft);font-weight:400}}
[dir=rtl] .eb,[dir=rtl] .roles,[dir=rtl] .meta{{letter-spacing:0}}
.top{{display:grid;grid-template-columns:1fr 96mm;height:168mm}}
.top .tx{{padding:22mm 12mm 12mm 16mm;display:flex;flex-direction:column;justify-content:flex-end;position:relative}}
[dir=rtl] .top .tx{{padding:22mm 16mm 12mm 12mm}}
.glow{{position:absolute;width:150mm;height:150mm;border-radius:50%;background:radial-gradient(circle,#f3b3cf 0,transparent 62%);opacity:.55;top:-70mm;left:-60mm}}
.top h1{{font-family:"Cormorant Garamond",Georgia,serif;font-weight:400;font-size:58pt;line-height:.9;margin:6mm 0 4mm;position:relative}}
.top h1 em{{display:block;color:var(--rose)}}
.sub{{font-family:"Cormorant Garamond",Georgia,serif;font-style:italic;font-size:17pt;color:var(--soft);margin:0}}
.roles{{margin-top:6mm;font-size:8.6pt;letter-spacing:.26em;text-transform:uppercase}}
.brand{{position:absolute;top:12mm;font-family:"Cormorant Garamond",serif;font-size:12pt;letter-spacing:.08em}}
.top .ph{{position:relative}}
.top .ph img{{width:100%;height:100%;object-fit:cover;object-position:center 20%;display:block}}
.vv{{position:absolute;bottom:9mm;left:0;right:0;text-align:center;color:#fff;font-family:"Cormorant Garamond",serif;font-size:19pt;letter-spacing:.12em;text-transform:uppercase;text-shadow:0 1px 10px rgba(0,0,0,.45)}}
.vv small{{display:block;font-family:var(--sans);font-size:7.4pt;letter-spacing:.3em;margin-top:1mm}}
.st{{padding:11mm 16mm 0;font-family:var(--serif);font-size:16.5pt;line-height:1.3;max-width:180mm}}
.nums{{display:grid;grid-template-columns:repeat(4,1fr);gap:5mm;margin:9mm 16mm 0;border-top:1px solid var(--line);padding-top:5mm}}
.nums b{{display:block;font-family:"Cormorant Garamond",serif;font-weight:400;font-size:25pt;color:var(--rose);line-height:1;direction:ltr;unicode-bidi:isolate}}
[dir=rtl] .nums b{{text-align:right}}
.nums span{{display:block;font-size:8pt;line-height:1.35;color:var(--soft);margin-top:2mm}}
.qt{{position:absolute;bottom:13mm;left:16mm;right:16mm;font-family:var(--serif);font-style:italic;font-size:15pt;line-height:1.25;border-top:1px solid var(--line);padding-top:6mm}}
.qt cite{{display:block;font-style:normal;font-family:var(--sans);font-size:7.4pt;letter-spacing:.28em;text-transform:uppercase;color:var(--soft);margin-top:2.5mm}}
/* page 2 */
.p2h{{padding:12mm 16mm 0}}
.p2h h2{{font-family:var(--serif);font-weight:400;font-size:30pt;margin:1mm 0 0;line-height:1}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:4.5mm 7mm;padding:6mm 16mm 0}}
.f .im{{aspect-ratio:2.4/1;overflow:hidden;border-radius:1.5mm}}
.f .im img{{width:100%;height:100%;object-fit:cover;display:block}}
.f .k{{font-family:"Cormorant Garamond",serif;font-style:italic;color:var(--rose);font-size:12pt;margin-top:2.5mm}}
.f h3{{font-family:var(--serif);font-weight:500;font-size:13.5pt;line-height:1.12;margin:.5mm 0 1.5mm}}
.f p{{margin:0 0 1.5mm;font-size:8.6pt;line-height:1.42;color:#3b3430}}
.f .meta{{font-size:6.8pt;letter-spacing:.14em;text-transform:uppercase;color:var(--soft);line-height:1.45}}
.stage{{margin:5mm 16mm 0;padding:3.5mm 0;border-block:1px solid var(--line);font-family:var(--serif);font-size:11.5pt;line-height:1.4}}
.stage .eb{{display:block;margin-bottom:1mm;font-family:var(--sans)}}
.stage .ltr{{display:block}}
.stage i{{color:var(--rose);font-style:normal;font-size:7pt;margin:0 2mm;vertical-align:middle}}
.ct{{position:absolute;left:0;right:0;bottom:0;min-height:72mm;background:#1a1216;color:#f6f1ea;display:grid;grid-template-columns:1fr 46mm;gap:2mm 8mm;padding:8mm 16mm 4mm;align-content:start}}
.ct h2{{font-family:var(--serif);font-weight:400;font-size:24pt;margin:1mm 0 2mm;line-height:1}}
.ct p{{margin:0 0 1.6mm;font-size:8.4pt;line-height:1.45;color:#eadde3}}
.ct .eb{{color:#cbb7c0}}
.sig{{margin-top:3.5mm;font-size:8.6pt;line-height:1.5;color:#f2e8ec}}
.sig b{{font-family:"Cormorant Garamond",serif;font-weight:500;font-size:13pt}}
.sig a{{color:#fff;text-decoration:none}}
.ltr{{direction:ltr;unicode-bidi:isolate}}
.qr{{text-align:center;font-size:7pt;line-height:1.35;color:#cbb7c0}}
.qr img{{width:34mm;height:34mm;background:#fff;padding:2.5mm;border-radius:2mm;display:block;margin:0 auto 2mm}}
.qr a{{color:#fff;word-break:break-all;text-decoration:none}}
.foot{{grid-column:1/-1;font-size:6.4pt;color:#9f8f97}}
</style></head><body>
<section class="pg">
  <div class="top">
    <div class="tx"><div class="glow"></div>
      <div class="brand">O-Felix · Booking &amp; Management</div>
      <div class="eb" style="position:relative">{e('pres')}</div>
      <h1>Katharina<em>Garrard</em></h1>
      <p class="sub">Eine Stimme – viele Saiten</p>
      <div class="roles">{e('roles')}</div>
    </div>
    <div class="ph"><img src="{img('hero-color.jpg')}" alt=""><div class="vv">Voice of Violin<small>{e('ap')}</small></div></div>
  </div>
  <p class="st">{e('st')}</p>
  <div class="nums">{''.join(f'<div><b>{fmt(n,lang)}{"+" if p else ""}</b><span>{e(k)}</span></div>' for n,p,k in nums)}</div>
  <div class="qt">{e('qt')}<cite>Katharina Garrard</cite></div>
</section>
<section class="pg">
  <div class="p2h"><div class="eb">{e('fe')}</div><h2>{e('fh')}</h2></div>
  <div class="grid">{''.join(f'<div class="f"><div class="im"><img src="{img(im)}" style="object-position:{pos}" alt=""></div><div class="k">{L}</div><h3>{e(p+"1")}</h3><p>{e(p+"2")}</p><div class="meta">{e(p+"3")}</div></div>' for L,p,im,pos in fmts)}</div>
  <div class="stage"><span class="eb">{html.escape(EXTRA['stage'][base] if base in EXTRA['stage'] else EXTRA['stage']['en'])}</span><span class="ltr">{' <i>✦</i> '.join('<span style="white-space:nowrap">'+n+'</span>' for n in NAMES)}</span></div>
  <div class="ct">
    <div>
      <div class="eb">Booking</div>
      <h2>{e('bh')}</h2>
      <p>{e('p1')}</p><p>{e('p2')}</p>
      <div class="sig"><b>Osvaldo Felix</b><br>{e('agent')}<br>O-Felix Booking &amp; Management<br>
        <a class="ltr" href="mailto:o.felix@katharinagarrard.com">o.felix@katharinagarrard.com</a><br>
        {e('tel')} <a class="ltr" href="tel:+491723134200">+49 172 3134200</a></div>
    </div>
    <div class="qr"><img src="{qr(show)}" alt="">{html.escape(EXTRA['web'][base] if base in EXTRA['web'] else EXTRA['web']['en'])}<br><a class="ltr" href="{show}">katharinagarrard.github.io</a><br><br>{e('sh')}<br><a class="ltr" href="https://www.youtube.com/watch?v=ECin9c702a8">youtube.com/@katharinagarrard</a></div>
    <div class="foot">{e('photos')}</div>
  </div>
</section>
</body></html>"""

FILES = {}
async def main():
    T = load_i18n()
    out = SITE/'presskit'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for lang in LANGS:
            t = T[lang]
            h = Path(f'/home/claude/pk/{lang}.html'); h.write_text(page(t, lang), encoding='utf-8')
            pg = await b.new_page()
            await pg.goto(h.as_uri()); await pg.wait_for_timeout(400)
            await pg.evaluate('document.fonts.ready')
            name = f'Katharina-Garrard-Presskit-{lang.upper()}.pdf'
            await pg.pdf(path=str(out/name), format='A4', print_background=True, prefer_css_page_size=True)
            n = await pg.evaluate('document.querySelectorAll(".pg").length')
            # overflow check: page 2 content must end above contact band
            ov = await pg.evaluate('(()=>{const s=document.querySelector(".stage").getBoundingClientRect();const c=document.querySelector(".ct").getBoundingClientRect();const st=document.querySelector(".nums").getBoundingClientRect();const q=document.querySelector(".qt").getBoundingClientRect();return [Math.round(c.top-s.bottom),Math.round(q.top-st.bottom)]})()')
            FILES[lang] = name
            print(lang, name, 'gaps(px):', ov)
            await pg.close()
        await b.close()
asyncio.run(main())
