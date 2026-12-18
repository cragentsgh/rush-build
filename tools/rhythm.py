# Human-like check: the ball taps at a steady rhythm (period P) starting at a chosen moment.
# Reports, per obstacle, the share of start moments that get through (higher = fairer). Real game step().
import sys
from playwright.sync_api import sync_playwright
src=open('App/index.html').read()
src=src.replace("reset();\nrequestAnimationFrame","window.__T={hits:o=>hits(o),ball,spawn:()=>{obstacles=[];pickups=[];spawned=SP;nextY=-250;spawn();return obstacles[0]},step,setSp:v=>SP=v};\nreset();\nrequestAnimationFrame",1)
src=src.replace("let state = 'menu';","let state = 'menu'; let SP=0;",1)
JS="""([type,cx,sp])=>{
 const T=window.__T;let o=null;
 for(let k=0;k<400;k++){T.setSp(sp);o=T.spawn();if(o.t===type)break;}
 if(o.t!==type)return null;
 if(cx&&o.arms){o.arms[0].cx=-cx;if(o.arms[1])o.arms[1].cx=+cx;} if(o.arms)o.w=Math.sign(o.w)*1.25;
 const F=1200, ang=[], gx=[]; for(let f=0;f<F;f++){ang.push(o.a);gx.push(o.cx);T.step(1/60);}
 const yb=o.y+o.h+40, yt=o.y-o.h-40; let ok=0,tot=0;
 for(const P of [15,18,21,24])for(let c=0;c<4;c++){T.ball.color=c;
  for(let f0=0;f0<600;f0+=2){tot++; let y=yb,vy=-400,dead=false;
   for(let f=f0,k=0;f<F;f++,k++){ if(k%P===0)vy=-400; vy=Math.min(900,vy+15); y+=vy/60;
     o.a=ang[f]; if(o.zx)o.cx=gx[f]; T.ball.y=y; if(T.hits(o)){dead=true;break;} if(y<yt)break;}
   if(!dead)ok++;}}
 return +(100*ok/tot).toFixed(1);
}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    pg.set_content(src)
    for t,cx in [('cross',80),('cross',96),('dcross',96)]:
        print(t,cx,[pg.evaluate(JS,[t,cx,40]) for _ in range(4)])
