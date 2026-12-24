// Regression test: a report response for a previous session must not reappear
// after a new session is created, and download must stay disabled until the
// current session has its own report.
//
// Run: node test_report_session_reset.js

const assert = require('assert');
const fs = require('fs');
const path = require('path');

const code = fs.readFileSync(path.join(__dirname, 'app.js'), 'utf8');

function makeEl(id) {
  return {
    id,
    value: '',
    textContent: '',
    innerHTML: '',
    className: '',
    disabled: false,
    files: null,
    listeners: {},
    addEventListener(type, fn) {
      (this.listeners[type] ||= []).push(fn);
    },
  };
}

const elements = new Map();
const document = {
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  },
  addEventListener(type, fn) {
    (this.listeners[type] ||= []).push(fn);
  },
  listeners: {},
};

let sessionCount = 0;
function json(body) {
  return { ok: true, status: 200, json: async () => body, text: async () => JSON.stringify(body) };
}

global.fetch = async (url) => {
  const u = String(url);
  if (u.includes('/health')) {
    return json({ status: 'ok', version: '4.1.0', geofence_mode: 'test_bypass', vision_chain: [{ configured: true }] });
  }
  if (u.endsWith('/api/v1/sessions')) {
    sessionCount += 1;
    const sid = 'TEST-SESSION-' + sessionCount;
    return json({
      session_id: sid,
      user_role: 'eksper',
      default_report_level: 'L3',
      location_gate: { location_stamp: 'TEST_MODE_LOCATION_UNVERIFIED' },
    });
  }
  if (u.includes('/report')) {
    const match = u.match(/\/sessions\/([^/]+)\/report/);
    const sid = match ? match[1] : 'unknown';
    const delay = sid === 'TEST-SESSION-1' ? 2000 : 50;
    await new Promise((resolve) => setTimeout(resolve, delay));
    return json({
      session_id: sid,
      target_lang: 'eksper',
      level: 'L3',
      narration_model: 'test',
      session_user_role: 'eksper',
      report_markdown: 'REPORT-' + sid,
      narrated_markdown: 'REPORT-' + sid,
    });
  }
  return json({ status: 'ok' });
};

global.window = {
  location: { protocol: 'http:', port: '8080', origin: 'http://mock' },
  matchMedia: () => ({ matches: false }),
};
global.document = document;
global.window.document = document;

// The app is an IIFE that keeps its state private. This harness loads the
// local first-party app.js in a controlled Node context with stubbed DOM/fetch;
// the evaluated source is repository code, not user input.
eval(code);

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function submit(address) {
  document.getElementById('addrInput').value = address;
  document.getElementById('sessionForm').listeners.submit[0]({ preventDefault() {} });
}

function generateReport() {
  document.getElementById('generateAiReportBtn').listeners.click[0]();
}

function state() {
  return {
    session: document.getElementById('sessionIdBadge').textContent,
    report: document.getElementById('reportOutputBox').textContent,
    downloadDisabled: document.getElementById('downloadReportBtn').disabled,
    meta: document.getElementById('reportMetaLine').textContent,
  };
}

(async () => {
  document.listeners.DOMContentLoaded.forEach((fn) => fn({}));
  await sleep(100);

  submit('Test Daire 1');
  await sleep(200);
  assert.strictEqual(state().session, 'TEST-SESSION-1');
  assert.strictEqual(state().downloadDisabled, true);

  generateReport();
  await sleep(2300);
  assert.strictEqual(state().report, 'REPORT-TEST-SESSION-1');
  assert.strictEqual(state().downloadDisabled, false);

  submit('Test Daire 2');
  await sleep(300);
  assert.strictEqual(state().session, 'TEST-SESSION-2');
  assert.strictEqual(state().downloadDisabled, true);
  assert.ok(!state().report.startsWith('REPORT-TEST-SESSION-1'));

  await sleep(2300);
  assert.strictEqual(state().session, 'TEST-SESSION-2');
  assert.strictEqual(state().downloadDisabled, true);
  assert.ok(!state().report.startsWith('REPORT-TEST-SESSION-1'));

  generateReport();
  await sleep(250);
  assert.strictEqual(state().report, 'REPORT-TEST-SESSION-2');
  assert.strictEqual(state().downloadDisabled, false);

  console.log('PASS: session-scoped report reset and stale response suppression');
})().catch((error) => {
  console.error(error);
  process.exit(1);
});