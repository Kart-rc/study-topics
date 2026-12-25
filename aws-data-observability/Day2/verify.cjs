#!/usr/bin/env node
/**
 * Verification script for aws-data-observability/Day2.
 * Validates HTML structure, embedded JS syntax & simulation outputs, quiz answer keys, links, and state.json.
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
  stateSelect: { value: 'uncompacted_streaming', addEventListener() {} },
  querySelect: { value: 'point_lookup', addEventListener() {} },
  concurrencyRange: { value: '1', addEventListener() {} },
  concurrencyLabel: { textContent: '' },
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

// 3. Assert simulation parity with example.py
// Test 1: Uncompacted point lookup at concurrency 1
const uncompPoint = sandbox.runSimulation('uncompacted_streaming', 'point_lookup', 1);
assert.equal(uncompPoint.manifestsTotal, 80);
assert.equal(uncompPoint.manifestsRead, 20);
assert.equal(uncompPoint.dataFilesRead, 40);
assert.equal(uncompPoint.bytesScannedMb, 600);
assert.equal(uncompPoint.s3503Throttled, false);

// Test 2: Uncompacted point lookup under concurrency 20 (S3 503 throttling triggered)
const uncompPointC20 = sandbox.runSimulation('uncompacted_streaming', 'point_lookup', 20);
assert.equal(uncompPointC20.totalMetadataGets, 400);
assert.equal(uncompPointC20.s3503Throttled, true);
assert.ok(uncompPointC20.planningLatencyMs > 1000);

// Test 3: Data compacted only (the trap!)
const dataOnlyPoint = sandbox.runSimulation('data_compacted_only', 'point_lookup', 1);
assert.equal(dataOnlyPoint.manifestsTotal, 80);
assert.equal(dataOnlyPoint.manifestsRead, 20); // Still 20 manifests!
assert.equal(dataOnlyPoint.dataFilesRead, 2);  // Files reduced to 2
assert.equal(dataOnlyPoint.bytesScannedMb, 600);

// Test 4: Fully compacted point lookup
const fullyCompPoint = sandbox.runSimulation('fully_compacted', 'point_lookup', 1);
assert.equal(fullyCompPoint.manifestsTotal, 4);
assert.equal(fullyCompPoint.manifestsRead, 1);
assert.equal(fullyCompPoint.dataFilesRead, 1);
assert.equal(fullyCompPoint.bytesScannedMb, 300);
assert.equal(fullyCompPoint.manifestPruningPct, 75);

// Test 5: Fully compacted under concurrency 20 (immune to 503 throttles)
const fullyCompPointC20 = sandbox.runSimulation('fully_compacted', 'point_lookup', 20);
assert.equal(fullyCompPointC20.totalMetadataGets, 20);
assert.equal(fullyCompPointC20.s3503Throttled, false);
assert.ok(fullyCompPointC20.planningLatencyMs < 100);

// Test 6: Partition range query
const fullyCompRange = sandbox.runSimulation('fully_compacted', 'partition_range', 1);
assert.equal(fullyCompRange.manifestsRead, 2);
assert.equal(fullyCompRange.dataFilesRead, 4);
assert.equal(fullyCompRange.bytesScannedMb, 1200);

// Test 7: Full table scan
const fullyCompFull = sandbox.runSimulation('fully_compacted', 'full_scan', 1);
assert.equal(fullyCompFull.manifestsRead, 4);
assert.equal(fullyCompFull.dataFilesRead, 8);
assert.equal(fullyCompFull.bytesScannedMb, 2400);

// 4. Verify state.json records Day 2
assert.ok(state.last_generated_day >= 2, 'last_generated_day must be at least 2');
const day2 = state.days.find(d => d.number === 2);
assert.ok(day2, 'Day 2 entry must exist in state.json');
assert.equal(day2.folder, 'Day2');
assert.equal(day2.date, '2026-12-24');
assert.equal(day2.pillar, 'aws-data-platform');
assert.ok(day2.review_keys.includes('day1-wap-circuit-breaker'), 'Day 2 must include day1-wap-circuit-breaker spaced review key');

console.log('Day2 verification passed: HTML, JS simulator, parity checks, links, and state.json are valid.');
