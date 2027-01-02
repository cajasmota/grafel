const express = require('express');
const router = express.Router();

function login(req, res) { res.send('logged in'); }
function validate(key) { return () => {}; }
const c = { login };
router.post('/login', validate('login'), c.login);
module.exports = router;
