#!/usr/bin/env node
/**
 * Verification script for aws-data-observability/Day4.
 * Validates HTML structure, embedded JS simulation parity with example.py, quiz answer keys, links, and state.json.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const dir = __dirname;
const rootDir = path.resolve(dir, '..');
const html = fs.readFileSync(path.join(dir, 'lesson.html'), 'utf8');
const md = fs.readFileSync(path.join(dir, 'lesson.md'), 'utf8');

// 1. Check required files & links
assert.ok(fs.existsSync(path.join(dir, 'example.py')), 'example.py must exist');
assert.ok(fs.existsSync(path.join(dir, 'lesson.md')), 'lesson.md must exist');
assert.ok(fs.existsSync(path.join(dir, 'lesson.html')), 'lesson.html must exist');
assert.ok(fs.existsSync(path.join(rootDir, 'index.html')), 'hub index.html must exist');
assert.ok(fs.existsSync(path.join(rootDir, 'state.json')), 'state.json must exist');

assert.ok(!/https?:\/\/cdn\.|unpkg\.com|jsdelivr\.net/i.test(html), 'lesson.html must be offline-standalone with no CDN scripts');
assert.ok(html.includes('href="../index.html"'), 'lesson.html should link back to hub');
assert.ok(html.includes('href="./lesson.md"'), 'lesson.html should link to Markdown companion');
assert.ok(md.includes('Reveal Answer Key'), 'lesson.md must include collapsible answer key');
assert.ok(md.includes('day1-wap-circuit-breaker'), 'lesson.md must reference Day 1 spaced review key');
assert.ok(md.includes('day3-data-contracts'), 'lesson.md must reference Day 3 spaced review key');

// 2. Extract and run embedded script logic in a lightweight VM
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(scriptMatch, 'Embedded <script> block missing');

const elements = {
  modeSelect: { value: 'STAFF_EMF_BOUNDED', addEventListener() {} },
  eventsRange: { value: '20000', addEventListener() {} },
  eventsLabel: { textContent: '' },
  customersRange: { value: '2000', addEventListener() {} },
  customersLabel: { textContent: '' },
  tablesSelect: { value: '10', addEventListener() {} },
  metricsBox: { innerHTML: '' },
  diagramBox: { innerHTML: '' },
  rulesBox: { innerHTML: '' },
  explanationBox: { textContent: '' },
  stepCounter: { textContent: '' },
  codeTrace: { textContent: '' },
  traceState: { textContent: '' },
  prevStep: { addEventListener() {} },
  nextStep: { addEventListener() {} },
  resetStep: { addEventListener() {} },
  gradeBtn: { addEventListener() {} },
  resetQuizBtn: { addEventListener() {} },
  scoreReadout: { textContent: '', style: {} },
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
  localStorage: { setItem() {}, getItem() { return null; }, removeItem() {} },
  console,
  Math,
  Number,
  parseFloat,
  parseInt,
};

vm.createContext(sandbox);
vm.runInContext(scriptMatch[1], sandbox);

// 3. Test parity with example.py simulation logic
const workload = {
  events_per_sec: 20000,
  total_events: 100000,
  num_customers: 2000,
  num_tables: 10,
  num_stages: 3,
  batch_size: 100,
  avg_event_bytes: 400
};

// Mode 1: Sync PutMetricData
const rSync = sandbox.runSimulation('SYNC_PUT_METRIC_DATA', workload);
assert.equal(rSync.status, 'CRITICAL_FAIL');
assert.equal(rSync.uniqueMetricSeriesCreated, 180000);
assert.equal(rSync.monthlyCustomMetricCostUsd, 20000.00);
assert.ok(rSync.pipelineLatencyOverheadMs > 10000, 'Synchronous PutMetricData must add massive latency');
assert.ok(rSync.throttledCalls > 0, '150 TPS rate limit must be exceeded');

// Mode 2: Naive EMF Unbounded
const rNaive = sandbox.runSimulation('NAIVE_EMF_UNBOUNDED', workload);
assert.equal(rNaive.status, 'COST_DISASTER');
assert.equal(rNaive.uniqueMetricSeriesCreated, 180000);
assert.equal(rNaive.monthlyCustomMetricCostUsd, 20000.00);
assert.ok(rNaive.pipelineLatencyOverheadMs < 100, 'EMF emission must be non-blocking');

// Mode 3: Staff Bounded EMF
const rStaff = sandbox.runSimulation('STAFF_EMF_BOUNDED', workload);
assert.equal(rStaff.status, 'PRODUCTION_OPTIMAL');
assert.equal(rStaff.uniqueMetricSeriesCreated, 12);
assert.equal(rStaff.monthlyCustomMetricCostUsd, 3.60);
assert.equal(rStaff.highCardinalityDrilldownAvailable, true);
assert.ok(rStaff.pipelineLatencyOverheadMs < 100, 'EMF latency overhead must be minimal');
assert.ok(rStaff.totalMonthlyObservabilityUsd < 200.00, 'Total bill must be bounded and predictable');

// Mode 4: Staff EMF with Cardinality Circuit Breaker
const rBreaker = sandbox.runSimulation('STAFF_EMF_BREAKER', workload, 15);
assert.equal(rBreaker.status, 'RESILIENT_GUARDED');
assert.equal(rBreaker.uniqueMetricSeriesCreated, 60);
assert.equal(rBreaker.monthlyCustomMetricCostUsd, 18.00);

// 4. Verify Quiz Integrity
assert.equal(sandbox.CORRECT_ANSWERS.length, 3, 'Must have 3 scenario questions');
assert.equal(sandbox.CORRECT_ANSWERS[0], 1);
assert.equal(sandbox.CORRECT_ANSWERS[1], 2);
assert.equal(sandbox.CORRECT_ANSWERS[2], 1);
assert.equal(sandbox.FEEDBACKS.length, 3, 'Feedbacks array must match questions count');

// 5. Verify State JSON
const state = JSON.parse(fs.readFileSync(path.join(rootDir, 'state.json'), 'utf8'));
const day4 = state.days.find(d => d.number === 4);
if (day4) {
  assert.equal(day4.folder, 'Day4');
  assert.equal(day4.date, '2026-12-30');
  assert.equal(day4.pillar, 'tooling-instrumentation');
  assert.ok(day4.review_keys.includes('day1-wap-circuit-breaker'));
  assert.ok(day4.review_keys.includes('day3-data-contracts'));
  assert.equal(day4.status, 'generated');
}

console.log('✓ All Day 4 verification checks passed successfully.');
