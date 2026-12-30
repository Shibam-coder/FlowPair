/* FlowPair • drag-area evidence engine; no dependencies; browser + Node */
(function(root){
'use strict';
const header=['pair','variant','setup','speed_m_s','density_kg_m3','gross_drag_n','tare_n'];
const actions={
 repeat:'Repeat independently and alternate which design runs first.',
 speed:'Repeat the held pair with matched airspeeds.',
 setup:'Restore the same fixture, yaw and ride height before comparing.',
 tare:'Inspect the tare and force record; do not infer a drag saving.',
 pairing:'Recover the missing or duplicated run before interpreting the comparison.',
 uncertainty:'Check load-cell calibration and speed/density uncertainty before claiming a saving.'
};
const median=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return n?(s[(n-1)>>1]+s[n>>1])/2:null};
function parseCSV(input){
 if(typeof input!=='string'||input.length>160000)throw Error('CSV exceeds the 160 kB text limit.');
 const s=input.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n').trim(); if(!s)throw Error('Paste a CSV or choose a sample.');
 const lines=s.split('\n'); if(lines.length>121)throw Error('Use at most 120 run rows (60 pairs).');
 // Deliberately narrow schema: no quotes or embedded commas in identifiers.
 if(lines[0].trim()!==header.join(','))throw Error('Use the exact header and SI units from the sample CSV.');
 return lines.slice(1).map((line,i)=>{const a=line.split(',').map(x=>x.trim());if(a.length!==header.length)throw Error('Row '+(i+2)+': expected seven comma-separated fields.');
 if(!/^[a-zA-Z0-9_-]{1,24}$/.test(a[0])||!/^([a-zA-Z0-9_-]){1,48}$/.test(a[2]))throw Error('Row '+(i+2)+': pair/setup IDs must use 1–24 / 1–48 letters, digits, dashes or underscores.');
 if(!['base','change'].includes(a[1]))throw Error('Row '+(i+2)+': variant must be base or change.');
 const nums=a.slice(3).map(v=>/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?$/.test(v)?Number(v):NaN);
 if(nums.some(v=>!Number.isFinite(v)))throw Error('Row '+(i+2)+': missing or invalid number.');
 const [v,rho,g,t]=nums; if(v<0.1||v>100||rho<0.5||rho>2||Math.abs(g)>1e5||Math.abs(t)>1e5)throw Error('Row '+(i+2)+': outside the model-car input envelope; check SI units.');
 return {pair:a[0],variant:a[1],setup:a[2],v,rho,g,t,line:i+2};});
}
function pSign(up,down){const n=up+down;if(!n)return 1;const k=Math.min(up,down);let term=Math.pow(.5,n),sum=term;for(let j=1;j<=k;j++){term*= (n-j+1)/j;sum+=term}return Math.min(1,2*sum)}
function analyze(csv,target=2){
 if(!Number.isFinite(target)||target<0||target>30)throw Error('Choose a practical target between 0 and 30%.');
 const runs=parseCSV(csv);if(!runs.length)throw Error('Add at least one run.');const by=new Map;
 for(const r of runs){if(!by.has(r.pair))by.set(r.pair,[]);by.get(r.pair).push(r)}
 if(by.size>60)throw Error('Use at most 60 distinct pair IDs.');
 const pairs=[];
 for(const [id,rs] of by){const a=rs.find(r=>r.variant==='base'),b=rs.find(r=>r.variant==='change');const reasons=[];
 if(rs.length!==2||!a||!b)reasons.push('pairing');
 if(a&&b){if(a.setup!==b.setup)reasons.push('setup');if(Math.abs(a.v-b.v)/((a.v+b.v)/2)>.05+1e-12)reasons.push('speed');
 if(a.g-a.t<1e-9||b.g-b.t<1e-9)reasons.push('tare')}
 const area=r=>2*(r.g-r.t)/(r.rho*r.v*r.v);
 const A=reasons.length?null:area(a),B=reasons.length?null:area(b);
 pairs.push({id,lines:rs.map(r=>r.line),reasons,baseArea:A,changedArea:B,raw:!reasons.length?100*(1-(b.g-b.t)/(a.g-a.t)):null,saving:A!==null?100*(1-B/A):null});
 }
 const ok=pairs.filter(x=>!x.reasons.length),held=pairs.length-ok.length;
 const up=ok.filter(p=>p.saving>target+1e-7).length,down=ok.filter(p=>p.saving<target-1e-7).length;
 const medianSaving=median(ok.map(p=>p.saving)),p=pSign(up,down);
 const verdict=held?'Resolve held pairs':up+down<6?'Collect more independent pairs':p<=.05&&up>down?'Target supported in this sample':p<=.05&&down>up?'Evidence below target':'Target unresolved';
 return {schema:'flowpair/1',target,pairs,accepted:ok.length,held,up,down,tied:ok.length-up-down,p,medianSaving,rawMedian:median(ok.map(x=>x.raw)),verdict};
}
function options(report){const o=[];for(const pair of report.pairs){if(pair.reasons.length)pair.reasons.forEach(id=>o.push({id,ref:pair.id}));}o.push({id:'repeat',ref:'summary'},{id:'uncertainty',ref:'summary'});return o}
function prompt(r){const ev=r.pairs.map(p=>({id:p.id,rows:p.lines,issues:p.reasons,saving_pct:p.saving===null?null:+p.saving.toFixed(3)}));return 'You are a model-car test reviewer. Pick exactly ONE allowed {id,ref} below as the next practical check. Prefer fixing held pairs first. Return only that JSON object, no prose or extra keys. You cannot change the verdict.\n'+JSON.stringify({verdict:r.verdict,target_pct:r.target,evidence:ev,allowed:options(r)});}
function review(r,text){let v;try{v=JSON.parse(text)}catch{throw Error('Reply must be a single JSON object.')}if(!v||typeof v!=='object'||Array.isArray(v)||Object.keys(v).sort().join(',')!=='id,ref'||!options(r).some(x=>x.id===v.id&&x.ref===v.ref))throw Error('Rejected: that check or citation is not supported by the current evidence.');return v.ref+' · '+actions[v.id]}
function brief(r){const n=x=>x==null?'n/a':x.toFixed(2);return '# FlowPair evidence brief\n\n'+r.verdict+'\n\nPractical saving target: '+r.target+'%; accepted / held pairs: '+r.accepted+' / '+r.held+'.\nMedian paired drag-area saving: '+n(r.medianSaving)+'%. Median tare-corrected force saving without speed normalization: '+n(r.rawMedian)+'%.\nSign count above/below/tied at target: '+[r.up,r.down,r.tied].join('/')+'; exact two-sided p = '+r.p.toPrecision(4)+'.\n\n'+r.pairs.map(p=>p.id+' (CSV rows '+p.lines.join(', ')+'): '+(p.reasons.length?'HELD: '+p.reasons.join(', '):n(p.saving)+'% saving; baseline '+p.baseArea.toPrecision(4)+' to change '+p.changedArea.toPrecision(4)+' m²')).join('\n')+'\n\nAssumptions: separate independent matched sessions, identical physical conditions except design, valid steady mean measurements; opposite signs equally likely under the null. No instrument uncertainty, tunnel blockage or scale correction is inferred. A screening result, not product validation.\n'}
const api={header,actions,parseCSV,pSign,analyze,options,prompt,review,brief};if(typeof module!=='undefined')module.exports=api;root.FlowPair=api;
})(typeof window!=='undefined'?window:globalThis);
