const express = require('express');
const users = require('./users');
const defaultRoutes = require('./routes');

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
app.route('/x')
    .get((req, res) => { res.send('ok'); })
    .post(async function save(req, res) { res.send('saved'); });

function checkStatus(req, res, next) { next(); }
function getStatus(req, res) { res.send('ok'); }

const router = express.Router();
defaultRoutes.forEach((route) => { router.use(route.path, route.route); });
app.use('/v1', router);

const loopRouter = express.Router();
if (enabled()) {
    for (const r of defaultRoutes) loopRouter.use(r.path, r.route);
}
app.use('/loop', loopRouter);

const destructured = express.Router();
defaultRoutes.forEach(({ path, route }) => destructured.use(path, route));
app.use('/destructured', destructured);

const row = { path: '/auth', route: users };
function mountShadowed(row) {
    const rows = [row];
    const shadow = express.Router();
    if (enabled()) {
        const rows = defaultRoutes;
        for (const row of rows) {
            shadow.use(row.path, row.route);
        }
    }
    app.use('/shadow', shadow);
}
mountShadowed(row);

class Runner {
    forEach(callback) { callback(); }
}
new Runner().forEach(() => app.use('/custom', users));
