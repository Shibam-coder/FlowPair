'use strict';
const $=id=>document.getElementById(id);
let report=null;

function exportFile(name,str,type){
  const url=URL.createObjectURL(new Blob([str],{type}));
  const a=document.createElement('a');a.href=url;a.download=name;a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
const fmt=x=>x===null?'—':(x>0?'+':'')+x.toFixed(2)+'%';

function verdictTag(r){
  const t=$('verdictTag');t.className='verdict-tag';
  let label='no data',cls='';
  if(r.verdict==='Target supported in this sample'){label='target supported';cls='ok';}
  else if(r.verdict==='Evidence below target'){label='below target';cls='wave';}
  else if(r.verdict==='Resolve held pairs'){label='held pairs';cls='hold';}
  else if(r.verdict==='Collect more independent pairs'){label='need more data';cls='wave';}
  else if(r.verdict==='Target unresolved'){label='unresolved';cls='wave';}
  t.textContent=label;if(cls)t.classList.add(cls);
  return label;
}
function heroVerdict(label){
  const map={'target supported':'supported','below target':'below target','held pairs':'held','unresolved':'unresolved','need more data':'more data'};
  $('heroVerdict').textContent=map[label]||'—';
}

function loadCase(key){
  $('csv').value=FLOW_SAMPLES[key];
  $('sample').value=key;
  document.querySelectorAll('.case').forEach(c=>c.setAttribute('aria-pressed',String(c.dataset.case===key)));
  $('mode').textContent='Synthetic teaching data · '+$('sample').selectedOptions[0].text+' · not a physical experiment.';
  update();
}

function update(){
  $('error').textContent='';$('reply').value='';$('replyStatus').textContent='';
  $('replyStatus').className='reply-status';
  report=null;
  try{
    if(!$('target').value.trim())throw Error('Enter a target before analysing.');
    report=FlowPair.analyze($('csv').value,Number($('target').value));
  }catch(e){
    $('error').textContent=e.message;
    $('results').hidden=true;$('chart').hidden=true;$('reviewPanel').hidden=true;
    $('chartHost').replaceChildren();
    return;
  }
  $('notePair').replaceChildren(...report.pairs.map(p=>{const o=document.createElement('option');o.textContent=p.id;o.value=p.id;return o}));
  $('triageOut').textContent='';$('triageOut').className='triage-out';

  const r=report;
  $('results').hidden=false;$('reviewPanel').hidden=false;$('chart').hidden=false;
  $('verdict').textContent=r.verdict;
  $('raw').textContent=fmt(r.rawMedian);
  $('norm').textContent=fmt(r.medianSaving);
  $('p').textContent=r.p.toPrecision(3);
  $('pairs').textContent=r.accepted+' accepted / '+r.held+' held';

  const tag=verdictTag(r);
  $('explain').textContent=(r.held?'Excluded pairs are listed below. Resolve holds before drawing a conclusion. ':r.rawMedian>r.target&&r.medianSaving<r.target?'The force reading alone flatters the change. Accounting for airspeed and density puts the median below the target. ':'The direction call uses independent paired changes, not pooled force averages. ')+r.up+' above, '+r.down+' below and '+r.tied+' tied at the '+r.target+'% target.';

  $('rows').replaceChildren(...r.pairs.map(p=>{
    const tr=document.createElement('tr');
    const cells=[
      [p.id,'pairid'],
      ['rows '+p.lines.join(', '),'rows'],
      [p.baseArea===null?'—':p.baseArea.toFixed(5),'num'],
      [p.changedArea===null?'—':p.changedArea.toFixed(5),'num'],
      [fmt(p.saving),'sav '+(p.saving==null?'zero':(p.saving>0?'pos':(p.saving<0?'neg':'zero')))],
      p.reasons.length?['hold','badge hold']:['accepted','badge acc']
    ];
    cells.forEach(([x,cls])=>{const td=document.createElement('td');td.textContent=x;if(cls)td.className=cls;tr.append(td)});
    return tr;
  }));

  // hero live readout + chart
  $('heroRaw').textContent=fmt(r.rawMedian);
  $('heroNorm').textContent=fmt(r.medianSaving);
  heroVerdict(tag);
  FlowViz.mount($('chartHost'),r);
}

function sample(){loadCase($('sample').value);}

// case cards drive the select + load
document.querySelectorAll('.case').forEach(c=>{
  c.addEventListener('click',()=>loadCase(c.dataset.case));
});
$('load').onclick=sample;
$('load2').onclick=sample;
$('run').onclick=()=>{$('mode').textContent='Manually supplied CSV · provenance not verified.';update()};
$('target').onchange=update;
function wireUpload(btn,file){
  btn.onclick=()=>file.click();
  file.onchange=async e=>{
    const f=e.target.files[0];if(!f)return;
    if(f.size>160000){$('error').textContent='File too large (160 kB max). Previous results retained.';return}
    $('csv').value=await f.text();
    $('mode').textContent='Imported '+f.name+' · provenance not verified.';
    update();e.target.value='';
  };
}
wireUpload($('upload'),$('file'));
wireUpload($('upload2'),$('file2'));

$('report').onclick=()=>exportFile('FlowPair-brief.md','Source: '+$('mode').textContent+'\n\n'+FlowPair.brief(report),'text/markdown');
$('json').onclick=()=>exportFile('FlowPair-results.json',JSON.stringify({source:$('mode').textContent,...report},null,2),'application/json');
$('getprompt').onclick=()=>exportFile('FlowPair-review-prompt.txt',FlowPair.prompt(report),'text/plain');
$('example').onclick=()=>{
  $('reply').value=JSON.stringify(FlowPair.options(report)[0]);
  $('replyStatus').className='reply-status';
  $('replyStatus').textContent='Example only, not a live model response. Press Check reply.';
};
$('check').onclick=()=>{
  try{$('replyStatus').textContent='Verified route: '+FlowPair.review(report,$('reply').value);$('replyStatus').className='reply-status ok'}
  catch(e){$('replyStatus').textContent=e.message;$('replyStatus').className='reply-status bad'}
};

$('csv').addEventListener('input',()=>{
  report=null;
  $('results').hidden=true;$('chart').hidden=true;$('reviewPanel').hidden=true;
  $('chartHost').replaceChildren();
  $('mode').textContent='Edited CSV · press Analyse to refresh the results.';
  $('error').textContent='';
});

$('triageBtn').onclick=()=>{
  const v=FlowTriage.triage($('noteInput').value);
  const id=$('notePair').value;
  const pair=report.pairs.find(x=>x.id===id);
  const init=v.kind?('Suggested: '+v.kind+' · '+FlowPair.actions[v.kind]):v.why;
  const link=v.kind?(pair.reasons.includes(v.kind)?' CSV gate independently flags this same category.':' Note only: numeric ledger does not corroborate it.'):'';
  $('triageOut').textContent=id+' (CSV rows '+pair.lines.join(', ')+') · '+init+link;
  $('triageOut').className='triage-out '+(v.kind?'suggest':'abstain');
};

// initial state
loadCase('trap');
