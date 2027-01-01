const express = require('express');

const app = express();
const admin = express.Router();
const cache = { get() {} };

function listOrders(req, res) { res.send([]); }

app.get('/orders/:id', (req, res) => { res.send('order'); });
admin.post('/orders', listOrders);
app.use('/admin', admin);
cache.get('/lookalike', () => {});
