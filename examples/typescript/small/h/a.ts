export function run(mock, visit) {
  Setup(1);
  Setup(2);
  visit.Reject("x");
  grafelEdit();
}
