import { nextId, readRecord, readRecords, writeRecord } from '../json-file.js';

export const TAX_RATE = 0.2;

export function createInvoice(dir, customerId, lines, date = new Date()) {
  if (lines.length === 0) throw new Error('an invoice needs at least one line');
  const invoice = {
    number: nextId(dir, 'invoices'),
    customerId,
    date: date.toISOString().slice(0, 10),
    lines,
  };
  writeRecord(dir, 'invoices', invoice.number, invoice);
  return invoice;
}

export function listInvoices(dir) {
  return readRecords(dir, 'invoices');
}

export function findInvoice(dir, number) {
  return readRecord(dir, 'invoices', number);
}

// Tax is rounded once, on the subtotal, not line by line.
export function calcTotal(invoice) {
  const subtotal = invoice.lines.reduce((sum, line) => sum + line.quantity * line.unitPrice, 0);
  return subtotal + Math.round(subtotal * TAX_RATE);
}
