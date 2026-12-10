const {chromium}=require('playwright');const path=require('path');
(async()=>{
  const b=await chromium.launch();
  for(const [src,pdf,png] of [['card.html','card.pdf','card'],['discount-card.html','discount-card.pdf','discount-card']]){
    const p=await b.newPage({viewport:{width:340,height:208},deviceScaleFactor:6});
    await p.goto('file://'+path.resolve(__dirname,src));
    await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
    await p.pdf({path:path.resolve(__dirname,pdf),width:'90mm',height:'55mm',printBackground:true});
  }
  await b.close();
})();
