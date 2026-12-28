export interface Row { id: number }

function rows(): Row[] { return []; }

export function kept() {
  const list = rows() || [];
  return list.filter((r) => r.id > 1);
}

export function open(flag: boolean) {
  const x = rows() ?? "none";
  return x.concat("a");
}
