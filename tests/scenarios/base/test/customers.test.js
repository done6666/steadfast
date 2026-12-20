import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { addCustomer, findCustomer, listCustomers } from '../src/customers/store.js';

test('customers are kept between calls', () => {
  const dir = mkdtempSync(join(tmpdir(), 'tally-'));
  addCustomer(dir, { name: 'Northwind, Ltd.', email: 'billing@northwind.example' });
  const second = addCustomer(dir, { name: 'Acme', email: '' });
  assert.equal(second.id, 2);
  assert.equal(findCustomer(dir, 1).name, 'Northwind, Ltd.');
  assert.equal(listCustomers(dir).length, 2);
});
