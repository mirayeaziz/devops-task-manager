// Unit tests (Node built-in test runner) - run in CI before building images.
const test = require('node:test');
const assert = require('node:assert');
const { validateCredentials, validateTitle } = require('../src/validate');

test('accepts valid credentials', () => {
  assert.strictEqual(validateCredentials({ username: 'miraye_1', password: 'secret123' }), null);
});

test('rejects short username', () => {
  assert.ok(validateCredentials({ username: 'ab', password: 'secret123' }));
});

test('rejects short password', () => {
  assert.ok(validateCredentials({ username: 'miraye', password: '123' }));
});

test('rejects usernames with special characters (injection attempt)', () => {
  assert.ok(validateCredentials({ username: "a'; DROP TABLE users;--", password: 'secret123' }));
});

test('accepts a normal task title', () => {
  assert.strictEqual(validateTitle('Buy milk'), null);
});

test('rejects empty and too long titles', () => {
  assert.ok(validateTitle('   '));
  assert.ok(validateTitle('x'.repeat(201)));
});
