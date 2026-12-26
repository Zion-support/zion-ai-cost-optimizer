const fs=require('fs'), vm=require('vm'), assert=require('node:assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'index.html'),'utf8');
const vals={spend:{value:'10000'},idle:{value:'10'},rights:{value:'5'},commit:{value:'0'},out:{textContent:'INITIAL'},scenario:{addEventListener(type,fn){this[type]=fn;}}};
const ctx={document:{getElementById(id){return vals[id]}},Intl,Number,Math};vm.createContext(ctx);
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const run=(...args)=>ctx.scenario(...args);
assert.equal(run(10000,10,5,0).saved,1450);assert.equal(run(10000,10,5,0).remaining,8550);
assert.equal(run(10000,100,100,100).saved,10000);assert.equal(run(0,100,100,100).percent,0);
assert.equal(run(-1,0,0,0),null);assert.equal(run(100,101,0,0),null);assert.equal(run(100,-1,0,0),null);assert.equal(run(Infinity,0,0,0),null);assert.equal(run(100,NaN,0,0),null);assert.equal(run(1000000000001,0,0,0),null);
for(let k=0;k<=100;k+=5){for(let j=0;j<=100;j+=5){const v=run(0.01,k,j,75);assert(v.saved>=0 && v.saved<=0.01);assert(v.percent>=0 && v.percent<=100);}}
vals.scenario.submit({preventDefault(){}});assert.match(vals.out.textContent,/\$1,450\.00/);assert.match(vals.out.textContent,/14\.5%/);
vals.spend.value=''; vals.scenario.input(); assert.equal(vals.out.textContent,'INITIAL'); vals.scenario.submit({preventDefault(){}});assert.match(vals.out.textContent,/Enter a valid/);
assert.match(html,/aria-live="polite"/); assert.match(html,/No cloud account is connected/);assert.match(html,/not sent anywhere/);assert(!/fetch\(|XMLHttpRequest|sendBeacon/.test(html));
console.log('Scenario arithmetic, zero, invalid, cap, DOM, privacy and accessibility assertions passed; 441 bounded-case combinations.');
