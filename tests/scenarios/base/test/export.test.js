import assert from 'node:assert/strict';
import { test } from 'node:test';
import { exportJson } from '../src/export/json.js';
import { renderInvoicePdf } from '../src/export/pdf.js';

const customer = { id: 1, name: 'Northwind, Ltd.', email: '' };
const invoice = {
  number: 7,
  customerId: 1,
  date: '2026-02-01',
  lines: [{ description: 'Logo design', quantity: 1, unitPrice: 45000 }],
};

test('export lists number, date, customer and total', () => {
  assert.deepEqual(JSON.parse(exportJson([invoice], [customer])), [
    { number: 7, date: '2026-02-01', customer: 'Northwind, Ltd.', total: 54000 },
  ]);
});

test('the PDF shows the invoice', () => {
  const pdf = renderInvoicePdf(invoice, customer).toString('latin1');
  assert.ok(pdf.startsWith('%PDF-1.4'));
  assert.ok(pdf.includes('Total including tax: 540.00'));
});
