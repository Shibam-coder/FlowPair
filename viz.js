/* FlowPair • visual instrument: paired-saving comparison chart.
   No dependencies. Renders an SVG bar chart into a host element and
   redraws on resize. Respects prefers-reduced-motion. */
(function(root){
'use strict';
const NS='http://www.w3.org/2000/svg';
function el(tag,attrs){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);return e;}
function niceStep(raw){
  if(!(raw>0))return 1;const p=Math.pow(10,Math.floor(Math.log10(raw)));const f=raw/p;
  let n; if(f<1.5)n=1; else if(f<3)n=2; else if(f<7)n=5; else n=10; return n*p;
}
function ticks(min,max,count){
  if(min===max){min-=1;max+=1;}
  const step=niceStep((max-min)/count);
  const lo=Math.floor(min/step)*step, hi=Math.ceil(max/step)*step;
  const out=[];for(let v=lo;v<=hi+step*1e-6;v+=step)out.push(+v.toFixed(6));
  return out;
}
function chart(host,report){
  if(!host)return;host.replaceChildren();
  const accepted=report.pairs.filter(p=>p.saving!==null);
  if(!accepted.length){
    const d=document.createElement('div');d.className='chart-empty';
    d.textContent='No accepted pairs to plot yet — every pair is currently held.';
    host.append(d);return;
  }
  const data=accepted.map(p=>({id:p.id,raw:p.raw,cd:p.saving}));
  const target=report.target;
  const vals=data.flatMap(d=>[d.raw,d.cd]).concat([target,0]);
  let lo=Math.min(...vals),hi=Math.max(...vals);
  const pad=(hi-lo)||1;hi+=pad*.12;lo-=pad*.12;
  const tks=ticks(lo,hi,5);
  lo=Math.min(lo,...tks);hi=Math.max(hi,...tks);

  const W=Math.max(320,host.clientWidth||720),H=300;
  const m={l:46,r:16,t:18,b:36};
  const pw=W-m.l-m.r, ph=H-m.t-m.b;
  const yFor=v=>m.t+((hi-v)/(hi-lo))*ph;
  const zeroY=yFor(0);

  const svg=el('svg',{class:'chart-svg',viewBox:`0 0 ${W} ${H}`,width:W,height:H,role:'img','aria-label':'Paired force-only versus drag-area saving by pair'});

  tks.forEach(t=>{
    const y=yFor(t);
    svg.append(el('line',{class:'cgrid',x1:m.l,y1:y,x2:m.l+pw,y2:y}));
    const tx=el('text',{class:'ctick',x:m.l-8,y:y+3.5,'text-anchor':'end'});
    tx.textContent=(t>0?'+':'')+t.toFixed(Math.abs(t)%1?1:0)+'%';svg.append(tx);
  });
  svg.append(el('line',{class:'caxis',x1:m.l,y1:zeroY,x2:m.l+pw,y2:zeroY,'stroke-width':1.4}));

  if(target>=lo&&target<=hi){
    const ty=yFor(target);
    svg.append(el('line',{class:'ctarget',x1:m.l,y1:ty,x2:m.l+pw,y2:ty}));
    const tl=el('text',{class:'ctarget-lbl',x:m.l+pw-2,y:ty-4,'text-anchor':'end'});
    tl.textContent='target '+target+'%';svg.append(tl);
  }

  const n=data.length, slot=pw/n;
  const barW=Math.min(15,Math.max(3,(slot-7)/2)), gap=3;
  data.forEach((d,i)=>{
    const cx=m.l+slot*i+slot/2;
    const draw=(val,cls)=>{
      const topY=yFor(val);
      const h=Math.max(0.6,Math.abs(zeroY-topY));
      const r=el('rect',{class:cls,x:(cx+ (cls.includes('raw')?-barW-gap/2:gap/2)),y:Math.min(topY,zeroY),width:barW,height:h,rx:2});
      r.style.setProperty('--d',(i*30)+'ms');
      svg.append(r);
    };
    draw(d.raw,'cbar-raw');
    draw(d.cd,'cbar-cd');
    const lbl=el('text',{class:'clabel',x:cx,y:H-m.b+17,'text-anchor':'middle'});
    lbl.textContent=d.id;svg.append(lbl);
  });
  host.append(svg);
}
let ro=null;
function mount(host,report){
  chart(host,report);
  if(ro)ro.disconnect();
  if(window.ResizeObserver){
    ro=new ResizeObserver(()=>{if(host.isConnected)chart(host,report);});
    ro.observe(host);
  }
}
const api={chart,mount};if(typeof module!=='undefined')module.exports=api;root.FlowViz=api;
})(typeof window!=='undefined'?window:globalThis);
