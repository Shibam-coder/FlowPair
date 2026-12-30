/* Tiny offline text classifier: TF-IDF cosine to manually labelled examples; abstains on weak/tied evidence. */
(function(root){'use strict';
const examples={
 speed:['fan rpm wandered through this run','air speed changed during the second pass','different fan setting for second test','tunnel flow fluctuated near the probe','velocity reading was unstable','pitot showed pulsing flow and fan drift'],
 setup:['model mount shifted before the repeat','yaw angle changed by three degrees','ride height was reset halfway through','car fixture moved on the support','alignment of body and floor was changed','mounting bracket tilted during run'],
 tare:['load cell zero drifted upward','empty fixture reading not subtracted','tare measurement was missing','force sensor baseline offset changed','balance was not zeroed before the test','scale reported a negative net force'],
 pairing:['forgot the baseline row','duplicate candidate run copied twice','trial label or pair id missing','base run record lost for sample','same row pasted more than once','candidate measurement was never recorded']
};
const stop=new Set('a an the and or to of for as on was were is has have it that this at us by in we before during through did not near with'.split(' '));
const tokens=s=>[...new Set(s.toLowerCase().match(/[a-z0-9]+/g)||[])].filter(x=>!stop.has(x));
const corpus=Object.entries(examples).flatMap(([kind,items])=>items.map(note=>({kind,words:tokens(note)})));
const df=new Map;for(const x of corpus)for(const w of x.words)df.set(w,1+(df.get(w)||0));const wgt=w=>Math.log((corpus.length+1)/(1+(df.get(w)||0)))+1;
function triage(note){
 if(typeof note!=='string'||note.length>400)throw Error('Use an English note of up to 400 characters.');
 const ws=tokens(note);
 // Negated observations should not be converted into positive defect reports.
 if(/\b(no|not|never|nothing|without|didn.t|didnt|wasn.t|wasnt)\b/i.test(note))return {kind:null,why:'Negated or uncertain note: human review.',score:0,match:''};
 let qNorm=Math.sqrt(ws.reduce((s,w)=>s+wgt(w)**2,0));let scores={};
 for(const x of corpus){let norm=Math.sqrt(x.words.reduce((s,w)=>s+wgt(w)**2,0));let dot=x.words.reduce((s,w)=>s+(ws.includes(w)?wgt(w)**2:0),0),score=qNorm?dot/(norm*qNorm):0;
 if(!scores[x.kind]||score>scores[x.kind].score)scores[x.kind]={kind:x.kind,score,match:x.words.join(' ')}}
 const [best,next]=Object.values(scores).sort((a,b)=>b.score-a.score);
 if(best.score<.26||best.score-next.score<.055)return {kind:null,why:'No clear match: human review.',score:best.score,match:''};
 return {...best,why:'Suggested note category only; verify against the original measurement.'};
}
const api={examples,triage};if(typeof module!=='undefined')module.exports=api;root.FlowTriage=api;
})(typeof window!=='undefined'?window:globalThis);
