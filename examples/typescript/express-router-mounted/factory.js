const express = require('express');
function make() {
  const router = express.Router();
  router.get('/y', (req, res) => res.send(2));
  return router;
}
module.exports = make;
