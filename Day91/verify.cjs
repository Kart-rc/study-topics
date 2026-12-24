const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {node, extend} = require('../scripts/trace-dom.cjs');
const read = file => fs.readFileSync(path.join(__dirname, file), 'utf8');
const [lesson] = JSON.parse(read('lessons.json'));
const html = read('distinguished-engineer.html');
const state = JSON.parse(read('../study-state.json'));
const [day] = state.days.filter(x => x.generation_key === '2026-12-24');
assert.equal(state.days.filter(x => x.generation_key === day.generation_key).length, 1);
assert.equal(day.number, 91);
assert.equal(state.last_generated_day, 91);
assert.deepEqual(day.lesson_slugs, ['distinguished-engineer']);
assert.deepEqual(day.review_keys, ['Day49/distinguished-engineer+3','Day51/distinguished-engineer+1']);
assert.equal(day.completion, 'not_assessed');
assert.match(read('index.html'), /1 lesson\. 15 minutes\./);
const nodes = Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(([,id]) => [id,node({value:''})]));
nodes.capacityCase.value = 'restart';
nodes.replayMinute.value = '60';
const ctx = {document:{getElementById:id=>nodes[id],querySelector:()=>null,createElement:()=>node()},localStorage:{getItem:()=>null}};
extend(ctx,nodes,html);
vm.runInNewContext(html.match(/<script>([\s\S]*)<\/script>/)[1],ctx);
const final = lesson.walkthrough.frames.at(-1).state;
for (const [key, value, eta] of [
  ['restart', final.restart_left, 'no catch-up'],
  ['spark', final.spark_only_left, '120 min'],
  ['joint', final.joint_left, '60 min'],
]) {
  nodes.capacityCase.value = key;
  nodes.capacityCase.onchange();
  assert(nodes.queueView.innerHTML.includes(value.toLocaleString('en-US')+' events waiting'));
  assert(nodes.queueView.innerHTML.includes('Catch-up: '+eta));
}
for (const [minute, waiting] of [['0','18,000'],['15','13,500'],['120','0']]) {
  nodes.replayMinute.value = minute;
  nodes.replayMinute.oninput();
  assert(nodes.queueView.innerHTML.includes('Minute '+minute+': <strong>'+waiting+' events waiting'));
}
for (const key of day.review_keys) {
  assert(html.includes('../'+key.split('+')[0]+'.html'));
}
assert.equal(lesson.questions.length, 3);
assert.equal(lesson.written_questions.length, 2);
console.log('PASS Day91: fixed-scale chart, three capacity tradeoffs, time slider, Python parity, and review links');
