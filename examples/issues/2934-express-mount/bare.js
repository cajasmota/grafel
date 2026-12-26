const express = require('express');
const router = express.Router();
function ping(req, res) { res.send(1); }
router.get('/ping', ping);
module.exports = router;
