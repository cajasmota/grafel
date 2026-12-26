import { Store } from "./lib/store.js";
const util = require("./cjs/util.js");

export function run(handlers, key) {
  const s = new Store();
  s.show();
  util.label(3);
  handlers[key]();
  return money(1);
}
