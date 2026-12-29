#!/usr/bin/env node
/**
 * Verification script for aws-data-observability/Day3.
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
  scenarioSelect: { value: 'add_optional_field', addEventListener() {} },
  runtimeModeSelect: { value: 'staff_circuit_breaker', addEventListener() {} },
  errorRateRange: { value: '8', addEventListener() {} },
  errorRateLabel: { textContent: '' },
  thresholdRange: { value: '2.0', addEventListener() {} },
  thresholdLabel: { textContent: '' },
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
  fb3: { className: '', textContent: '' },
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

// 3. Assert PR Gate parity with example.py
// Scenario 1: Add optional field (safe)
const p1 = sandbox.evaluatePrGate('add_optional_field');
assert.equal(p1.ciDecision, 'PASS');
assert.equal(p1.isBackwardCompatible, true);
assert.equal(p1.violations.length, 0);

// Scenario 2: Add required field without default (breaking)
const p2 = sandbox.evaluatePrGate('add_required_field_no_default');
assert.equal(p2.ciDecision, 'REJECT');
assert.equal(p2.isBackwardCompatible, false);
assert.equal(p2.violations.length, 1);
assert.equal(p2.blastRadiusServices.length, 3);

// Scenario 3: Drop field unannounced (breaking)
const p3 = sandbox.evaluatePrGate('drop_field_unannounced');
assert.equal(p3.ciDecision, 'REJECT');
assert.equal(p3.violations.length, 1);

// Scenario 4: Drop tombstoned field expired (approved breaking)
const p4 = sandbox.evaluatePrGate('drop_field_tombstoned_expired');
assert.equal(p4.ciDecision, 'PASS');
assert.equal(p4.violations.length, 0);

// Scenario 5: Type mutation float to string (breaking)
const p5 = sandbox.evaluatePrGate('type_mutation_float_to_string');
assert.equal(p5.ciDecision, 'REJECT');
assert.equal(p5.blastRadiusServices.length, 4);

// Scenario 6: Rename field without alias (breaking)
const p6 = sandbox.evaluatePrGate('rename_field_without_alias');
assert.equal(p6.ciDecision, 'REJECT');
assert.equal(p6.blastRadiusServices.length, 3);

// 4. Assert Runtime Simulation parity with example.py
// Test 1: Naive pass-through with 8% errors (downstream crash, data platform paged)
const simNaive = sandbox.runSimulation('add_optional_field', 'naive_pass_through', 8.0, 2.0);
assert.equal(simNaive.recordsPublished, 10000);
assert.equal(simNaive.recordsQuarantined, 0);
assert.equal(simNaive.lakehouseCorrupted, true);
assert.equal(simNaive.downstreamStatus, 'FATAL_PIPELINE_CRASH');
assert.equal(simNaive.alertTarget, 'data_platform_oncall');
assert.equal(simNaive.estimatedMttrMinutes, 240);

// Test 2: Silent quarantine with 8% errors (silent revenue loss, zero alerts)
const simSilent = sandbox.runSimulation('add_optional_field', 'silent_quarantine', 8.0, 2.0);
assert.equal(simSilent.recordsPublished, 9200);
assert.equal(simSilent.recordsQuarantined, 800);
assert.equal(simSilent.quarantineRatePct, 8.0);
assert.equal(simSilent.circuitBreakerTripped, false);
assert.equal(simSilent.lakehouseCorrupted, false);
assert.equal(simSilent.downstreamStatus, 'SILENT_DATA_CORRUPTION');
assert.equal(simSilent.alertTarget, 'none');
assert.equal(simSilent.estimatedMttrMinutes, 720);

// Test 3: Staff circuit breaker with 8% errors (> 2% threshold, fails closed, producer paged)
const simBreaker = sandbox.runSimulation('add_optional_field', 'staff_circuit_breaker', 8.0, 2.0);
assert.equal(simBreaker.recordsPublished, 0);
assert.equal(simBreaker.recordsQuarantined, 800);
assert.equal(simBreaker.circuitBreakerTripped, true);
assert.equal(simBreaker.downstreamStatus, 'BLOCKED_FAIL_CLOSED');
assert.equal(simBreaker.alertTarget, 'producer_service_oncall');
assert.equal(simBreaker.estimatedMttrMinutes, 15);

// Test 4: Staff circuit breaker with 1% errors (<= 2% threshold, partial clean publish, warning)
const simSub = sandbox.runSimulation('add_optional_field', 'staff_circuit_breaker', 1.0, 2.0);
assert.equal(simSub.recordsPublished, 9900);
assert.equal(simSub.recordsQuarantined, 100);
assert.equal(simSub.circuitBreakerTripped, false);
assert.equal(simSub.downstreamStatus, 'PARTIAL_DEGRADED');
assert.equal(simSub.alertTarget, 'producer_slack_warning');
assert.equal(simSub.estimatedMttrMinutes, 30);

// Test 5: Clean ingestion (0% error)
const simClean = sandbox.runSimulation('add_optional_field', 'staff_circuit_breaker', 0.0, 2.0);
assert.equal(simClean.recordsPublished, 10000);
assert.equal(simClean.recordsQuarantined, 0);
assert.equal(simClean.downstreamStatus, 'HEALTHY');
assert.equal(simClean.circuitBreakerTripped, false);
assert.equal(simClean.alertTarget, 'none');

// 5. Verify state.json records Day 3
assert.ok(state.last_generated_day >= 3, 'last_generated_day must be at least 3');
const day3 = state.days.find(d => d.number === 3);
assert.ok(day3, 'Day 3 entry must exist in state.json');
assert.equal(day3.folder, 'Day3');
assert.equal(day3.date, '2026-12-28');
assert.equal(day3.pillar, 'staff-judgment');
assert.ok(day3.review_keys.includes('day2-manifest-compaction'), 'Day 3 must include day2-manifest-compaction spaced review key');
assert.ok(day3.review_keys.includes('day1-wap-circuit-breaker'), 'Day 3 must include day1-wap-circuit-breaker spaced review key');

console.log('Day 3 verification passed: HTML, JS simulator, parity checks, links, and state.json are valid.');
