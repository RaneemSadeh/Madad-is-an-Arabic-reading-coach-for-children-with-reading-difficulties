const {chromium}=require('playwright');const fs=require('fs');(async()=>{
const fps=+process.argv[2]||24; const from=+process.argv[3]||0; const to=process.argv[4]?+process.argv[4]:null;
fs.mkdirSync('frames',{recursive:true});
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1280,height:720}});
p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});
await p.goto('http://localhost:8765/scene.html');await p.waitForFunction(()=>document.title=='ready',null,{timeout:300000});
await p.evaluate(()=>window.frame(0)); await p.waitForTimeout(1500);
const dur=await p.evaluate(()=>window.DUR); const n=Math.round(dur*fps); const end=to??n; const t0=Date.now();
for(let i=from;i<end;i++){await p.evaluate(t=>window.frame(t),i/fps);await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.png`});
 if(i%24==0)console.log(i,'/',n,((Date.now()-t0)/1000/(i-from+1)).toFixed(2)+'s/frame');}
await b.close();})();
