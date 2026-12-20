# Tally

Command line invoicing for a one-person business. Needs Node 22.13 or newer and nothing else.

```
node src/cli.js add-customer "Northwind, Ltd." billing@northwind.example
node src/cli.js new-invoice 1 "Logo design" 1 450.00
node src/cli.js list
node src/cli.js export invoices.json
node src/cli.js pdf 1 invoice-1.pdf
```

Data is kept in `./data`. Set `TALLY_DATA` to use another folder.

Run the tests with `npm test`.
