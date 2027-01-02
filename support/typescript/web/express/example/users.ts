import { Router } from 'express';

const router = Router();
export default router;

function getOne() {}
function auth() {}
function update() {}
function remove() {}
function list() {}
function validate(key: string) { return auth; }
function ignored() {}
const c = { getOne, auth, update, remove, list };

router.route('/:id')
    .get(c.getOne)
    .patch(c.auth, c.update)
    .delete(c.remove);

const books = router.route('/books');
books.get(c.auth, validate('key'), c.list);

function register(path: string) {
    router.route(path).get(ignored);
}

const other = { route(path: string) { return new Map(); } };
other.route('/not-a-route').get(ignored);
const map = new Map();
const key = '/not-a-route-either';
map.get(key);
