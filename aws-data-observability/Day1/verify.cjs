#!/usr/bin/env node
/**
 * Verification script for aws-data-observability/Day1.
 * Validates HTML structure, embedded JS syntax & simulation outputs, quiz answer keys, and relative links.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const dir = __dirname;
const rootDir = path.resolve(dir, '..');
const html = fs.readFileSync(path.join(dir, 'lesson.html'), 'utf8');
const md = fs.readFileSync(path.join(dir, 'lesson.md'), 'utf8');
const state = JSON.parse(fs.readFileSync(path.join(rootDir, 'state.json'), 'utf8'));

// 1. Check required files & links
assert.ok(fs.existsSync(path.join(dir, 'example.py')), 'example.py must exist');
assert.ok(fs.existsSync(path.join(rootDir, 'index.html')), 'hub index.html must exist');
assert.ok(!/https?:\/\/cdn\.|unpkg\.com|jsdelivr\.net/i.test(html), 'lesson.html must be offline-standalone with no CDN scripts');
assert.ok(html.includes('href="../index.html"'), 'lesson.html should link back to hub');
assert.ok(html.includes('href="./lesson.md"'), 'lesson.html should link to Markdown companion');
assert.ok(md.includes('Reveal Answer Key'), 'lesson.md must include collapsible answer key');

// 2. Extract and run embedded script logic in a lightweight VM
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(scriptMatch, 'Embedded <script> block missing');

const elements = {
  scenarioSelect: { value: 'unit_bug_100x', addEventListener() {} },
  modeSelect: { value: 'wap_fail_closed', addEventListener() {} },
  metricsBox: { innerHTML: '' },
  diagramBox: { innerHTML: '' },
  rulesBox: { innerHTML: '' },
  explanationBox: { textContent: '' },
  stepCounter: { textContent: '' },
  codeTrace: { innerHTML: '' },
  traceState: { textContent: '' },
  prevStep: { addEventListener() {} },
  nextStep: { addEventListener() {} },
  resetStep: { addEventListener() {} },
  gradeBtn: { addEventListener() {} },
  resetQuizBtn: { addEventListener() {} },
  scoreReadout: { textContent: '' },
  fb0: { className: '', textContent: '' },
  fb1: { className: '', textContent: '' },
  fb2: { className: '', textContent: '' },
};

const sandbox = {
  document: {
    getElementById: (id) => elements[id],
    querySelector: () => null,
    querySelectorAll: () => [],
  },
  localStorage: { setItem() {} },
  console,
};

vm.createContext(sandbox);
vm.runInContext(scriptMatch[1], sandbox);

// 3. Assert simulation parity with example.py
const directBug = sandbox.runSimulation('unit_bug_100x', 'direct_append');
assert.equal(directBug.poisoned, true);
assert.equal(directBug.blast, 3);
assert.equal(directBug.mainSnap, 'snap_101');

const wapBug = sandbox.runSimulation('unit_bug_100x', 'wap_fail_closed');
assert.equal(wapBug.poisoned, false);
assert.equal(wapBug.blast, 0);
assert.equal(wapBug.mainSnap, 'snap_100');
assert.equal(wapBug.stale, true);

const wapHealthy = sandbox.runSimulation('healthy', 'wap_fail_closed');
assert.equal(wapHealthy.poisoned, false);
assert.equal(wapHealthy.mainSnap, 'snap_101');
assert.equal(wapHealthy.stale, false);

const quarNull = sandbox.runSimulation('upstream_null_drop', 'wap_quarantine');
assert.equal(quarNull.quarantined, 3792);
assert.equal(quarNull.blast, 1);

const quarCliff = sandbox.runSimulation('volume_cliff', 'wap_quarantine');
assert.equal(quarCliff.mainSnap, 'snap_100');
assert.ok(quarCliff.fails.includes('ESCALATED_TO_FAIL_CLOSED'));

// 4. Verify state.json records Day 1
assert.ok(state.last_generated_day >= 1, 'last_generated_day must be at least 1');
assert.equal(state.days[0].number, 1);
assert.equal(state.days[0].folder, 'Day1');

console.log('Day1 verification passed: HTML, JS simulator, parity checks, links, and state.json are valid.');
