const {chromium}=require('playwright');const fs=require('fs');(async()=>{
const [page,out,fps,W,H]=[process.argv[2],process.argv[3],+process.argv[4]||30,+process.argv[5]||1280,+process.argv[6]||720];
fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:W,height:H}});
p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});
await p.goto('http://localhost:8765/'+page);await p.waitForFunction(()=>document.title=='ready',null,{timeout:300000});
await p.evaluate(()=>window.frame(0)); await p.waitForTimeout(800);
const n=Math.round(await p.evaluate(()=>window.DUR)*fps); const omit=page.includes('alpha');
for(let i=0;i<n;i++){await p.evaluate(t=>window.frame(t),i/fps);await p.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.png`,omitBackground:omit}); if(i%60==0)console.log(i,'/',n);}
await b.close();console.log('done');})();
