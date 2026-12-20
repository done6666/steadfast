// Amounts are whole cents everywhere; only these two functions see decimals.
export function parseAmount(text) {
  if (!/^\d+(\.\d{1,2})?$/.test(text)) throw new Error(`not an amount: ${text}`);
  const [whole, fraction = ''] = text.split('.');
  return Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
}

export function formatAmount(cents) {
  return (cents / 100).toFixed(2);
}
