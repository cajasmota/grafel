const authRoute = require('./auth.route');
const userRoute = require('./users');

const defaultRoutes = [
    { path: '/auth', route: authRoute },
    { path: '/users', route: userRoute },
    { path: '/unknown-router', route: missingRouter() },
    { path: missingPath(), route: authRoute },
];
module.exports = defaultRoutes;
