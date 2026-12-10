import sys,subprocess,os
sys.path.insert(0,'/home/claude/gente')
from people import *
LOGO='''<svg viewBox="0 0 100 100" width="120" height="120"><circle cx="50" cy="50" r="50" fill="#fff"/>
<g transform="rotate(-20 50 50)"><ellipse cx="50" cy="29" rx="12" ry="20" fill="#163a8f"/><ellipse cx="50" cy="71" rx="12" ry="20" fill="#163a8f"/>
<ellipse cx="29" cy="50" rx="20" ry="12" fill="#ec7a3c"/><ellipse cx="71" cy="50" rx="20" ry="12" fill="#ec7a3c"/></g><circle cx="50" cy="50" r="7" fill="#fff"/></svg>'''
CSS='''*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;font-family:Inter;background:#FFF7EA;color:#0c2361;position:relative}
.top{height:330px;background:#163a8f;padding:170px 70px 0;position:relative}
.top:after{content:'';position:absolute;left:0;right:0;bottom:-16px;height:16px;background:var(--ac)}
.brand{display:flex;align-items:center;gap:22px;color:#fff}
.b1{font-family:'Inter Display';font-weight:900;font-size:54px;line-height:1}.b2{font-family:'Inter Display';font-weight:900;font-size:54px;line-height:1.02;color:#F6C343}
.main{padding:50px 70px 0}
.eb{font-weight:800;font-size:44px;letter-spacing:4px;color:var(--ac)}
.h{font-family:'Inter Display';font-weight:900;font-size:124px;line-height:.98;letter-spacing:-3px;margin-top:10px}.h em{font-style:normal;color:var(--ac)}
.rows{margin-top:36px;display:flex;flex-direction:column;gap:20px}
.r{background:#fff;border-radius:36px;padding:18px 32px;display:flex;align-items:center;justify-content:space-between;box-shadow:0 7px 0 rgba(12,35,97,.12)}
.m{color:#fff;font-family:'Inter Display';font-weight:900;font-size:42px;border-radius:20px;padding:12px 24px}
.v{font-family:'Inter Display';font-weight:900;font-size:92px;letter-spacing:-2px}.v small{font-size:.5em}
.tam{font-size:36px;font-weight:700;margin-top:22px;white-space:nowrap}.tam b{font-weight:900}
.big{margin-top:44px;background:linear-gradient(160deg,var(--ac),var(--ac2));color:#fff;border-radius:46px;padding:44px 50px;text-align:center}
.big .k{font-weight:800;font-size:40px;letter-spacing:3px;color:#F6C343}
.big .val{white-space:nowrap;font-family:'Inter Display';font-weight:900;font-size:170px;line-height:1.02;letter-spacing:-5px}.big .val small{font-size:.42em;letter-spacing:-1px}
.big .x{font-size:44px;font-weight:700;margin-top:6px}
.pill{display:inline-block;margin-top:30px;background:#F6C343;color:#0c2361;border-radius:999px;padding:16px 34px;font-family:'Inter Display';font-weight:900;font-size:46px}
.card{position:absolute;left:70px;top:1320px;width:640px;background:var(--cc);color:#fff;border-radius:36px;padding:28px 36px}
.card .k{font-weight:800;font-size:36px;letter-spacing:2px;color:#F6C343}.card .x{font-family:'Inter Display';font-weight:900;font-size:76px;line-height:1.05}.card .s{font-size:36px;font-weight:700}
.cta{position:absolute;left:70px;right:70px;bottom:200px;background:#ec7a3c;color:#fff;border-radius:34px;text-align:center;font-family:'Inter Display';font-weight:900;font-size:66px;padding:30px 0;box-shadow:0 9px 0 rgba(12,35,97,.25)}
.ps{position:absolute;right:30px;bottom:330px;width:300px;height:325px}
.bub{position:absolute;right:20px;top:-70px;background:#fff;border:6px solid #0c2361;border-radius:30px;padding:10px 24px;font-family:'Inter Display';font-weight:900;font-size:44px;white-space:nowrap;box-shadow:0 6px 0 rgba(12,35,97,.18)}
.bub:after{content:'';position:absolute;left:50%;bottom:-26px;border-top:24px solid #0c2361;border-left:14px solid transparent;border-right:14px solid transparent}
.foot{position:absolute;left:0;right:0;bottom:120px;text-align:center;font-weight:800;font-size:38px}
'''
def story(name,ac,ac2,body,person,extra=''):
    html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>:root{{--ac:{ac};--ac2:{ac2};--cc:#2b56c6}}{CSS}</style></head><body>
<div class="top"><div class="brand">{LOGO}<div><div class="b1">LOTÉRICA</div><div class="b2">DA AVENIDA</div></div></div></div>
<div class="main">{body}</div>{extra}
<div class="ps"><div class="bub">Boa sorte!</div><svg viewBox="0 0 240 260" width="300" height="325">{person}</svg></div>
<div class="cta">Jogue aqui até 17h30!</div><div class="foot">Av. 6 de Agosto, 14 · Pirassununga/SP</div></body></html>'''
    open(name+'.html','w').write(html)
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1','--window-size=1080,1920','--screenshot='+os.path.abspath(name+'.png'),'file://'+os.path.abspath(name+'.html')],capture_output=True,timeout=60)
