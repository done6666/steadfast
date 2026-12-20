import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

// One file per record: <dir>/<kind>/<id>.json
export function readRecord(dir, kind, id) {
  const file = join(dir, kind, `${id}.json`);
  return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : undefined;
}

export function readRecords(dir, kind) {
  return recordIds(dir, kind).map((id) => readRecord(dir, kind, id));
}

export function nextId(dir, kind) {
  return (recordIds(dir, kind).at(-1) ?? 0) + 1;
}

// Writes to a temporary file first, so a crash never leaves half a record behind.
export function writeRecord(dir, kind, id, record) {
  mkdirSync(join(dir, kind), { recursive: true });
  const file = join(dir, kind, `${id}.json`);
  writeFileSync(`${file}.tmp`, JSON.stringify(record, null, 2) + '\n');
  renameSync(`${file}.tmp`, file);
}

function recordIds(dir, kind) {
  const folder = join(dir, kind);
  if (!existsSync(folder)) return [];
  return readdirSync(folder)
    .filter((name) => /^\d+\.json$/.test(name))
    .map((name) => parseInt(name, 10))
    .sort((a, b) => a - b);
}
