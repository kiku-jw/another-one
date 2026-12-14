import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame, delayRender, continueRender, cancelRender} from 'remotion';

const fontReady = delayRender('Local Cyrillic fonts');
Promise.all([['Nunito', 'Nunito.ttf', '200 1000'],['Caveat','Caveat.ttf','400 700']].map(
 async ([name,path,weight]) => {
   const f = await new FontFace(name,'url('+staticFile(path)+')',{weight}).load();
   document.fonts.add(f);
 })).then(()=>continueRender(fontReady)).catch(cancelRender);

const bound = (u:number) => Math.max(0,Math.min(1,u));
export function smooth(i:number,a:number,b:number) {
 const t = bound((i-a)/(b-a));return t*t*(3-2*t);
}
// A seeded, frame-stable pigment field. No image/video is sampled from the reference films.
function grain(x:number,y:number) {
 let n = Math.imul(x,58926319)^Math.imul(y,19349663);
 n = Math.imul(n^(n>>>16),0x7feb352d);
 n = Math.imul(n^(n>>>15),0x846ca68b);
 return ((n^(n>>>16))>>>0)/2147483648-1;
}
function noise(x:number,y:number) {
 const X = Math.floor(x), Y = Math.floor(y);
 const a=smooth(x-X,0,1), b=smooth(y-Y,0,1);
 return ((1-a)*grain(X,Y) + a*grain(X+1,Y))*(1-b) + ((1-a)*grain(X,Y+1)+a*grain(X+1,Y+1))*b;
}
type Paper={pigment:Uint8ClampedArray, fray:Float32Array, edge:Float32Array};
let CACHE:Paper|null=null;
const W=930,H=1080;
function pigment():Paper {
 if(CACHE) return CACHE;
 const ink=new Uint8ClampedArray(W*H*4),fray=new Float32Array(W*H),edge=new Float32Array(H);
 for(let y=0;y<H;y++) {
   edge[y]=812+16*Math.sin(y*.0084)-.030*(y-540)+14*noise(y*.023,64)+5.8*noise(y*.19,13);
   for(let x=0;x<W;x++) {
     const i=y*W+x;
     const dust = grain(x,y), fiber = noise(x*.24, y*.4);
     const cloud = noise(x/179,y/189), micro=noise(x*.037, y*.051);
     const brush = noise(x*.003,y*.028), dots=noise(x*.158,y*.088);
     const v = 9.2*cloud + 2.55*micro+2.65*brush +.87*fiber +1.95*dust+1.5*dots;
     fray[i]= 9*micro + 2.8*fiber + 2.55*dust + 4.8*dots + 9*noise(x*.0097,y*1.77);
     const depth = Math.cos(y/480-.12)*.56+.39*x/W;
     const rim = Math.exp(-Math.pow((x-edge[y]+fray[i]+8)/13,2));
     ink[i*4] = 14 + .5*v + depth*1.74;
     ink[i*4+1]= 76 + v + depth*22 + rim*19;
     ink[i*4+2]= 102 + v*.87 +depth*24 + rim*23;
     ink[i*4+3]= 252 + dust*2;
   }
 }
 CACHE={pigment:ink,fray,edge};
 return CACHE;
}
export const Wash:React.FC<{progress:number}> = ({progress})=>{
 const c = useRef<HTMLCanvasElement>(null);
 useLayoutEffect(()=>{
  const ctx=c.current!.getContext('2d')!;
  ctx.clearRect(0,0,W,H);
  if(progress<=0)return;
  const p=pigment(),d=ctx.createImageData(W,H); d.data.set(p.pigment);
  for (let y=0;y<H;y++) {
    const front=(p.edge[y]+85)*(progress-1)+p.edge[y]+Math.sin(y/78)*21*(1-progress);
    for(let x=Math.max(0,Math.floor(front-90));x<W;x++) {
      const i=y*W+x,u=front-x-p.fray[i];
      const ink=smooth(u,-6,12), wash=smooth(u,-33,15);
      d.data[i*4+3]=Math.round(.99*255*(.8*ink+.2*wash));
    }
  }
  ctx.putImageData(d,0,0);
 },[progress]);
 return <canvas ref={c} width={W} height={H} style={{position:'absolute',top:0,left:0}}/>;
};
export const Verse: React.FC<{lines?: string[]}> = ({lines = []}) => {
 if (!Array.isArray(lines) || lines.length > 4 || lines.some(l => typeof l !== 'string')) {
  throw new Error('The end card accepts up to four lines of text.');
 }
 const f=useCurrentFrame();
 const show=smooth(f,9,40);
 const ref=smooth(f,36,48);
 return <AbsoluteFill style={{color:'#fff8e7'}}>
  <Wash progress={show}/>
  <div style={{position:'absolute',left:92,top:lines.length ? 290 : 412,width:688,fontFamily:'Nunito',fontSize:69,lineHeight:'83px',fontWeight:735}}>
   {lines.map((l,j)=>{
     const z = smooth(f,28+j,39+j);
     return <div key={l} style={{whiteSpace:'nowrap',marginLeft:j===0?-26:0,opacity:z,transform:'translateY('+(1-z)*12+'px)'}}>{l}</div>
   })}
   <div style={{opacity:ref,marginTop:38,fontSize:lines.length ? 63 : 86,fontWeight:640,color:'#ffdb86',fontFamily:'Caveat',transform:'translateY('+(1-ref)*6+'px)'}}>Эфесянам 4:32</div>
  </div>
 </AbsoluteFill>
};
