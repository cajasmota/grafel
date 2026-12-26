const express = require('express');
module.exports = function () {
  const router = express.Router();
  function inner(req, res) { res.send(1); }
  router.get('/x', inner);
  return router;
};
