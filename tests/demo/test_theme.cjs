const test = require('node:test');
const assert = require('node:assert/strict');
const { resolvedTheme, attachTheme } = require('../../apps/synthetic_demo/web/theme.js');

test('resolves explicit and system preferences', () => {
  assert.equal(resolvedTheme('system', true), 'dark');
  assert.equal(resolvedTheme('system', false), 'light');
  assert.equal(resolvedTheme('light', true), 'light');
  assert.equal(resolvedTheme('dark', false), 'dark');
});

test('OS changes affect only system mode; changes dispatch repaint events', () => {
  const handlers = {};
  const select = { value: '', addEventListener: (name, fn) => { handlers[name] = fn; } };
  const media = { matches: true, addEventListener: (name, fn) => { handlers.os = fn; } };
  const events = [];
  const document = { documentElement: { dataset: {} }, getElementById: () => select };
  const window = { document, matchMedia: () => media, CustomEvent: class { constructor(type, init) { this.type = type; this.detail = init.detail; } }, dispatchEvent: event => events.push(event) };
  attachTheme(window);
  assert.equal(document.documentElement.dataset.theme, 'dark');
  media.matches = false; handlers.os();
  assert.equal(document.documentElement.dataset.theme, 'light');
  select.value = 'dark'; handlers.change();
  media.matches = true; handlers.os(); media.matches = false; handlers.os();
  assert.equal(document.documentElement.dataset.theme, 'dark');
  select.value = 'light'; handlers.change();
  media.matches = true; handlers.os();
  assert.equal(document.documentElement.dataset.theme, 'light');
  select.value = 'system'; handlers.change();
  assert.equal(document.documentElement.dataset.theme, 'dark');
  assert.deepEqual(events.map(event => event.detail.theme), ['dark', 'light', 'dark', 'light', 'dark']);
  assert.ok(events.every(event => event.type === 'trama-theme-change'));
});

test('missing controls and system preference remain usable', () => {
  const document = { documentElement: { dataset: {} }, getElementById: () => null };
  attachTheme({ document });
  assert.equal(document.documentElement.dataset.theme, 'light');
  assert.equal(attachTheme({}), null);
});

test('repeated attachment registers each listener only once', () => {
  let selectListeners = 0;
  let mediaListeners = 0;
  const select = { addEventListener: () => { selectListeners++; } };
  const media = { matches: false, addEventListener: () => { mediaListeners++; } };
  const document = { documentElement: { dataset: {} }, getElementById: () => select };
  const window = { document, matchMedia: () => media };
  assert.equal(attachTheme(window), attachTheme(window));
  assert.equal(selectListeners, 1);
  assert.equal(mediaListeners, 1);
});
