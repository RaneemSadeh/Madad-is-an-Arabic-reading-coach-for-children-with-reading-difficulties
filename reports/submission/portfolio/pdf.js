const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/portfolio_built.html');await p.waitForTimeout(1500);await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'Madad_ADC26_Portfolio.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});await b.close();})();
