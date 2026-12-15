// Semantic checks for the Day82 one-track teaching world. Native layout remains a browser concern.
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
has('capWorld','A PORTAL IS NOT YET A PLATFORM');has('capWorld','teams served0 / 3');has('capWorld','needs served0 / 11');has('capWorld','EMR batch');
nodes.capCase.value='bundle';nodes.capCase.onchange();has('capWorld','ONE JOURNEY WORKS; TWO TEAMS WAIT');has('capWorld','teams served1 / 3');has('capWorld','needs served4 / 11');has('capWorld','Kafka EKS');
nodes.capCase.value='loose';nodes.capCase.onchange();has('capWorld','CAPABILITIES FIT; INTEGRATION MOVES TO TEAMS');has('capWorld','teams served3 / 3');has('capWorld','needs served11 / 11');has('capWorld','bespoke bridges3');has('capWorld','resource IDnot shared');
nodes.capCase.value='graph';nodes.capCase.onchange();has('capWorld','PROGRESSIVE ADOPTION WITH COHESION');has('capWorld','teams served3 / 3');has('capWorld','needs served11 / 11');has('capWorld','bespoke bridges0');has('capWorld','owner + lifecycleshared');has('capWorld','change + auditshared');
nodes.grade.onclick();has('score','3/3');nodes.save.onclick();assert.equal(saved.length,1);nodes.export.onclick();
assert(h.includes('2026-12-15'));assert(h.includes('Use case: when to use this'));assert(h.includes('Day20:'));assert(h.includes('Day46:'));
assert(h.includes('local JavaScript teaching world'));assert(h.includes('buttons replay that execution'));
assert.equal(L.questions.length,3);assert.equal(L.written_questions.length,2);assert.equal(L.walkthrough.frames.length,4);
assert.deepEqual(L.walkthrough.frames.at(-1).state.decision,L.walkthrough.expect.decision);
for(const [,href] of h.matchAll(/href="([^"]+)"/g))if(!href.startsWith('http')&&!href.startsWith('#'))assert(fs.existsSync(path.resolve(__dirname,href)),L.slug+' missing '+href);
const state=JSON.parse(fs.readFileSync(path.join(__dirname,'../study-state.json'))),day=state.days.find(x=>x.number===82);
assert.equal(state.days.filter(x=>x.generation_key==='2026-12-15').length,1);
assert.equal(state.last_generated_day,82);
assert.deepEqual(day.lesson_slugs,['distinguished-engineer']);
assert.deepEqual(day.review_keys,['Day20/distinguished-engineer+30','Day46/distinguished-engineer+3']);
assert(fs.readFileSync(path.join(__dirname,'index.html'),'utf8').includes('1 lesson. 15 minutes.'));
assert.equal(JSON.parse(fs.readFileSync(path.join(__dirname,'../certification-plan.json'))).coverage.at(-1).lesson,'Day60/data-engineering');
console.log('PASS Day82 capability-graph world, recorded trace, scoring, save/export, links, one-track policy, track-qualified review state, and paused certification state');
