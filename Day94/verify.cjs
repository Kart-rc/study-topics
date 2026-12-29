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
const dates = state.days.filter(d => d.generation_key === '2026-12-29');
assert.equal(dates.length,1);
const [day] = dates;
assert.equal(state.last_generated_day,94);
assert.equal(day.number,94);
assert.deepEqual(day.lesson_slugs,['distinguished-engineer']);
assert.deepEqual(day.review_keys,['Day25/distinguished-engineer+30','Day52/distinguished-engineer+1']);
assert.equal(day.completion,'not_assessed');
assert.deepEqual(state.generation_cadence,{effective_on:'2026-12-29',weekdays:['TU','TH']});
assert.match(read('../index.html'),/Tuesday and Thursday at 18:50 America\/New_York/);
assert.match(read('index.html'),/1 lesson\. 15 minutes\./);
const nodes=Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(([,id])=>[id,node({value:''})]));
nodes.caseChoice.value='stale';
const ctx={document:{getElementById:id=>nodes[id],querySelector:()=>null,createElement:()=>node()},localStorage:{getItem:()=>null}};
extend(ctx,nodes,html);
vm.runInNewContext(html.match(/<script>([\s\S]*)<\/script>/)[1],ctx);
const replay=lesson.walkthrough.frames.at(-1).state;
for(const [scenario, result, warnings] of [
 ['stale','Wrong run',1], ['lost','Receipt missing',2], ['wrong','Wrong edge',1],
 ['late','Late readback',1],['fixed','Ready for operator',0],
]) {
  nodes.caseChoice.value=scenario;
  nodes.caseChoice.onchange();
  const markup=nodes.evidenceWorld.innerHTML;
  assert(markup.includes('<strong>'+result+'</strong>'));
  assert.equal(replay[scenario],result);
  assert.equal((markup.match(/class="gap"/g)||[]).length,warnings);
}
for(const key of day.review_keys) assert(html.includes('../'+key.split('+')[0]+'.html'));
assert.equal(lesson.questions.length,3);
assert.equal(lesson.written_questions.length,2);
console.log('PASS Day94 five lineage readback scenarios, recorded Python parity, review links, and cadence');
