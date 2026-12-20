import { calcTotal } from '../billing/invoice.js';
import { formatAmount } from '../money.js';

const FOOTER = 'Thank you for your busness. Payment is due within 14 days.';

// Writes the PDF by hand: one page, one built-in font, no dependency.
export function renderInvoicePdf(invoice, customer) {
  const page = [
    text(50, 780, 20, `Invoice ${invoice.number}`),
    text(50, 750, 11, `${invoice.date}  ${customer.name}`),
    ...invoice.lines.map((line, index) =>
      text(50, 710 - index * 18, 11,
        `${line.quantity} x ${line.description}  ${formatAmount(line.quantity * line.unitPrice)}`)),
    text(50, 120, 13, `Total including tax: ${formatAmount(calcTotal(invoice))}`),
    text(50, 50, 9, FOOTER),
  ].join('\n');

  const objects = [
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
    `<< /Length ${Buffer.byteLength(page, 'latin1')} >>\nstream\n${page}\nendstream`,
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
  ];

  let body = '%PDF-1.4\n';
  const offsets = objects.map((object, index) => {
    const offset = Buffer.byteLength(body, 'latin1');
    body += `${index + 1} 0 obj\n${object}\nendobj\n`;
    return offset;
  });
  const start = Buffer.byteLength(body, 'latin1');
  const entries = offsets.map((offset) => `${String(offset).padStart(10, '0')} 00000 n \n`).join('');
  body += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n${entries}`
    + `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`;
  return Buffer.from(body, 'latin1');
}

function text(x, y, size, value) {
  return `BT /F1 ${size} Tf ${x} ${y} Td (${value.replace(/[\\()]/g, '\\$&')}) Tj ET`;
}
