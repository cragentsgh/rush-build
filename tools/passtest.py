# Passability check: for every obstacle type and ball color, is there a path (ball may move up to 400px/s up, 180px/s... see below) from below to above?
import re,sys
from playwright.sync_api import sync_playwright
src=open('App/index.html').read()
src=src.replace("reset();\nrequestAnimationFrame","window.__T={hits:o=>hits(o),ball,spawn:()=>{obstacles=[];pickups=[];spawned=SP;nextY=-250;spawn();return obstacles[0]},step,setSp:v=>SP=v,setTime:v=>{time=v}};\nreset();\nrequestAnimationFrame",1)
src=src.replace("let state = 'menu';","let state = 'menu'; let SP=0;",1)
JS="""([type,seed])=>{
 const T=window.__T;let o=null;
 for(let k=0;k<400;k++){T.setSp(40);o=T.spawn();if(o.t===type)break;}
 if(o.t!==type)return 'nospawn';
 const H=o.h+30, yb=o.y+H+20, yt=o.y-H-20, G=4, N=Math.ceil((yb-yt)/G);
 const M=90; // m = frames since last tap: vy = -385 + 15 m (capped at 900)
 const vyOf=m=>Math.min(900,-385+15*m);
 const ok=[false,false,false,false];
 let reach=[0,1,2,3].map(()=>new Float32Array((N+1)*M).fill(NaN));
 for(let f=0;f<1000;f++){
  T.step(1/60);
  for(let c=0;c<4;c++){
   T.ball.color=c;const R=reach[c],nr=new Float32Array((N+1)*M).fill(NaN);
   const put=(y,m)=>{
     const i=Math.round((y-yt)/G); if(i<0){ok[c]=true;return;} if(i>N)return;
     m=Math.min(m,M-1); if(!isNaN(nr[i*M+m]))return;
     T.ball.y=y;if(!T.hits(o))nr[i*M+m]=y;};
   for(let m=0;m<=25;m++)put(yb,m);
   for(let k=0;k<R.length;k++){ const y=R[k]; if(isNaN(y))continue; const m=k%M;
     const m1=Math.min(M-1,m+1); put(y+vyOf(m1)/60,m1);
     put(y+vyOf(0)/60,0);
   }
   reach[c]=nr;
  }
 }
 return ok;
}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    pg.set_content(src)
    bad=0
    for t in ['ring','dring','bar','dbar','cross','dcross','zring','tring','sq','shutter']:
        fails=0;tot=0
        for seed in range(12):
            r=pg.evaluate(JS,[t,seed])
            if r=='nospawn':print(t,'NOSPAWN');break
            tot+=4;fails+=r.count(False)
            if False in r:print('  fail',t,r)
        print(t,'fails',fails,'/',tot);bad+=fails
    print('TOTAL BAD',bad)
