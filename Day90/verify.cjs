const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { node, extend } = require('../scripts/trace-dom.cjs');

const read = p => fs.readFileSync(path.join(__dirname, p), 'utf8');
const [lesson] = JSON.parse(read('lessons.json'));
const html = read('distinguished-engineer.html');
const state = JSON.parse(read('../study-state.json'));
const day = state.days.find(d => d.number === 90);
assert.equal(state.last_generated_day, 90);
assert.equal(state.days.filter(d => d.generation_key === '2026-12-23').length, 1);
assert.deepEqual(day.lesson_slugs, ['distinguished-engineer']);
assert.deepEqual(day.review_keys, ['Day39/distinguished-engineer+14', 'Day46/distinguished-engineer+7']);
assert.equal(day.completion, 'not_assessed');
assert.match(read('index.html'), /1 lesson\. 15 minutes\./);
assert.match(read('../index.html'), /href="Day90\/index.html"/);

const nodes = Object.fromEntries([...html.matchAll(/id="(\w+)"/g)].map(([, id]) => [id, node({value: ''})]));
nodes.deliveryCase.value = 'healthy';
const ctx = {
  document: {getElementById: id => nodes[id], querySelector: () => null, createElement: () => node({})},
  localStorage: {getItem: () => null},
};
extend(ctx, nodes, html);
vm.runInNewContext(html.match(/<script>([\s\S]*)<\/script>/)[1], ctx);
const sequence = [
  ['healthy', /West<\/strong>on time at minute 7/, '3/3', '3/3', ['North','South','West']],
  ['missing', /West<\/strong>missing at minute 20/, '2/2', '2/3', ['North','South']],
  ['late', /West<\/strong>late at minute 14/, '3/3', '2/3', ['North','South']],
  ['fixed', /West<\/strong>on time at minute 9/, '3/3', '3/3', ['North','South','West']],
];
for (const [i, [key, west, jobs, delivery, expected]] of sequence.entries()) {
  nodes.deliveryCase.value = key;
  nodes.deliveryCase.onchange();
  const markup = nodes.deliveryWorld.innerHTML;
  assert.match(markup, west);
  assert(markup.includes('Job successes: '+jobs));
  assert(markup.includes('On-time consumer deliveries: '+delivery));
  assert.deepEqual(lesson.walkthrough.frames[i].state.ready, expected);
  assert.equal((markup.match(/class="deadline-dot/g) || []).length, key === 'missing' ? 2 : 3);
}
for (const key of day.review_keys) {
  const [topic] = key.split('+');
  assert(html.includes('../'+topic+'.html'));
}
assert.equal(JSON.parse(read('lessons.json')).length, 1);
assert.equal(lesson.questions.length, 3);
assert.equal(lesson.written_questions.length, 2);
assert.match(html, /local JavaScript/);
assert.match(html, /buttons replay that execution/);
console.log('PASS Day90: deadline timeline, four prediction cases, Python agreement, and manifest/review integrity');
