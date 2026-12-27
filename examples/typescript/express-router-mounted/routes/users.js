const express = require('express');
const router = express.Router();
function getUser(req, res) { res.send(1); }
router.get('/:id', getUser);
module.exports = router;
