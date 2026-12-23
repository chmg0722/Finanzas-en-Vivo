const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/hoja.html');await p.screenshot({path:__dirname+'/don-tornillo-presentacion.png',fullPage:true});await b.close()})();
