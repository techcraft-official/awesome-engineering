// Build Open Graph cards with Node 20+ and Playwright Chromium, from this project.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname,'..');
const { repos, categories } = JSON.parse(fs.readFileSync(path.join(root,'data/repos.json'),'utf8'));
const routes=JSON.parse(fs.readFileSync(path.join(root,'data/guide_routes.json'),'utf8'));
for(const r of repos){
 const social=routes[r.slug]?.social;
 if(social) for(const lang of ['vi','en']) r['title_'+lang]=social[lang][0];
}
const dir = path.join(root,'docs/assets/social');
fs.mkdirSync(dir,{recursive:true});
const brand = fs.readFileSync(path.join(root,'docs/assets/techcraft-logo.png')).toString('base64');
const drawings = [
  'M128 70V126M42 171V126H214V171M128 126V171 M90 24H166V70H90Z M12 172H72V224H12Z M98 172H158V224H98Z M184 172H244V224H184Z',
  'M36 65a92 36 0 1 0 184 0a92 36 0 1 0 -184 0M36 65V192C36 240 220 240 220 192V65M36 126C36 174 220 174 220 126',
  'M128 22L220 60V117Q220 185 128 234Q36 185 36 117V60Z M83 126L115 158L178 88',
  'M20 125H64L100 38L148 220L184 125H236',
  'M30 44H226V210H30Z M30 84H226 M65 122L94 148L65 174M125 174H173',
  'M75 63L16 128L75 193M181 63L240 128L181 193M150 34L106 222',
  'M128 70Q92 36 24 44V192Q90 185 128 218Q166 185 232 192V44Q164 36 128 70V218',
  'M128 20Q139 111 230 128Q139 145 128 236Q117 145 26 128Q117 111 128 20ZM205 22V70M181 46H229'
];
(async()=>{
 const browser=await chromium.launch(process.env.TC_SHELL?{executablePath:process.env.TC_SHELL}:process.env.CHROME_CHANNEL?{channel:process.env.CHROME_CHANNEL}:{});
 try {
 const page=await browser.newPage({viewport:{width:1200,height:630}});
 await page.setContent(`<!doctype html><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;width:1200px;height:630px;background:#faf7f0;color:#132a3a;font:700 30px "Segoe UI",Arial,sans-serif}
 main{width:100%;height:100%;display:grid;grid-template-columns:830px 1fr}
 article{min-width:0;padding:48px 0 48px 62px;display:flex;flex-direction:column;justify-content:space-between}
 header,footer{display:flex;align-items:center;gap:18px}header{font-size:33px;letter-spacing:-1px}img{width:68px;height:68px;border-radius:14px}
 header span{font-size:23px;font-weight:500;color:#466076;border-left:2px solid #d1d5cc;padding-left:18px;letter-spacing:0}
 h1{margin:18px 0 0;font-size:62px;letter-spacing:-1.9px;line-height:1.14;overflow-wrap:anywhere;text-wrap:balance}
 #topic{font-size:24px;color:#0f766e}footer{font:600 24px Consolas,monospace;white-space:nowrap}footer:before{content:"";width:35px;height:6px;background:#f59e2d}
 aside{margin:36px 36px 36px 28px;border-radius:28px;display:grid;grid-template-rows:auto 1fr auto;justify-items:center;align-items:center;color:#fff;background:radial-gradient(#97c8bd33 1.7px,transparent 2px) 0 0/24px 24px,#132a3a;padding:40px 12px}
 b{font-size:22px;color:#8ae1d3;letter-spacing:2px}svg{width:216px}aside span{color:#f59e2d;font:700 30px Consolas,monospace}
 </style><main><article><header><img src="data:image/png;base64,${brand}">TechCraft<span>Engineering Hub</span></header>
 <section><div id="topic"></div><h1></h1></section><footer></footer></article>
 <aside><b>GITHUB</b><svg viewBox="0 0 256 256"><path fill="none" stroke="#faf7f0" stroke-linecap="round" stroke-linejoin="round" stroke-width="11"/></svg><span></span></aside></main>`);
 // --sections generates two Hub assets for the matching Hub release too.
 const section=(slug,vi,en,viTag,enTag,stat,i)=>({
   slug,title_vi:vi,title_en:en,category_name_vi:viTag,category_name_en:enTag,
   repository:slug==='hub'||process.argv.includes('--cases')?'techcraft-official.github.io':'techcraft-official / awesome-engineering',
   stat,category_id:categories[i%categories.length].id
 });
 const {paths}=JSON.parse(fs.readFileSync(path.join(root,'data/lessons.json'),'utf8'));
 const sections=[
   section('hub','Học Backend và Database qua sự cố thực tế','Learn backend and databases through production incidents','Bài giải · Sơ đồ · Mô phỏng','Cases · Diagrams · Simulations','HUB',0),
   section('directory','101 repo kỹ thuật đáng đọc. Bắt đầu từ đâu?','101 engineering repositories. Where should you start?','Tài liệu gốc · Bài tập · Gợi ý','Sources · Exercises · Hints','101',1),
   section('topics','18 lộ trình học từ dự án mã nguồn mở','18 learning paths through open source','Tự học kỹ thuật phần mềm','Software engineering practice','18',2),
   ...paths.map((p,i)=>section('path-'+p.en.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''),p.vi,p.en,
     p.slugs.length+' bài tập · Lộ trình kỹ thuật',p.slugs.length+' exercises · Learning path',String(i+1).padStart(2,'0')+' / '+paths.length,i))
 ];
 const labs=JSON.parse(fs.readFileSync(path.join(root,'data/playgrounds.json'),'utf8')).map((l,i,all)=>
   section('lab-'+l.id,l.title_vi,l.title_en,'Thử thách 5 phút','5-minute challenge',String(i+1).padStart(2,'0')+' / '+all.length,[0,1,3][i]??i));
 const caseMode=process.argv.includes('--cases');
 const caseRows=caseMode?Object.values(JSON.parse(fs.readFileSync(path.join(root,'..','techcraft-official.github.io','scripts','incidents.json'),'utf8'))).map((c,i)=>
   section(c.slug,c.vi[0],c.en[0],'Phân tích sự cố','Production case study',String(i+1).padStart(2,'0')+' / 03',[0,1,3][i])):[];
 const batch=caseMode?caseRows:process.argv.includes('--labs')?labs:process.argv.includes('--sections')?sections:process.argv.includes('--sample')?repos.slice(0,2):repos;
 const only=process.argv.find(a=>a.startsWith('--only='))?.slice(7).split(',');
 if(only?.some(slug=>!batch.some(r=>r.slug===slug))) throw Error('Unknown card slug');
 const selected=only?batch.filter(r=>only.includes(r.slug)):batch;
 const locales=process.argv.includes('--en-only')?['en']:['vi','en'];
 for(const r of selected)for(const lang of locales){
   const slug=r.slug;
   if(!/^[a-z0-9-]+$/.test(slug)) throw Error(slug);
   await page.evaluate(({r,lang,icon,total})=>{
    const q=s=>document.querySelector(s);
    q('h1').textContent=r['title_'+lang];
    q('#topic').textContent=r['category_name_'+lang];
    q('footer').textContent=r.slug.startsWith('lab-')?'TechCraft · Engineering Playgrounds':r.repository;
    q('aside b').textContent=r.slug.startsWith('lab-')?'LAB':r.stat?.endsWith('/ 03')?'CASE':'GITHUB';
    q('aside span').textContent=r.stat||String(r.order).padStart(3,'0')+' / '+total;
    q('path').setAttribute('d',icon);
    for(const [selector,max,size] of [['h1',288,64],['footer',40,26]]){
      const e=q(selector);
      let px=size;
      do{e.style.fontSize=px--+'px'}while(px>=18&&(e.scrollWidth>768||e.offsetHeight>max));
      if(e.scrollWidth>768||e.offsetHeight>max||e.getBoundingClientRect().bottom>590)throw Error(r.slug+' overflow');
    }
   },{r,lang,total:repos.length,icon:drawings[categories.findIndex(c=>c.id===r.category_id)]});
   const out=caseMode||slug==='hub'?path.join(root,'..','techcraft-official.github.io','assets','social'):dir;
   fs.mkdirSync(out,{recursive:true});
   await page.screenshot({type:'jpeg',quality:90,path:path.join(out,slug+'-'+lang+'.jpg')});
 }
 console.log('Generated',selected.length*locales.length,'cards');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
