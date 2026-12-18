# Real-speed double-cross run (every obstacle forced to a double cross, difficulty n=60, full 1.25 rad/s spin).
# The game is driven frame by frame at exactly 60 fps game time with the real frame()/step(), and screenshots are
# taken every 2nd frame, so the video plays at true speed. The bot hovers below each cross and goes as soon as an
# exact search says a tap sequence gets through; it logs how long it had to hover (s) before each cross.
# Usage: realplay.py <cx> <outdir> [seconds]   (cx 62 = old spacing, 96 = new)
import sys, os, subprocess
from playwright.sync_api import sync_playwright
cx, out = sys.argv[1], sys.argv[2]; secs = float(sys.argv[3]) if len(sys.argv) > 3 else 40
os.makedirs(out, exist_ok=True)
src = open('App/index.html').read()
def rep(a, b):
    global src; assert a in src, a; src = src.replace(a, b, 1)
rep("let t = pool[sri(pool.length)];", "let t = window.__force || pool[sri(pool.length)];")
rep("if (n === n0) t = 'ring';", "if (n === n0) t = 'ring'; if (window.__force) t = window.__force;")
rep("{ cx: -96, m: false }, { cx: 96, m: true }", "{ cx: -%s, m: false }, { cx: %s, m: true }" % (cx, cx))
rep("let dt = (now - last) / 1000;", "let dt = window.__dt || (now - last) / 1000;")
rep("  requestAnimationFrame(frame);", "  if (!window.__dt) requestAnimationFrame(frame);")
rep("if (!playerName) openSettings(true);", "")
rep("reset();\nrequestAnimationFrame", "window.__X={ball,obs:()=>obstacles,pk:()=>pickups,hits,jump,st:()=>state,sc:()=>score,reset,start,frame,setMode:m=>{mode=m}};\nreset();\nrequestAnimationFrame")
BOT = r"""
window.__force='dcross'; window.__dt=1/60;
const X=__X; X.setMode({k:'endless', n0:60}); X.reset(); X.start(); X.jump();
let m=0, fno=0, waitStart=0, lastO=null; const waits=[];
const G=900,J=-400;
function nextObs(){ const b=X.ball; return X.obs().filter(o=>o.y-o.h-20<b.y).sort((a,c)=>c.y-a.y)[0]; }
function plan(o){ // BFS over (y, frames since tap); returns first action (1 tap, 0 wait) of a path that clears o, or -1
  const b=X.ball, c=b.color, top=o.y-o.h-25, a0=o.a, y0=b.y, score0=X.sc();
  const star=X.pk().find(p=>p.k==='star'&&p.alive&&Math.abs(p.y-o.y)<5);
  const vyOf=[]; // vy at frame start after k frames since tap, computed with real substeps
  let layer=new Map(); const save=b.y;
  for(const act of [1,0]) layer.set(Math.round(y0)*200+(act?0:Math.min(m,199)), {y:y0, mm:act?0:m, vy:act?J:b.vy, first:act});
  let a=a0, res=-1;
  for(let f=0; f<150 && layer.size && res<0; f++){
    const nl=new Map();
    for(const s of layer.values()){
      for(const act of (f===0?[s.first]:[1,0])){
        let vy=act?J:s.vy, y=s.y, aa=a, ok=true, got=star&&star.alive;
        const sc=score0+((star&&s.y<o.y+24)?1:0), ts=1+Math.min(0.22,sc*0.006), n=Math.ceil(ts/60*240), h=ts/60/n;
        for(let i=0;i<n;i++){ aa+=o.w*h; vy=Math.min(900,vy+G*h); y+=vy*h; o.a=aa; b.y=y; if(X.hits(o)){ok=false;break;} }
        if(!ok) continue;
        if(y<top){res=s.first;break;}
        if(y>y0+60) continue;
        const mm=act?0:Math.min(s.mm+1,199), key=Math.round(y)*200+mm;
        if(!nl.has(key)) nl.set(key,{y,mm,vy,first:s.first,aEnd:aa});
      }
      if(res>=0)break;
    }
    // angle advance per frame is the same for every state with the same ts; take it from any survivor
    const any=nl.values().next().value; if(any) a=any.aEnd; layer=nl;
  }
  o.a=a0; b.y=save; return res;
}
window.__tick=()=>{
  if(X.st()!=='play') return 'dead';
  const b=X.ball, o=nextObs(); let tap=false;
  if(o){
    if(o!==lastO){ lastO=o; waitStart=-1; }
    const hoverY=o.y+o.h+105;
    if(b.y<hoverY+5){ if(waitStart<0) waitStart=fno; const r=plan(o); if(r===1) tap=true;
      else if(r<0 && b.vy>0 && b.y>hoverY-60) tap=true; // nothing gets through yet: keep hovering
      if(r>=0 && !o.__go){ o.__go=1; waits.push(+((fno-waitStart)/60).toFixed(2)); } }
    else if(b.vy>0) tap=true;
  }
  if(tap){ X.jump(); m=0; } else m++;
  fno++; X.frame(fno*1000/60); return 'ok';
};
window.__waits=waits;
"""
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.set_content(src); pg.wait_for_timeout(300); pg.evaluate(BOT)
    frames = int(secs * 60); shot = 0; status = 'ok'
    for f in range(frames):
        status = pg.evaluate("__tick()")
        if f % 2 == 0: pg.screenshot(path=f'{out}/f{shot:05d}.png'); shot += 1
        if status != 'ok': print(pg.evaluate("[__X.ball.y,__X.ball.vy,__X.ball.color,__X.obs().map(o=>[o.t,o.y|0,o.h]).slice(0,3)]")); break
    print('cx', cx, 'end', status, 'frame', f, 'crosses passed', pg.evaluate("__X.sc()"),
          'hover before each cross (s):', pg.evaluate("__waits"), errs)
    br.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{out}/f%05d.png', '-vf', 'scale=390:-2',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', f'{out}.mp4'], check=True)
