import { nextId, readRecord, readRecords, writeRecord } from '../json-file.js';

export function listCustomers(dir) {
  return readRecords(dir, 'customers');
}

export function findCustomer(dir, id) {
  return readRecord(dir, 'customers', id);
}

export function addCustomer(dir, { name, email }) {
  if (!name) throw new Error('a customer needs a name');
  const customer = { id: nextId(dir, 'customers'), name, email };
  writeRecord(dir, 'customers', customer.id, customer);
  return customer;
}
