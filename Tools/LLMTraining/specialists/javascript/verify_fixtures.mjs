import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import test from 'node:test';

test('optional chaining cannot directly follow new', () => {
  const brokenSource = 'const instance = new registry?.Widget();';
  const parse = spawnSync(process.execPath, ['--check', '-'], {
    input: brokenSource,
    encoding: 'utf8',
  });
  assert.ifError(parse.error);
  assert.equal(parse.status, 1);
  assert.match(parse.stderr, /SyntaxError: Invalid optional chain from new expression/);

  const registry = { Widget: class Widget {} };
  const Widget = registry?.Widget;
  const instance = Widget ? new Widget() : undefined;
  assert.ok(instance instanceof registry.Widget);
});

test('a detached Map method requires its original receiver', () => {
  const cache = new Map([['token', 4]]);
  const detachedRead = cache.get;
  assert.throws(() => detachedRead('token'), {
    name: 'TypeError',
    message: /incompatible receiver/,
  });

  const boundRead = cache.get.bind(cache);
  assert.equal(boundRead('token'), 4);
  assert.equal(boundRead('missing'), undefined);
});

test('Promise.all only waits for jobs that have been started', async () => {
  const calls = [];
  async function load(id) {
    calls.push(id);
    return id * 2;
  }
  const jobs = [() => load(1), () => load(2)];

  assert.deepEqual(await Promise.all(jobs), jobs);
  assert.deepEqual(calls, []);

  const result = await Promise.all(jobs.map(job => job()));
  assert.deepEqual(calls, [1, 2]);
  assert.deepEqual(result, [2, 4]);
});
