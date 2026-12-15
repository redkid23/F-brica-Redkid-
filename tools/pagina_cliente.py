# Página de presentación para un taller (para mandar por correo como enlace): video de muestra + carta + propuesta.
#   python3 tools/pagina_cliente.py datos.json video.mp4 carpeta_salida
# datos.json (en out/, fuera de git): empresa, gancho, remitente, telefono, valida_hasta
# Diseño: 60 grafito · 30 azul acero · 10 naranja (regla 60-30-10). Sin barras laterales, íconos dibujados, sombras suaves.
import sys, os, json, shutil, html
C = json.load(open(sys.argv[1])); VID, OUT = sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True); shutil.copy(VID, os.path.join(OUT, 'sample.mp4'))
e = lambda s: html.escape(str(s))
EMP = e(C['empresa'])
CHK = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4.5 12.5l5 5L19.5 7" fill="none" stroke="#ff7a1a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
li = lambda xs: ''.join(f'<li>{CHK}<span>{x}</span></li>' for x in xs)
planes = [('Basic', '$450', '4 reels per month'), ('Growth', '$750', '8 reels + 1 long video about your company or a service'),
          ('Complete', '$1,100', '12 reels + 1 long video + English and Spanish versions + 1 new 3D animation every 3 months')]
pagina = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sample video for {EMP}</title>
<meta name="claude:search" content="A one-page video proposal from a small video studio to a hydraulic repair shop. It shows a vertical 3D sample video of a cylinder repair, a short cover letter, a starter offer and monthly plans. Dark graphite page with orange accents, like a studio pitch sheet.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#12161b;--pan:#1b2128;--ink:#f2f2ee;--mut:#a9b7c4;--azul:#4b6a84;--nar:#ff7a1a}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}}
.w{{max-width:1120px;margin:0 auto;padding:0 20px}}
header{{padding:22px 0;border-bottom:1px solid #2a323b}}
.logo{{font-family:Anton,Impact,sans-serif;font-size:26px;letter-spacing:.01em}}.logo b{{color:var(--nar);font-weight:400}}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:48px;align-items:center;padding:44px 0 52px}}
video{{width:100%;max-width:400px;aspect-ratio:9/16;border-radius:18px;background:#000;box-shadow:0 24px 60px rgba(0,0,0,.5);display:block;margin:0 auto}}
h1{{font-family:Anton,Impact,sans-serif;font-weight:400;font-size:clamp(34px,5vw,52px);line-height:1.05;margin:0 0 16px}}
h2{{font-family:Anton,Impact,sans-serif;font-weight:400;font-size:28px;line-height:1.1;margin:0 0 14px}}
p{{margin:0 0 14px;max-width:62ch}}.mut{{color:var(--mut)}}
ul{{list-style:none;padding:0;margin:0 0 14px}}li{{display:flex;gap:10px;margin:7px 0}}li svg{{flex:none;margin-top:4px}}
section{{padding:52px 0;border-top:1px solid #2a323b}}
.offer{{display:grid;grid-template-columns:minmax(0,260px) minmax(0,1fr);gap:36px;background:var(--pan);border-radius:18px;padding:32px;box-shadow:0 14px 40px rgba(0,0,0,.35)}}
.price{{font-family:Anton,Impact,sans-serif;font-size:76px;line-height:1;color:var(--nar)}}.price small{{display:block;font:14px/1.5 Inter,sans-serif;color:var(--mut);margin-top:10px}}
.bonus{{border:1.5px solid rgba(255,122,26,.65);border-radius:12px;padding:12px 16px;margin-top:8px}}
.plans{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:8px}}
.plan{{background:var(--pan);border-radius:14px;padding:22px}}.plan b{{display:block;font-size:18px}}.plan .p{{font-family:Anton,Impact,sans-serif;font-size:38px;color:#9fc0dc;margin:4px 0 8px}}
.two{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:40px}}
ol{{margin:0;padding-left:22px}}ol li{{display:list-item;margin:6px 0}}
.cta{{background:var(--azul);border-radius:18px;padding:32px;display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;align-items:center}}
.cta .tel{{font-family:Anton,Impact,sans-serif;font-size:34px}}
.btn{{background:var(--nar);color:#1a0d03;font-weight:800;border-radius:999px;padding:14px 28px;text-decoration:none;white-space:nowrap}}
footer{{padding:28px 0 40px;color:var(--mut);font-size:14px}}
@media(max-width:760px){{.hero,.offer,.two,.plans{{grid-template-columns:minmax(0,1fr)}}.hero{{gap:28px}}.price{{font-size:60px}}}}
</style></head><body>
<header><div class="w logo">REDKID <b>MEDIA</b></div></header>
<main class="w">
<div class="hero">
  <video src="sample.mp4" controls playsinline preload="metadata" aria-label="Sample repair process video for {EMP}"></video>
  <div>
    <h1>A free sample video made for {EMP}</h1>
    <p class="mut">Dear {EMP} team,</p>
    <p>My name is {e(C['remitente'])}. I create short videos and 3D animations for hydraulic and equipment repair shops in South Florida. {e(C['gancho'])}</p>
    <p>Most customers look a shop up online before they call. A clear video of how you repair a cylinder shows your quality and builds trust before the first phone call. This sample walks through the whole process, ending with your name and phone number:</p>
    <ul>{li(['Disassembly, inspection and honing of the barrel','Rod polishing and re-chroming, new seals in the exact size','Reassembly and pressure test with zero leaks'])}</ul>
    <p class="mut">This is a preview with a watermark. The full-quality version is delivered when we work together.</p>
  </div>
</div>
<section>
  <div class="offer">
    <div class="price">$350<small>first month · regular price <s>$500</s><br>no long-term contract</small></div>
    <div><h2>Starter offer</h2>
      <ul>{li(['4 short reels of 15 to 30 seconds: before and after, repair process and maintenance tips.','Full editing, your brand on every video, delivered ready to post.','Up to 2 rounds of changes per video.'])}</ul>
      <div class="bonus"><b>Bonus:</b> this 3D repair video in full quality, with your logo and contact info ($500 value), if you confirm by {e(C['valida_hasta'])}.</div></div>
  </div>
</section>
<section>
  <h2>Monthly plans after the first month</h2>
  <div class="plans">{''.join(f'<div class="plan"><b>{n}</b><div class="p">{p}</div><span class="mut">{d}</span></div>' for n,p,d in planes)}</div>
  <p class="mut" style="margin-top:16px">Optional extras: on-site filming visit at your shop $120 · additional 3D animation $500 · Spanish version of a video $40.</p>
</section>
<section class="two">
  <div><h2>How we work</h2><ol>
    <li>Your shop records short clips on a phone: the cylinder when it arrives, the process and the result.</li>
    <li>You send them by WhatsApp or a shared folder.</li>
    <li>We edit: cuts, captions, music, logo and formats.</li>
    <li>We deliver in 3 to 5 business days, ready to post.</li></ol></div>
  <div><h2>Terms</h2><ul>{li(['50% at the start of the month and 50% on delivery. Cancel with 15 days’ notice.','The videos belong to your company and you can use them anywhere.','Your footage stays private. It is only shown in a portfolio with your written permission.','Does not include posting to your accounts or the cost of paid ads.'])}</ul></div>
</section>
<section>
  <div class="cta"><div><div class="mut" style="color:#dfe8f0">Let’s talk for 10 minutes, by phone or at your shop</div><div class="tel">{e(C['telefono'])}</div><div>{e(C['remitente'])} · RedKid Media</div></div>
  <a class="btn" href="tel:{e(C['telefono']).replace(' ','').replace('(','').replace(')','').replace('-','')}">Call now</a></div>
</section>
</main>
<footer class="w">RedKid Media · Videos and 3D animation for repair shops</footer>
</body></html>'''
open(os.path.join(OUT, 'index.html'), 'w').write(pagina); print('listo', OUT)
