const { Router } = require('express');
const users = require('./routes/users');
const claims = require('./claims');
const api = Router().use(users).use(claims);
export default Router().use('/api', api);
