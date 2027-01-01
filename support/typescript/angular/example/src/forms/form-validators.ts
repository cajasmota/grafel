export function minAge(years: number) {
  return (control: any) => (control.value >= years ? null : { minAge: true });
}

export function dateNotInFuture(control: any) {
  return control.value > new Date() ? { future: true } : null;
}
