export default async function paramRoutes(app, opts) {
  opts.get('/not-first', async () => ({ ok: false }));
  app.get('/first-param', async () => ({ ok: true }));
}
