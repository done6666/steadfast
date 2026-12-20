import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';

function open(dir) {
  mkdirSync(dir, { recursive: true });
  const db = new DatabaseSync(join(dir, 'customers.db'));
  db.exec(`CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL
  )`);
  return db;
}

export function listCustomers(dir) {
  const db = open(dir);
  try {
    return db.prepare('SELECT id, name, email FROM customers ORDER BY id').all();
  } finally {
    db.close();
  }
}

export function findCustomer(dir, id) {
  const db = open(dir);
  try {
    return db.prepare('SELECT id, name, email FROM customers WHERE id = ?').get(id);
  } finally {
    db.close();
  }
}

export function addCustomer(dir, { name, email }) {
  if (!name) throw new Error('a customer needs a name');
  const db = open(dir);
  try {
    const { lastInsertRowid } = db
      .prepare('INSERT INTO customers (name, email) VALUES (?, ?)')
      .run(name, email);
    return { id: Number(lastInsertRowid), name, email };
  } finally {
    db.close();
  }
}
