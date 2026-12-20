import { calcTotal } from '../billing/invoice.js';

export function exportJson(invoices, customers) {
  const names = new Map(customers.map(({ id, name }) => [id, name]));
  const rows = invoices.map((invoice) => ({
    number: invoice.number,
    date: invoice.date,
    customer: names.get(invoice.customerId) ?? '',
    total: calcTotal(invoice),
  }));
  return JSON.stringify(rows, null, 2) + '\n';
}
