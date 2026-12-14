// Semantic checks for the Day81 one-track teaching world. Native layout remains a browser concern.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const {node,extend}=require('../scripts/trace-dom.cjs');
const lessons=JSON.parse(fs.readFileSync(path.join(__dirname,'lessons.json')));
assert.equal(lessons.length,1);
const L=lessons[0];assert.equal(L.slug,'distinguished-engineer');
const h=fs.readFileSync(path.join(__dirname,L.slug+'.html'),'utf8'),nodes={},saved=[];
for(const [,id] of h.matchAll(/id="(\w+)"/g))nodes[id]=node({value:'',checked:false});
for(const [,id,inside] of h.matchAll(/<select id="([^"]+)"[^>]*>([\s\S]*?)<\/select>/g)){
 const options=[...inside.matchAll(/<option([^>]*)>([^<]*)<\/option>/g)].map(m=>({value:m[1].match(/value="([^"]+)"/)?.[1]||m[2],text:m[2],selected:/selected/.test(m[1])}));
 nodes[id].options=options;nodes[id].selectedIndex=Math.max(0,options.findIndex(o=>o.selected));nodes[id].value=options[nodes[id].selectedIndex].value;
}
const ctx={document:{getElementById:id=>nodes[id],querySelector:sel=>sel.includes(':checked')?node({value:'0'}):null,createElement:()=>node({click:()=>{}}),querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem:(k,v)=>saved.push([k,v])},Blob:class{},URL:{createObjectURL:()=>'',revokeObjectURL:()=>{}},setTimeout:fn=>fn(),console};
extend(ctx,nodes,h);vm.createContext(ctx);vm.runInContext(h.match(/<script>([\s\S]*)<\/script>/)[1],ctx);
const text=id=>nodes[id].textContent||(nodes[id].innerHTML||'').replace(/<[^>]*>/g,'');
const has=(id,s)=>assert(text(id).includes(s),id+': expected '+s+' in '+text(id));
has('evidenceWorld','ACCEPTED INTENT; EFFECT UNKNOWN');has('evidenceWorld','3 / 5');has('evidenceWorld','alice');has('evidenceWorld','effectevidence missing');
nodes.evidenceCase.value='status';nodes.evidenceCase.onchange();has('evidenceWorld','EFFECT OBSERVED; ACTOR UNKNOWN');has('evidenceWorld','2 / 5');has('evidenceWorld','observed gen 12');has('evidenceWorld','identityevidence missing');
nodes.evidenceCase.value='time';nodes.evidenceCase.onchange();has('evidenceWorld','AMBIGUOUS ATTRIBUTION');has('evidenceWorld','5 FIELDS, 0 RELIABLE CHAINS');has('evidenceWorld','auditIDnot joined');has('evidenceWorld','uid+generationnot joined');
nodes.evidenceCase.value='keys';nodes.evidenceCase.onchange();has('evidenceWorld','ATTRIBUTABLE EVIDENCE CHAIN');has('evidenceWorld','5 / 5 LINKED');has('evidenceWorld','uid+generationpresent');has('evidenceWorld','operationpresent');
nodes.grade.onclick();has('score','3/3');nodes.save.onclick();assert.equal(saved.length,1);nodes.export.onclick();
assert(h.includes('2026-12-14'));assert(h.includes('Use case: when to use this'));assert(h.includes('Day35:'));assert(h.includes('Day42:'));
assert(h.includes('local JavaScript teaching world'));assert(h.includes('buttons replay that execution'));
assert.equal(L.questions.length,3);assert.equal(L.written_questions.length,2);assert.equal(L.walkthrough.frames.length,4);
assert.deepEqual(L.walkthrough.frames.at(-1).state.decision,L.walkthrough.expect.decision);
for(const [,href] of h.matchAll(/href="([^"]+)"/g))if(!href.startsWith('http')&&!href.startsWith('#'))assert(fs.existsSync(path.resolve(__dirname,href)),L.slug+' missing '+href);
const state=JSON.parse(fs.readFileSync(path.join(__dirname,'../study-state.json'))),day=state.days.find(x=>x.number===81);
assert.equal(state.days.filter(x=>x.generation_key==='2026-12-14').length,1);
assert.equal(state.last_generated_day,81);
assert.deepEqual(day.lesson_slugs,['distinguished-engineer']);
assert.deepEqual(day.review_keys,['Day35/distinguished-engineer+14','Day42/distinguished-engineer+7']);
assert(fs.readFileSync(path.join(__dirname,'index.html'),'utf8').includes('1 lesson. 15 minutes.'));
assert.equal(JSON.parse(fs.readFileSync(path.join(__dirname,'../certification-plan.json'))).coverage.at(-1).lesson,'Day60/data-engineering');
console.log('PASS Day81 cross-layer audit-evidence world, recorded trace, scoring, save/export, links, one-track policy, track-qualified review state, and paused certification state');
