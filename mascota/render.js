// Convierte los SVG en PNG con fondo transparente: node render.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),d=__dirname;fs.mkdirSync(d+'/png',{recursive:true});
const pg=await b.newPage({deviceScaleFactor:2});
for(const f of fs.readdirSync(d+'/svg')){const s=fs.readFileSync(path.join(d,'svg',f),'utf8');
await pg.setContent('<body style="margin:0;background:transparent"><style>svg{display:block}</style>'+s);
await (await pg.$('svg')).screenshot({path:`${d}/png/${f.replace('.svg','.png')}`,omitBackground:true});}
await b.close()})();
