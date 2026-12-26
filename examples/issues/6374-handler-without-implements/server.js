const express = require('express');
const { list } = require('./handlers');
const app = express();
app.get('/users', list);
app.post('/users', (req, res) => res.send(1));
module.exports = app;
