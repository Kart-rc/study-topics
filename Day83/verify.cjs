// Semantic checks for the Day83 deletion-graph teaching world. Native layout remains a browser concern.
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
has('delWorld','DELETE STATEMENT COMPLETE; REQUEST INCOMPLETE');has('delWorld','accounted nodes1 / 6');has('delWorld','unresolved nodes5');has('delWorld','serving rowremoved');has('delWorld','backup copyunresolved');
nodes.delCase.value='marker';nodes.delCase.onchange();has('delWorld','404 IS NOT ERASURE');has('delWorld','accounted nodes2 / 6');has('delWorld','S3 current keyhidden now');has('delWorld','S3 prior versionunresolved');
nodes.delCase.value='maintenance';nodes.delCase.onchange();has('delWorld','CLEANUP SCHEDULED; BACKUP UNACCOUNTED');has('delWorld','accounted nodes5 / 6');has('delWorld','scheduled / retained3');has('delWorld','Kafka compacted keycleanup scheduled');
nodes.delCase.value='contract';nodes.delCase.onchange();has('delWorld','EVERY COPY HAS A DISPOSITION');has('delWorld','accounted nodes6 / 6');has('delWorld','unresolved nodes0');has('delWorld','backup copyretained to Jan 15');has('delWorld','not yet physically purged');
nodes.grade.onclick();has('score','3/3');nodes.save.onclick();assert.equal(saved.length,1);nodes.export.onclick();
assert(h.includes('2026-12-16'));assert(h.includes('Use case: when to use this'));assert(h.includes('Day36:'));assert(h.includes('Day43:'));
assert(h.includes('local JavaScript teaching world'));assert(h.includes('buttons replay that execution'));assert(h.includes('viewBox="0 0 700 360"'));
assert.equal(L.questions.length,3);assert.equal(L.written_questions.length,2);assert.equal(L.walkthrough.frames.length,4);
assert.deepEqual(L.walkthrough.frames.at(-1).state.decision,L.walkthrough.expect.decision);
assert.equal(L.walkthrough.frames.at(-1).state.decision.contract.claim,'accountable_not_physically_purged');
for(const [,href] of h.matchAll(/href="([^"]+)"/g))if(!href.startsWith('http')&&!href.startsWith('#'))assert(fs.existsSync(path.resolve(__dirname,href)),L.slug+' missing '+href);
const state=JSON.parse(fs.readFileSync(path.join(__dirname,'../study-state.json'))),day=state.days.find(x=>x.number===83);
assert.equal(state.days.filter(x=>x.generation_key==='2026-12-16').length,1);
assert.equal(state.last_generated_day,83);
assert.deepEqual(day.lesson_slugs,['distinguished-engineer']);
assert.deepEqual(day.review_keys,['Day36/distinguished-engineer+14','Day43/distinguished-engineer+7']);
assert(fs.readFileSync(path.join(__dirname,'index.html'),'utf8').includes('1 lesson. 15 minutes.'));
assert.equal(JSON.parse(fs.readFileSync(path.join(__dirname,'../certification-plan.json'))).coverage.at(-1).lesson,'Day60/data-engineering');
console.log('PASS Day83 deletion graph, four dispositions, recorded trace, scoring, save/export, links, one-track policy, track-qualified review state, and paused certification state');
