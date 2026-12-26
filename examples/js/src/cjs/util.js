const { money } = require("../lib/format.js");

function label(n) {
  return money(n);
}

module.exports = { label };
exports.version = "1";
