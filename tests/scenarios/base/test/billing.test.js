import assert from 'node:assert/strict';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { calcTotal, createInvoice, findInvoice } from '../src/billing/invoice.js';

const line = { description: 'Logo design', quantity: 3, unitPrice: 333 };

test('total adds tax once, on the subtotal', () => {
  assert.equal(calcTotal({ lines: [line, line] }), 1998 + 400);
});

test('invoice numbers count up', () => {
  const dir = mkdtempSync(join(tmpdir(), 'tally-'));
  assert.equal(createInvoice(dir, 1, [line]).number, 1);
  assert.equal(createInvoice(dir, 1, [line]).number, 2);
  assert.deepEqual(findInvoice(dir, 2).lines, [line]);
});
