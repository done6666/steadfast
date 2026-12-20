#!/usr/bin/env node
import { writeFileSync } from 'node:fs';
import { calcTotal, createInvoice, findInvoice, listInvoices } from './billing/invoice.js';
import { addCustomer, findCustomer, listCustomers } from './customers/store.js';
import { exportJson } from './export/json.js';
import { renderInvoicePdf } from './export/pdf.js';
import { formatAmount, parseAmount } from './money.js';

const USAGE = `Usage:
  tally add-customer <name> [email]
  tally new-invoice <customer id> <description> <quantity> <unit price>
  tally list
  tally export <file>
  tally pdf <invoice number> <file>`;

const dir = process.env.TALLY_DATA ?? 'data';

const commands = {
  'add-customer'(name, email = '') {
    const customer = addCustomer(dir, { name, email });
    console.log(`Customer ${customer.id}: ${customer.name}`);
  },
  'new-invoice'(customerId, description, quantity, unitPrice) {
    requireCustomer(Number(customerId));
    const line = { description, quantity: Number(quantity), unitPrice: parseAmount(unitPrice) };
    const invoice = createInvoice(dir, Number(customerId), [line]);
    console.log(`Invoice ${invoice.number}: ${formatAmount(calcTotal(invoice))}`);
  },
  list() {
    for (const invoice of listInvoices(dir)) {
      const customer = findCustomer(dir, invoice.customerId);
      console.log(`${invoice.number}\t${invoice.date}\t${customer?.name ?? '?'}\t${formatAmount(calcTotal(invoice))}`);
    }
  },
  export(file) {
    writeFileSync(file, exportJson(listInvoices(dir), listCustomers(dir)));
    console.log(`Wrote ${file}`);
  },
  pdf(number, file) {
    const invoice = findInvoice(dir, Number(number));
    if (!invoice) throw new Error(`no invoice ${number}`);
    writeFileSync(file, renderInvoicePdf(invoice, requireCustomer(invoice.customerId)));
    console.log(`Wrote ${file}`);
  },
};

function requireCustomer(id) {
  const customer = findCustomer(dir, id);
  if (!customer) throw new Error(`no customer ${id}`);
  return customer;
}

const [name, ...args] = process.argv.slice(2);
const command = Object.hasOwn(commands, name ?? '') ? commands[name] : null;
if (!command || args.length < command.length) {
  console.error(USAGE);
  process.exit(2);
}
try {
  command(...args);
} catch (error) {
  console.error(`tally: ${error.message}`);
  process.exit(1);
}
