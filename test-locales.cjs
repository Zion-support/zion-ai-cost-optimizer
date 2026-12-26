const fs=require('node:fs'),path=require('node:path'), vm=require('node:vm'),assert=require('node:assert/strict');
const locales=[['en','en','index.html','en-US'],['pt-BR','pt','index-pt-br.html','pt-BR'],['es','es','index-es.html','es-ES'],['fr','fr','index-fr.html','fr-FR'],['de','de','index-de.html','de-DE']];
let common=null;
for(const [lang,route,file,fmt] of locales){
 const html=fs.readFileSync(path.join(__dirname,file),'utf8');
 assert.match(html,new RegExp('<html lang="'+lang+'">'));
 assert.equal((html.match(/rel="alternate"/g)||[]).length,6);
 assert.equal((html.match(/aria-current="page"/g)||[]).length,1);
 for(const [l,r,f] of locales)assert(html.includes('href="'+f+'" hreflang="'+l+'" lang="'+l+'"'));
 assert(html.includes('https://ziontechgroup.com/'+route+'/discovery/#dq'));
 assert(html.includes('https://ziontechgroup.com/'+route+'/'));
 assert(html.includes('https://ziontechgroup.com/zion-app-network/'+(route==='en'?'':'home-'+route+'.html')));
 assert(html.includes('aria-live="polite"') && html.includes('aria-describedby="assumptions"'));
 assert.equal((html.match(/id="spend"/g)||[]).length,1);
 const code=html.match(/<script>([\s\S]*?)<\/script>/)[1], math=code.slice(0,code.indexOf('const money'));
 if(common===null) common=math;else assert.equal(math,common);
 const vals={spend:{value:'10000'},idle:{value:'10'},rights:{value:'5'},commit:{value:'0'},out:{textContent:'INITIAL'},scenario:{addEventListener(type,fn){this[type]=fn;}}};
 const ctx={document:{getElementById(id){return vals[id]}},Intl,Number,Math};vm.createContext(ctx);vm.runInContext(code,ctx);
 assert.equal(ctx.scenario(0,100,100,100).percent,0);assert.equal(ctx.scenario(10000,10,5,0).saved,1450);
 vals.scenario.submit({preventDefault(){}});assert(vals.out.textContent.includes(new Intl.NumberFormat(fmt,{style:'currency',currency:'USD'}).format(1450)));
 assert(!/NaN|Infinity/.test(vals.out.textContent));
 vals.spend.value='';vals.scenario.input();assert.equal(vals.out.textContent,'INITIAL');vals.scenario.submit({preventDefault(){}});assert(!vals.out.textContent.includes(new Intl.NumberFormat(fmt,{style:'currency',currency:'USD'}).format(1450)));
 assert(!/fetch\(|XMLHttpRequest|sendBeacon/.test(html));
 console.log(lang+' parity, navigation, output and input assertions passed');
}
