const {chromium}=require('playwright');const path=require('path');
(async()=>{
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:340,height:208}});
  await p.goto('file://'+path.resolve(__dirname,'card.html'));
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
  await p.pdf({path:path.resolve(__dirname,'card-v5.pdf'),width:'90mm',height:'55mm',printBackground:true});
  // نسخة بخطوط الشبكة للمراجعة الهندسية
  await p.addStyleTag({content:`
   .back:after{content:"";position:absolute;inset:0;pointer-events:none;z-index:9;
    background:
     linear-gradient(#ff2d95,#ff2d95) 6mm 0/.12mm 100% no-repeat,
     linear-gradient(#ff2d95,#ff2d95) 84mm 0/.12mm 100% no-repeat,
     linear-gradient(#ff2d95,#ff2d95) 0 6mm/100% .12mm no-repeat,
     linear-gradient(#ff2d95,#ff2d95) 0 49mm/100% .12mm no-repeat,
     linear-gradient(#00e0ff,#00e0ff) 42.4mm 0/.12mm 100% no-repeat,
     linear-gradient(#00e0ff,#00e0ff) 46.4mm 0/.12mm 100% no-repeat,
     linear-gradient(#00e0ff,#00e0ff) 50.4mm 0/.12mm 100% no-repeat;}
   .back .cell{outline:.1mm dashed #7CFC00}`});
  await p.pdf({path:path.resolve(__dirname,'grid-check.pdf'),width:'90mm',height:'55mm',printBackground:true});
  await b.close();
})();
