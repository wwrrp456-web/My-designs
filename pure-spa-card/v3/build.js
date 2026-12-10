const {chromium}=require('playwright');const path=require('path');
(async()=>{
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:340,height:208}});
  await p.goto('file://'+path.resolve(__dirname,'card.html'));
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
  await p.pdf({path:path.resolve(__dirname,'card-v3.pdf'),width:'90mm',height:'55mm',printBackground:true});
  await b.close();
})();
