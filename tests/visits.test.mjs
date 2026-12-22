import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { Script } from 'node:vm';

const script = new Script(readFileSync(new URL('../static/visits.js', import.meta.url), 'utf8'));
const page = '/experiments/article.html';
const exclude = 'romescape:exclude-views:v1';

function browser({ origin = 'https://romescape.github.io', dataset = {}, navigator = {},
                   hidden = false, iframe = false, owner = false, blocked = false } = {}) {
  const requests = [];
  const location = new URL(page + '?secret=private-query#private-fragment', origin);
  const document = Object.assign(new EventTarget(), {
    currentScript: { dataset: { account: 'sample-lab', page, ...dataset } },
    title: 'private-title', referrer: 'https://example.org/private-referrer', location,
    hidden, visibilityState: hidden ? 'hidden' : 'visible',
  });
  const storage = { [exclude]: owner ? '1' : null, getItem(key) { return this[key] ?? null; } };
  const sandbox = {
    document, location, navigator, URL, URLSearchParams,
    get localStorage() {
      if (blocked) throw new Error('Storage unavailable');
      return storage;
    },
    async fetch(url, options = {}) {
      requests.push({ url: new URL(url), options });
      return { ok: true };
    },
  };
  sandbox.window = sandbox.self = sandbox;
  sandbox.top = iframe ? {} : sandbox;
  script.runInNewContext(sandbox, { timeout: 1000 });
  return {
    requests,
    visible(value) {
      document.hidden = !value;
      document.visibilityState = value ? 'visible' : 'hidden';
      document.dispatchEvent(new Event('visibilitychange'));
    },
  };
}

test('sends the canonical path to the configured account without identifying fields', () => {
  const { requests } = browser();
  assert.equal(requests.length, 1);
  const [{ url, options }] = requests;
  assert.equal(url.origin + url.pathname, 'https://sample-lab.goatcounter.com/count');
  assert.equal(options.method ?? 'GET', 'GET');
  assert.equal(options.credentials, 'omit');
  assert.equal(options.referrerPolicy, 'no-referrer');
  assert.deepEqual(url.searchParams.getAll('p'), [page]);
  assert.equal(url.hash, '');
  assert.doesNotMatch(url.searchParams.toString(), /private-/);
  for (const key of ['t', 'title', 'uid', 'user_id', 'r', 'referrer']) {
    assert.ok(!url.searchParams.get(key), key);
  }
});

test('counts a hidden page only once, on first display', () => {
  const { requests, visible } = browser({ hidden: true });
  assert.equal(requests.length, 0);
  visible(true);
  assert.equal(requests.length, 1);
  visible(false);
  visible(true);
  assert.equal(requests.length, 1);
});

test('skips excluded or ineligible visits even after a visibility change', () => {
  for (const config of [
    { owner: true }, { blocked: true }, { iframe: true },
    { navigator: { doNotTrack: '1' } }, { navigator: { globalPrivacyControl: true } },
    { navigator: { webdriver: true } }, { dataset: { account: undefined } },
    { dataset: { page: undefined } }, { origin: 'http://localhost:8000' },
    { origin: 'http://romescape.github.io' }, { origin: 'https://romescape.github.io.example.org' },
  ]) {
    const { requests, visible } = browser(config);
    visible(false);
    visible(true);
    assert.equal(requests.length, 0, JSON.stringify(config, (_, v) => v ?? null));
  }
});

test('settings save and restore the browser preference without reporting a visit', () => {
  const store = new Map();
  const button = Object.assign(new EventTarget(), {disabled: true});
  const status = {};
  const scope = {
    document: {
      currentScript: {dataset: {settings: 'browser'}},
      getElementById: id => id === 'visit-toggle' ? button : status,
    },
    window: new EventTarget(), navigator: {},
    localStorage: {
      getItem: k => store.get(k), setItem: (k, v) => store.set(k, v),
      removeItem: k => store.delete(k),
    },
    fetch: () => assert.fail('settings must never send a visit'),
  };
  script.runInNewContext(scope);
  assert.equal(button.disabled, false);
  button.dispatchEvent(new Event('click'));
  assert.equal(store.get(exclude), '1');
  assert.match(status.textContent, /제외합니다/);
  button.dispatchEvent(new Event('click'));
  assert.equal(store.has(exclude), false);
  assert.match(status.textContent, /설정이 없습니다/);
});
