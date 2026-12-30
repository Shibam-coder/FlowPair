#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),f=require('./core.js');
async function main(args,fetcher=fetch){let [cmd,file,arg]=args;
 if(!['analyse','brief','prompt','review','ollama'].includes(cmd)||!file)throw Error('Usage: node cli.js (analyse|brief|prompt|review|ollama) input.csv [reply.json | local-model-tag]');
 if(fs.statSync(file).size>160000)throw Error('CSV exceeds size limit');
 const r=f.analyze(fs.readFileSync(file,'utf8'));
 if(cmd==='analyse')return JSON.stringify(r,null,2);if(cmd==='brief')return f.brief(r);if(cmd==='prompt')return f.prompt(r);
 if(cmd==='review'){if(!arg||fs.statSync(arg).size>8192)throw Error('Supply a review JSON file smaller than 8 kB.');return f.review(r,fs.readFileSync(arg,'utf8'))}
 if(!arg||!/^[-a-zA-Z0-9_.:/]{1,100}$/.test(arg))throw Error('Supply an already installed local Ollama model tag. No model is downloaded by this tool.');
 const response=await fetcher('http://127.0.0.1:11434/api/generate',{method:'POST',signal:AbortSignal.timeout(60000),redirect:'error',headers:{'content-type':'application/json'},body:JSON.stringify({model:arg,prompt:f.prompt(r),stream:false,format:'json',options:{temperature:0,num_predict:64}})});
 if(!response.ok)throw Error('Local model failed ('+response.status+'); no review was accepted.');const v=await response.json();if(typeof v.response!=='string'||v.response.length>8192)throw Error('Unexpected local-model reply.');return f.review(r,v.response);
}
if(require.main===module)main(process.argv.slice(2)).then(x=>console.log(x)).catch(e=>{console.error(e.message);process.exitCode=1});module.exports=main;
