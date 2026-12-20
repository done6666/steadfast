# Map

## Areas

- **Command line** (`src/`): reads the arguments and calls the other areas. Start at `src/cli.js#commands`.
- **Billing** (`src/billing/`): creates and finds invoices, works out totals and tax. Start at `src/billing/invoice.js#createInvoice`; totals are in `src/billing/invoice.js#calcTotal`.
- **Customers** (`src/customers/`): keeps the customer list. Start at `src/customers/store.js#addCustomer`.
- **Export** (`src/export/`): turns invoices into files to send. The year-end export is `src/export/json.js#exportJson`; the PDF is `src/export/pdf.js#renderInvoicePdf`.
- **Shared** (`src/`): file access in `src/json-file.js#readRecords`, amounts in `src/money.js#parseAmount`.
