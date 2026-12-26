const { Router } = require('express');
const router = Router();
router.post('/claims/history', (q, s) => { s.send(4); });
module.exports = router;
