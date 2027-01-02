const express = require('express');
const users = require('./users');

const app = express();
const admin = express.Router();
const cache = { get() {} };

function listOrders(req, res) { res.send([]); }

app.get('/orders/:id', (req, res) => { res.send('order'); });
admin.post('/orders', listOrders);
app.use('/admin', admin);
cache.get('/lookalike', () => {});

app.use('/api/users', users);
app.route('/status').all(checkStatus).get(getStatus);

function checkStatus(req, res, next) { next(); }
function getStatus(req, res) { res.send('ok'); }
