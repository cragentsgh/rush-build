# Real-speed video of a simulated bot (camera follows the bot; the immune player ball rides along on top of it).
# Shows the bot ball in its real colour, hovering, passing only on matching colours, and crashing at its end point D.
# Usage: botvideo.py <seed> <D> <outdir> [seconds]
import sys, os, subprocess
from playwright.sync_api import sync_playwright
seed, D, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; secs = float(sys.argv[4]) if len(sys.argv) > 4 else 40
os.makedirs(out, exist_ok=True)
src = open('App/index.html').read()
def rep(a, b):
    global src; assert a in src, a; src = src.replace(a, b, 1)
rep("let dt = (now - last) / 1000;", "let dt = window.__dt || (now - last) / 1000;")
rep("  requestAnimationFrame(frame);", "  if (!window.__dt) requestAnimationFrame(frame);")
rep("if (!playerName) openSettings(true);", "")
rep("    const desired = ball.y - viewH * 0.52;", "    const desired = (bot && !window.__pcam ? bot.y : ball.y) - viewH * 0.52;")
rep("    if (desired < camTop) camTop", "    if (bot || desired < camTop) camTop")
rep("reset();\nrequestAnimationFrame", "window.__X={bot:()=>bot,setMode:(m,o)=>{mode=m;opp=o;reset();},start,frame,imm:()=>{safeT=1e9;if(bot){ball.y=bot.y;ball.vy=bot.vy}}};\nreset();\nrequestAnimationFrame")
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.set_content(src); pg.wait_for_timeout(300)
    pg.evaluate("([seed,D])=>{ window.__dt=1/60; __X.setMode({k:'challenge',seed}, {name:'Bot (D='+D+')',avatar:4,D,hes:0.3,step:24,score:0}); __X.start(); window.__f=0; }", [seed, D])
    shot = 0; deadF = None
    for f in range(int(secs * 60)):
        dead = pg.evaluate("(()=>{ __X.imm(); __f++; __X.frame(__f*1000/60); return __X.bot().dead })()")
        if f % 2 == 0: pg.screenshot(path=f'{out}/f{shot:05d}.png'); shot += 1
        if dead and deadF is None: deadF = f
        if deadF is not None and f > deadF + 60: break
    print('bot', pg.evaluate("(()=>{const b=__X.bot(); return {s:b.s, dead:b.dead, m:Math.round(-b.peak/20)}})()"), errs)
    br.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{out}/f%05d.png', '-vf', 'scale=390:-2',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', f'{out}.mp4'], check=True)
