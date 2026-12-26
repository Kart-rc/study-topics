const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {node,extend} = require('../scripts/trace-dom.cjs');
const read = p => fs.readFileSync(path.join(__dirname,p),'utf8');
const [lesson,...extra] = JSON.parse(read('lessons.json'));
assert.equal(extra.length,0);
const html = read('distinguished-engineer.html');
const state = JSON.parse(read('../study-state.json'));
const matches = state.days.filter(d => d.generation_key === '2026-12-26');
assert.equal(matches.length,1);
const [day] = matches;
assert.equal(state.last_generated_day,93);
assert.equal(day.number,93);
assert.deepEqual(day.lesson_slugs,['distinguished-engineer']);
assert.deepEqual(day.review_keys,['Day47/distinguished-engineer+7','Day50/distinguished-engineer+3']);
assert.equal(day.completion,'not_assessed');
assert.match(read('index.html'),/1 lesson\. 15 minutes\./);
const nodes=Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(([,id])=>[id,node({value:''})]));
nodes.lineageCase.value='runtime';
const ctx={document:{getElementById:id=>nodes[id],querySelector:()=>null,createElement:()=>node()},localStorage:{getItem:()=>null}};
extend(ctx,nodes,html);
vm.runInNewContext(html.match(/<script>([\s\S]*)<\/script>/)[1],ctx);
const markup=()=>nodes.lineageView.innerHTML;
const cases=[
 ['runtime',/HOLD/,/2 paths visible/,2],
 ['merged',/HOLD/,/4 unresolved of 4/,4],
 ['moved',/HOLD/,/1 unresolved of 4/,1],
 ['cleared',/GO FOR THIS INVENTORY/,/0 unresolved of 4/,0],
];
for(const [key,banner,count,unverified] of cases) {
  nodes.lineageCase.value=key;
  nodes.lineageCase.onchange();
  assert.match(markup(),banner);
  assert.match(markup(),count);
  assert.equal((markup().match(/class="open"/g)||[]).length,unverified);
  if(key==='runtime') assert.doesNotMatch(markup(),/Month-end control|Partner export/);
  if(key==='merged') assert.match(markup(),/Month-end control.*Field dependency in deployed SQL/);
  if(key==='moved') assert.match(markup(),/Partner export.*Unknown: no field evidence/);
  if(key==='cleared') assert.match(markup(),/Partner export.*Verified unaffected/);
}
const frames=lesson.walkthrough.frames;
assert.deepEqual([frames[1].state.remaining.length,frames[2].state.remaining.length,frames[3].state.remaining.length],[4,1,0]);
assert.equal(frames[3].state.held,false);
for(const key of day.review_keys) assert(html.includes('../'+key.split('+')[0]+'.html'));
assert.equal(lesson.questions.length,3);
assert.equal(lesson.written_questions.length,2);
console.log('PASS Day93 lineage evidence states, migration gate, Python parity, and reviews');
