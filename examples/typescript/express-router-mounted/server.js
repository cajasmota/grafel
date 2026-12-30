const express = require('express');
const users = require('./routes/users');
const make = require('./mk');
const factory = require('./factory');
const bare = require('./bare');
const arr = require('./arr');
const { list } = require('./handlers');
const claims = require('./claims');
const chain = require('./chain');
const app = express();
app.use('/api/users', users);
app.use('/m', make());
app.use('/f', factory());
app.use(bare);
app.use('/a', arr);
app.use(claims);
app.use(express.Router().use(chain));
app.get("setting");
app.get('/two', (q,s)=>{}, (q,s)=>{ s.send(2); });
app.get('/list', list);
const unused = express.Router();
unused.get('/never', (q,s)=>{ s.send(3); });
const cache = {};
cache.get('/key', (q,s)=>{});
const shielded = express.Router();
shielded.get('/shielded', list);
cache.use(shielded);
cache.use(chain);
const direct = require('express').Router();
direct.get('/direct', (q, s) => { s.send(4); });
app.use(direct);
const db = require('./db');
class Controller {
  handler(req, res) {
    db.get('/dropped-class', (q, s) => {});
  }
}
