# Store data in JSON files

Status: active

## Decision

All application data lives in JSON files in the data folder, one file per invoice and one per customer. Every area reads and writes them through `src/json-file.js`.

## Why

The tool must run without any setup. Only one computer writes to the data folder, so a plain folder is enough, and the next number can be taken from the files that are in it. The owner can open a record in an editor and correct it, and a backup is a copy of the folder.

## Rejected

- SQLite: it was one more thing to install and keep working, and its file cannot be read without a tool.
- One large JSON file: a slip while correcting one invoice by hand would damage all of them.

## Reconsider when

- Someone besides the owner needs to work with the same data.
- The data has to be written on more than one computer.
