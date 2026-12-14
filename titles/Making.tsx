import React, {useLayoutEffect, useRef} from 'react';
import {AbsoluteFill,useCurrentFrame} from 'remotion';
import {smooth,Wash} from './Verse';
import wave from './wave.json';
import curves from './strokes.json';

const ink='#103441', cream='#fffaf0', honey='#ffda82', sea='#82e5d8';
const shade=(y:number)=>'linear-gradient(0deg,rgba(7,30,42,.93) 0%,rgba(7,30,42,.80) '+y*.29+'px,rgba(7,30,42,.40) '+y*.64+'px,rgba(7,30,42,0) '+y+'px)';
const soft='0 2px 20px rgba(9,27,37,.27)';
const Study:React.FC<{f:number}>=({f})=>{
 const reveal=smooth(f,16,79), opacity=smooth(f,0,7)*(1-smooth(f,86,94));
 const q='translateY('+(1-opacity)*12+'px)';
 return <>
  <AbsoluteFill style={{background:shade(313),opacity}}/>
  <div style={{position:'absolute',width:4,height:'100%',background:cream,opacity:.96*smooth(f,13,20)*(1-smooth(f,73,80)),
   left:Math.round(1920*reveal)-2,boxShadow:'0px 0px 12px rgba(27,29,49,.22)'}}/>
  <div style={{position:'absolute',bottom:44,left:90,font:'700 101px/1 Caveat',transform:q,opacity,textShadow:soft}}>Как ожила открытка</div>
  <div style={{position:'absolute',bottom:60,right:91,fontSize:49,fontWeight:790,color:honey,opacity:opacity*(1-smooth(f,38,48)),transform:q}}>Объёмная модель</div>
  <div style={{position:'absolute',bottom:60,right:91,fontSize:49,fontWeight:790,color:honey,opacity:opacity*smooth(f,48,58),transform:q}}>Свет и цвет</div>
 </>;
};
const Expression:React.FC<{f:number}>=({f})=>{
 // Look towards the blot, tip of the head, then a smile. Same keys as acting.py.
 const o=smooth(f,0,6)*(1-smooth(f,87,96));
 const a=smooth(f,5,13),b=smooth(f,16,27),c=smooth(f,54,65);
 return <>
  <AbsoluteFill style={{background:shade(231),opacity:o}}/>
  <div style={{position:'absolute',bottom:41,left:0,width:1920,opacity:o,display:'flex',gap:46,justifyContent:'center',alignItems:'center',
    textShadow:soft,fontSize:56,lineHeight:1.25,fontWeight:770}}>
   {[a,b,c].map((v,i)=><React.Fragment key={i}>
     {i>0?<div style={{width:91,height:4,background:'rgba(255,255,255,.36)',borderRadius:4}}><div style={{height:4,background:honey,width:v*91}}/></div>:null}
     <div style={{opacity:.66+.34*v,color:v<.4?cream:honey,transform:'translateY('+(1-v)*3+'px)'}}>{['Взгляд','Наклон головы','Улыбка'][i]}</div>
    </React.Fragment>)}
  </div>
 </>;
};

const Tracks:React.FC<{f:number}>=({f})=>{
 const el=useRef<HTMLCanvasElement>(null);
 const x=291,w=1529;
 const opacity=smooth(f,0,6)*(1-smooth(f,95,103));
 useLayoutEffect(()=>{
  const ctx=el.current!.getContext('2d')!;ctx.clearRect(0,0,1920,1080);
  const head=x+w*f/104;
  ctx.lineCap='round';
  [wave.fx,wave.voice].forEach((peaks,k)=>{
   const y=[882,978][k];
   ctx.fillStyle='rgba(255,255,255,.22)';ctx.fillRect(x,y-1,w,2);
   peaks.forEach((ampl,i)=>{
    const col=x+i*w/peaks.length;
    const dy=(k?45:49)*ampl;
    if(dy<.47)return;
    ctx.strokeStyle=col<=head?(k?honey:sea):'rgba(253,252,247,.52)';
    ctx.lineWidth=3.75;ctx.beginPath();ctx.moveTo(col,y-dy);ctx.lineTo(col,y+dy);ctx.stroke();
   });
  });
  ctx.fillStyle=cream;ctx.fillRect(head-1.55,822,3.1,211);
  ctx.beginPath();ctx.arc(head,817,6.8,0,Math.PI*2);ctx.fill();
 },[f]);
 return <AbsoluteFill style={{opacity}}>
  <AbsoluteFill style={{background:shade(382)}}/>
  <canvas ref={el} width={1920} height={1080} style={{position:'absolute',left:0,top:0}}/>
  {['Шумы','Голоса'].map((s,i)=><div key={i} style={{position:'absolute',left:92,top:[882,978][i]-30,fontWeight:790,fontSize:43,lineHeight:'60px',color:i?honey:sea}}>{s}</div>)}
 </AbsoluteFill>
};
type Mark={coords:number[][],mark:string,progress:number};
const Steps:React.FC<{f:number}>=({f})=>{
 const el=useRef<HTMLCanvasElement>(null);
 const marks:Mark[]=(curves as Record<string,Mark[]>)[String(f+446)];
 useLayoutEffect(()=>{
  const ctx=el.current!.getContext('2d')!;
  ctx.clearRect(0,0,1920,1080);
  for (const {coords,mark,progress} of marks){
   const eye=mark==='eye',j=Math.min(40,Math.ceil(progress*40));
   if (j>38)continue;
   ctx.save();
   ctx.globalAlpha=Math.min(.99,smooth(f,0,5))*(1-smooth(progress,.73,.991));
   ctx.lineCap='round';ctx.lineJoin='round';
   function path(size:number,color:string){
    ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=size;
    if(eye){
     ctx.setLineDash([6,10]);ctx.arc(coords[20][0],coords[20][1],30,0,2*Math.PI);
    }else{
     ctx.setLineDash([9,17]);
     // Draw backward from the end of the curve so the dash train stays attached to the paper.
     ctx.moveTo(coords[40][0],coords[40][1]);
     for(let k=39;k>=j;k--)ctx.lineTo(coords[k][0],coords[k][1]);
    }
    ctx.stroke();
   }
   path(10.2,'rgba(255,251,232,.93)');path(5.6,'#b33121');ctx.restore();
  }
 },[f,marks]);
 const o=smooth(f,0,7)*(1-smooth(f,87,102));
 return <>
  <canvas ref={el} width={1920} height={1080} style={{position:'absolute',left:0,top:0}}/>
  <AbsoluteFill style={{background:shade(215),opacity:o}}/>
  <div style={{position:'absolute',bottom:45,textAlign:'center',left:0,width:1920,fontSize:54,lineHeight:1.15,fontWeight:760,textShadow:soft,opacity:o}}>
    У кисти и мазка <span style={{color:honey}}>одна траектория</span>
  </div>
 </>;
};
const Last:React.FC<{f:number}>=({f})=>{
 const show=smooth(f,8,39),a=smooth(f,28,41),b=smooth(f,39,50);
 return <>
  <Wash progress={show}/>
  <div style={{position:'absolute',left:93,top:394,width:640}}>
   <div style={{font:'700 144px/1.05 Caveat',whiteSpace:'nowrap',color:cream,opacity:a,transform:'translateY('+(1-a)*9+'px)'}}>Ещё одну?</div>
   <div style={{fontSize:43,fontWeight:720,color:honey,opacity:b,marginTop:27,whiteSpace:'nowrap'}}>17 планов &nbsp;·&nbsp; 1 056 кадров</div>
  </div>
 </>;
};
export const Making:React.FC=()=>{
 const f=useCurrentFrame();
 return <AbsoluteFill style={{fontFamily:'Nunito',color:cream}}>
  {f<95?<Study f={f}/>:f<192?<Expression f={f-95}/>:f<296?<Tracks f={f-192}/>:f<406?<Steps f={f-296}/>:f>=472?<Last f={f-472}/>:null}
 </AbsoluteFill>
};
