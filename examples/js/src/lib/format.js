export function money(cents) {
  return (cents / 100).toFixed(2);
}

export const tax = (x) => x * 0.2;
