const express = require('express');

const app = express();
app.get('/orders/:id', (req, res) => { res.send('order'); });
