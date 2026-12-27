const express = require('express');
const router = express.Router();
function first(req, res) {}
function last(req, res) {}
router.get('/arr', [first, last]);
router.get('/multi', first, last);
router.get('/wild/:name/*', last);
router.get('/arrows', [(q,s)=>{}, (q,s)=>{ s.send(2); }]);
module.exports = router;
