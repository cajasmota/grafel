const express = require('express');
// The router comes from the caller: no address is known here, so no endpoint and no handler node.
function register(router) {
  router.get('/from-caller', (req, res) => res.send(3));
}
const app = express();
app.get('/one', (req, res) => res.send(1)); app.post('/one', (req, res) => res.send(2));
