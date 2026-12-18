# Double-cross fairness: for each ball colour, the shortest time from entering below the obstacle
# to clearing above it, over every entry moment in a full rotation. Free fall/tap transit is ~0.6s.
import sys
from playwright.sync_api import sync_playwright
CX=sys.argv[1] if len(sys.argv)>1 else None
src=open('App/index.html').read()
src=src.replace("reset();\nrequestAnimationFrame","window.__T={hits:o=>hits(o),ball,spawn:()=>{obstacles=[];pickups=[];spawned=SP;nextY=-250;spawn();return obstacles[0]},step,setSp:v=>SP=v};\nreset();\nrequestAnimationFrame",1)
src=src.replace("let state = 'menu';","let state = 'menu'; let SP=0;",1)
JS="""([type,cx,sp])=>{
 const T=window.__T;let o=null;
 for(let k=0;k<400;k++){T.setSp(sp);o=T.spawn();if(o.t===type)break;}
 if(cx){o.arms[0].cx=-cx;o.arms[1].cx=+cx;}
 o.w=Math.sign(o.w)*1.25;
 const H=o.h+30, yb=o.y+H, yt=o.y-H, G=3, N=Math.ceil((yb-yt)/G), M=90;
 const vyOf=m=>Math.min(900,-385+15*m);
 const per=Math.round(60*Math.PI/2/1.25); // quarter turn = pattern repeats for some colour
 const best=[1e9,1e9,1e9,1e9];
 // snapshot obstacle angle per frame by stepping the sim
 const F=per*4+400; const ang=[];
 for(let f=0;f<F;f++){ang.push(o.a);T.step(1/60);}
 for(let c=0;c<4;c++){
  T.ball.color=c;
  for(let f0=0;f0<per*4;f0+=3){
   let R=new Map(); for(let m=0;m<=20;m++)R.set(N*M+m,yb);
   let done=false;
   for(let f=f0;f<f0+360&&!done;f++){
     o.a=ang[f+1]; const nr=new Map();
     for(const [k,y] of R){const m=k%M;
       for(const m1 of [Math.min(M-1,m+1),0]){
         const y1=y+vyOf(m1)/60, i=Math.round((y1-yt)/G);
         if(i<0){done=true;best[c]=Math.min(best[c],(f-f0)/60);break;}
         if(i>N)continue; const key=i*M+m1; if(nr.has(key))continue;
         T.ball.y=y1; if(!T.hits(o))nr.set(key,y1);}
       if(done)break;}
     R=nr; if(!R.size)break;
   }
  }
 }
 return best.map(x=>+x.toFixed(2));
}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.add_init_script("window.requestAnimationFrame=()=>0")
    pg.set_content(src)
    for cx in ([None] if CX is None else [float(v) for v in CX.split(',')]):
        print('cx',cx or 62,'best crossing time per colour (s):',pg.evaluate(JS,['dcross',cx,40]), 'ring:' ,pg.evaluate(JS.replace("if(cx){o.arms[0].cx=-cx;o.arms[1].cx=+cx;}","").replace("o.w=Math.sign(o.w)*1.25;",""),['ring',0,40]))
