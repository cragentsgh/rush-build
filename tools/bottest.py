# Bot check: challenge runs where the simulated bot plays alone (player made immune and left on the floor).
# Prints, per seed and skill, how many stars the bot reached against its planned end point D, its time and distance.
# With D=999 it shows how far the look-ahead bot gets on its own (a death there is an unplanned crash).
# Usage: bottest.py [D] [seconds]
import sys
from playwright.sync_api import sync_playwright
D = int(sys.argv[1]) if len(sys.argv) > 1 else 999
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 150
src = open('App/index.html').read()
def rep(a, b):
    global src; assert a in src, a; src = src.replace(a, b, 1)
rep("let dt = (now - last) / 1000;", "let dt = window.__dt || (now - last) / 1000;")
rep("  requestAnimationFrame(frame);", "  if (!window.__dt) requestAnimationFrame(frame);")
rep("if (!playerName) openSettings(true);", "")
rep("reset();\nrequestAnimationFrame", "window.__X={bot:()=>bot,setMode:(m,o)=>{mode=m;opp=o;reset();},start,frame,st:()=>state,imm:()=>{safeT=1e9},runT:()=>runT,stars:()=>starYs.length};\nreset();\nrequestAnimationFrame")
RUN = """([seed,D,hes,nt,secs])=>{ window.__dt=1/60; const X=__X;
  X.setMode({k:"challenge",seed}, {name:"T",avatar:0,D,hes,step:nt,score:0}); X.start(); X.imm();
  let f=0; const N=secs*60; let t0=performance.now();
  while(f<N){ X.imm(); f++; X.frame(f*1000/60); const b=X.bot(); if(b.dead) break; }
  const b=X.bot(); return {s:b.s, dead:b.dead, t:+X.runT().toFixed(1), m:Math.round(-b.peak/20), k:b.k, ms:Math.round(performance.now()-t0), perFrame:+((performance.now()-t0)/f).toFixed(2)}; }"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.set_content(src); pg.wait_for_timeout(300)
    for seed in [7001, 7002, 7003, 123, 4567]:
        for hes, nt in [(0.12, 16), (1.0, 40)]:
            r = pg.evaluate(RUN, [seed, D, hes, nt, secs])
            print('seed', seed, 'hes', hes, 'nt', nt, 'D', D, '->', r, flush=True)
    print('errors', errs); br.close()
