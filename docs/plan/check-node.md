# Check on real projects: Express, Next.js, Prisma

Measured on dub at 583cebf and node-express-realworld-example-app at 30b68e1. Some totals (304 endpoints, the splits of models and queries) were counted by reading and have no command; measure them again before they are used as a target.

Checked 2026-12-28 against two public projects (read only). Numbers come from `./grafel index <project> $OUT`
(OUT=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/T974), SQL on `graph.db`, and
`git grep`/`find` in the source. `E` is `~/Developer/grafel-work/corpora/node-express-realworld-example-app`,
`D` is `~/Developer/grafel-work/corpora/dub`.
```sh
./grafel index "$E" "$OUT/express"  # 40 files, 33 functions, 131 calls
./grafel index "$D" "$OUT/dub"      # 2206 files, 3223 functions, 14849 calls
sqlite3 "$OUT/express/graph.db" "select kind,count(*) from node group by kind"  # kind 7:1, kind 9:8
sqlite3 "$OUT/dub/graph.db"     "select kind,count(*) from node group by kind"  # kind 7:314 (266 next-app-route), kind 9:6
cd "$E" && git grep -nE '^(router|app)\.(get|post|put|patch|delete)\(' | wc -l  # 20 endpoints
cd "$D" && find apps/web/app \( -name route.ts -o -name route.tsx \) | wc -l   # 210 route files
cd "$D" && find apps/web/app -name page.tsx | wc -l                           # 77 pages
cd "$D" && grep -rhE '\bexport\s+(async\s+)?(function|const)\s+(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b' \
  $(find apps/web/app \( -name route.ts -o -name route.tsx \)) | wc -l         # 256 direct exports
cd "$D" && find apps/web/app -name page.tsx | sort                            # all 77 public page files
```
Source truth and grafel results were compared by reading every cited file; re-export and destructuring
method lists were also resolved over the same route files (304 endpoints, 38 missing).

## Express (`node-express-realworld-example-app`)

| Area | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Endpoints (`METHOD full address`, with handler) | 20 | 1 | 19 | 0 |
| Prisma models declared (`^model ` in `src/prisma/schema.prisma`) | 4 | 4 | 0 | 0 |
| Prisma `(function, model, READ/WRITE)` pairs | 26 | 26 | 0 | 0 |
| All datastore nodes (`kind=9`) incl. SQL tables | 7 current tables | 8 | 0 | 1 stale (`ArticleTags`) |

Commands: true endpoints = `git grep -nE '^(router|app)\.(get|post|put|patch|delete)\('` (20); found =
`select count(*) from node where kind=7` (1); true Prisma pairs = 30 `prisma.` calls from
`git grep -nE 'prisma\.[a-zA-Z]+\.(findMany|findUnique|findFirst|count|create|update|delete|upsert|aggregate|groupBy)\(' src`
collapsed by function/model/kind (26); found Prisma links = `select count(*) from link l join node d on d.id=l.dst
where d.kind=9 and d.extra like 'prisma-model-%' and l.kind in (14,15)` (26); found models =
`select count(*) from node where kind=9 and extra like 'prisma-model-%'` (4); all datastores =
`select name,extra from node where kind=9` (8: 4 model nodes + `ArticleTags`, `_UserFavorites`,
`_UserFollows`, `_ArticleToTag`).

Found: `http:GET:/` at `src/main.ts:21` with correct handler `handler of GET /` at line 21.
**Missing 19 endpoints** (all 19 handlers were also deleted from graph by `handlers_apply`; full address
gets `/api` from `src/app/routes/routes.ts:13`, `Router().use('/api', api)`):

- `src/app/routes/article/article.controller.ts:30` GET `/api/articles`; `:45` GET `/api/articles/feed`; `:71` POST `/api/articles`
- `src/app/routes/article/article.controller.ts:87` GET `/api/articles/{slug}`; `:110` PUT `/api/articles/{slug}`; `:129` DELETE `/api/articles/{slug}`
- `src/app/routes/article/article.controller.ts:149` GET `/api/articles/{slug}/comments`; `:170` POST `/api/articles/{slug}/comments`; `:190` DELETE `/api/articles/{slug}/comments/{id}`
- `src/app/routes/article/article.controller.ts:210` POST `/api/articles/{slug}/favorite`; `:230` DELETE `/api/articles/{slug}/favorite`
- `src/app/routes/auth/auth.controller.ts:14` POST `/api/users`; `:30` POST `/api/users/login`; `:45` GET `/api/user`; `:61` PUT `/api/user`
- `src/app/routes/profile/profile.controller.ts:14` GET `/api/profiles/{username}`; `:34` POST `/api/profiles/{username}/follow`; `:54` DELETE `/api/profiles/{username}/follow`
- `src/app/routes/tag/tag.controller.ts:13` GET `/api/tags`

All use `const router = Router(); router.get(...)`. `lean.facts` had their `handler of ...` functions, but
`needs` deleted them because no endpoint was offered. Cause: routes.ts mounts by **chained `.use()`**
(`const api = Router().use(tagsController).use(articlesController)...` lines 7-11;
`export default Router().use('/api', api)` line 13). `offer_mount` (`src/systems/values/needs/offers.blood:356`)
reads the receiver with `ev`; only the innermost `.use` sees `Router()`, outer calls lose the router, and
`cross/needs/open.txt` says `a router is never mounted (3)`.

Prisma: 4 models (`Article` schema.prisma:11, `Comment` :26, `Tag` :37, `User` :43) found as `kind=9`; all
26 read/write pairs found with correct function and call line (`index.log`: `prisma-model-reads` 14,
`prisma-model-writes` 12). No missing/wrong Prisma link. The 4 extra `kind=9` nodes come from
`src/prisma/migrations/*.sql`: `ArticleTags` migration1:16 is created, migration2:15 drops it, but graph
keeps the `CREATES` link because each migration SQL file is scanned alone.

## Dub (`apps/web`, Next.js + Prisma)

| Area | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Next route endpoints (`extra='next-app-route'`) | 304 | 266 | 38 | 0 |
| Next route handler links (`IMPLEMENTS`/kind 4) | 301 | 266 | 35 | 0 |
| Next pages (`kind=6` route nodes, `apps/web/app/**/page.tsx`) | 77 | 0 | 77 | 0 |
| Prisma models used (40 declared in `apps/web/prisma/schema/*.prisma`) | 34 | 6 | 28 | 0 |
| Prisma model calls (READ+WRITE; one-line grep + 2 multiline) | 726 (410 R/316 W) | 11 links (8R/3W) | 715 (402R/313W) | 0 |

Commands: found Next endpoints = `select count(*) from node where kind=7 and extra='next-app-route'` (266);
found pages = `select count(*) from node where kind=6` (0); found Prisma models = `select name from node
where kind=9` (6: `Link`, `Folder`, `User`, `Account`, `VerificationToken`, `ProjectInvite`); found Prisma
links = `select kind,count(*) from link l join node d on d.id=l.dst where d.kind=9 and l.kind in (14,15)
group by kind` (14:8,15:3); true Prisma calls = `grep -rhoE '\b(prisma|prismaEdge|tx|p)\.[A-Za-z0-9_]+\.(findMany|findUnique|findUniqueOrThrow|findFirst|findFirstOrThrow|count|aggregate|groupBy|create|createMany|update|updateMany|upsert|delete|deleteMany)\('
apps/web --include='*.ts' --include='*.tsx'` (724, after dropping 6 false `p.name`; plus 2 newline calls
`prisma.tag\n.findMany` at `app/(ee)/api/cron/import/{bitly,rebrandly}/route.ts:66/:46` = 726); 34
distinct delegates map to 34 of 40 schema models (6 unused).

**Missing 38 Next endpoints** (none found extra/wrong):

- `apps/web/app/(ee)/api/workflows/renew-domains/route.ts:38` POST `/api/workflows/renew-domains`
- `apps/web/app/api/(old)/projects/[slug]/domains/[domain]/route.ts:1` DELETE `/api/projects/{slug}/domains/{domain}`; GET `/api/projects/{slug}/domains/{domain}`; PATCH `/api/projects/{slug}/domains/{domain}`
- `apps/web/app/api/(old)/projects/[slug]/domains/[domain]/verify/route.ts:1` GET `/api/projects/{slug}/domains/{domain}/verify`
- `apps/web/app/api/(old)/projects/[slug]/domains/default/route.ts:1` GET `/api/projects/{slug}/domains/default`; PATCH `/api/projects/{slug}/domains/default`
- `apps/web/app/api/(old)/projects/[slug]/domains/route.ts:1` GET `/api/projects/{slug}/domains`; POST `/api/projects/{slug}/domains`
- `apps/web/app/api/(old)/projects/[slug]/links/[linkId]/route.ts:1` DELETE `/api/projects/{slug}/links/{linkId}`; GET `/api/projects/{slug}/links/{linkId}`; PATCH `/api/projects/{slug}/links/{linkId}`; PUT `/api/projects/{slug}/links/{linkId}`
- `apps/web/app/api/(old)/projects/[slug]/links/bulk/route.ts:1` DELETE `/api/projects/{slug}/links/bulk`; PATCH `/api/projects/{slug}/links/bulk`; POST `/api/projects/{slug}/links/bulk`
- `apps/web/app/api/(old)/projects/[slug]/links/count/route.ts:1` GET `/api/projects/{slug}/links/count`
- `apps/web/app/api/(old)/projects/[slug]/links/info/route.ts:1` GET `/api/projects/{slug}/links/info`
- `apps/web/app/api/(old)/projects/[slug]/links/random/route.ts:1` GET `/api/projects/{slug}/links/random`
- `apps/web/app/api/(old)/projects/[slug]/links/route.ts:1` GET `/api/projects/{slug}/links`; POST `/api/projects/{slug}/links`
- `apps/web/app/api/(old)/projects/[slug]/route.ts:1` DELETE `/api/projects/{slug}`; GET `/api/projects/{slug}`; PATCH `/api/projects/{slug}`; PUT `/api/projects/{slug}`
- `apps/web/app/api/(old)/projects/[slug]/tags/[id]/route.ts:1` DELETE `/api/projects/{slug}/tags/{id}`; PATCH `/api/projects/{slug}/tags/{id}`; PUT `/api/projects/{slug}/tags/{id}`
- `apps/web/app/api/(old)/projects/[slug]/tags/route.ts:1` GET `/api/projects/{slug}/tags`; POST `/api/projects/{slug}/tags`
- `apps/web/app/api/(old)/projects/route.ts:1` GET `/api/projects`; POST `/api/projects`
- `apps/web/app/api/analytics/[eventType]/[endpoint]/route.ts:1` GET `/api/analytics/{eventType}/{endpoint}`
- `apps/web/app/api/analytics/[eventType]/route.ts:1` GET `/api/analytics/{eventType}`
- `apps/web/app/api/auth/[...nextauth]/route.tsx:6` GET `/api/auth/*`; POST `/api/auth/*`
- `apps/web/app/api/callback/stripe/route.ts:1` POST `/api/callback/stripe`
- `apps/web/app/api/workspaces/[idOrSlug]/stats/[endpoint]/route.ts:1` GET `/api/workspaces/{idOrSlug}/stats/{endpoint}`

First 35 are `export * from "..."` at line 1 (18 files): `routes.blood:53` iterates `meta.exported` and
never expands star exports (`export_of` already follows stars). Last 3 (`[...nextauth]` GET/POST,
`renew-domains` POST) have no project function: `routes.blood:63` skips the endpoint when `export_handler`
is None instead of keeping it without a link. Two found re-exports
(`stripe/integration/webhook/{sandbox,test}`) have correct address and handler function (`POST` at
`webhook/route.ts:30`) but link line resolves to :16 (the re-export line); no address/function error.

**Missing 77 pages** (all `apps/web/app/**/page.tsx`; none in graph; `file:line` = default export):
```
apps/web/app/[domain]/[key]/inspect/page.tsx:40, apps/web/app/[domain]/[key]/proxy/page.tsx:35, apps/web/app/[domain]/[key]/stats/page.tsx:4, apps/web/app/[domain]/banned/page.tsx:26
apps/web/app/[domain]/disabled/page.tsx:27, apps/web/app/[domain]/expired/page.tsx:29, apps/web/app/[domain]/notfound/page.tsx:30, apps/web/app/[domain]/page.tsx:34
apps/web/app/app.dub.co/(auth-marketing)/login/page.tsx:10, apps/web/app/app.dub.co/(auth-marketing)/register/page.tsx:9, apps/web/app/app.dub.co/(auth)/auth/confirm-email-change/[token]/page.tsx:21, apps/web/app/app.dub.co/(auth)/auth/reset-password/[token]/page.tsx:12
apps/web/app/app.dub.co/(auth)/auth/saml/page.tsx:5, apps/web/app/app.dub.co/(auth)/forgot-password/page.tsx:8, apps/web/app/app.dub.co/(auth)/invites/[code]/page.tsx:9, apps/web/app/app.dub.co/(auth)/oauth/authorize/page.tsx:23
apps/web/app/app.dub.co/(auth)/unsubscribe/[token]/page.tsx:12, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/links/customers/[customerId]/sales/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/links/customers/page.tsx:5, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/links/events/page.tsx:7
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/billing/invoices/page.tsx:20, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/billing/page.tsx:5, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/billing/upgrade/page.tsx:55, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/domains/default/page.tsx:2
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/domains/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/integrations/[integrationSlug]/manage/page.tsx:7, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/integrations/[integrationSlug]/page.tsx:7, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/integrations/enabled/page.tsx:15
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/integrations/new/page.tsx:5, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/integrations/page.tsx:4, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/logs/[logId]/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/logs/page.tsx:4
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/members/page.tsx:53, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/notifications/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/oauth-apps/[appId]/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/oauth-apps/new/page.tsx:2
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/oauth-apps/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/page.tsx:4, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/security/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/tokens/page.tsx:33
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/tracking/page.tsx:7, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/webhooks/[webhookId]/edit/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/webhooks/[webhookId]/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/webhooks/new/page.tsx:2
apps/web/app/app.dub.co/(dashboard)/[slug]/(ee)/settings/webhooks/page.tsx:2, apps/web/app/app.dub.co/(dashboard)/[slug]/links/[...link]/page.tsx:3, apps/web/app/app.dub.co/(dashboard)/[slug]/links/analytics/page.tsx:6, apps/web/app/app.dub.co/(dashboard)/[slug]/links/domains/default/page.tsx:1
apps/web/app/app.dub.co/(dashboard)/[slug]/links/domains/page.tsx:1, apps/web/app/app.dub.co/(dashboard)/[slug]/links/folders/[folderId]/members/page.tsx:4, apps/web/app/app.dub.co/(dashboard)/[slug]/links/folders/page.tsx:4, apps/web/app/app.dub.co/(dashboard)/[slug]/links/page.tsx:2
apps/web/app/app.dub.co/(dashboard)/[slug]/links/tags/page.tsx:5, apps/web/app/app.dub.co/(dashboard)/[slug]/links/utm/page.tsx:5, apps/web/app/app.dub.co/(dashboard)/account/settings/page.tsx:3, apps/web/app/app.dub.co/(dashboard)/account/settings/security/page.tsx:4
apps/web/app/app.dub.co/(dashboard)/account/settings/tokens/page.tsx:14, apps/web/app/app.dub.co/(deeplink)/deeplink/[domain]/[[...key]]/page.tsx:44, apps/web/app/app.dub.co/(invites)/[slug]/invite/page.tsx:23, apps/web/app/app.dub.co/(onboarding)/[slug]/wrapped/[year]/page.tsx:5
apps/web/app/app.dub.co/(onboarding)/[slug]/wrapped/page.tsx:2, apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/domain/custom/page.tsx:4, apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/domain/page.tsx:4, apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/domain/register/page.tsx:6
apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/plan/page.tsx:10, apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/success/page.tsx:6, apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/welcome/page.tsx:5, apps/web/app/app.dub.co/(onboarding)/onboarding/(steps)/workspace/page.tsx:4
apps/web/app/app.dub.co/(onboarding)/workspaces/page.tsx:16, apps/web/app/app.dub.co/(redirects)/[slug]/domains/page.tsx:2, apps/web/app/app.dub.co/(redirects)/[slug]/settings/tags/page.tsx:2, apps/web/app/app.dub.co/(redirects)/analytics/page.tsx:3
apps/web/app/app.dub.co/(share)/share/[dashboardId]/page.tsx:30, apps/web/app/app.dub.co/embed/support-chat/page.tsx:5, apps/web/app/cloaked/[url]/page.tsx:39, apps/web/app/custom-uri-scheme/[url]/page.tsx:6
apps/web/app/password/[linkId]/page.tsx:57
```
**Missing 28 of 34 used Prisma models** (schema file:line; call sites): `Project` workspace.prisma:14 (121),
`Domain` domain.prisma:1 (56), `Customer` customer.prisma:1 (53), `ProjectUsers` workspace.prisma:112 (39),
`Tag` tag.prisma:1 (33), `InstalledIntegration` integration.prisma:30 (31), `Webhook` webhook.prisma:15 (28),
`Integration` integration.prisma:1 (21), `RestrictedToken` token.prisma:16 (18), `Invoice` invoice.prisma:19 (15),
`RegisteredDomain` domain.prisma:29 (13), `Dashboard` dashboard.prisma:1 (11), `LinkWebhook` webhook.prisma:40 (10),
`PasswordResetToken` token.prisma:59 (8), `OAuthApp` oauth.prisma:1 (7), `SentEmail` workspace.prisma:131 (7),
`UtmTemplate` utm.prisma:1 (7), `EmailVerificationToken` token.prisma:50 (6), `LinkTag` tag.prisma:15 (6),
`FolderWebhook` webhook.prisma:53 (5), `Job` job.prisma:3 (5), `Token` token.prisma:1 (5),
`FolderAccessRequest` folder.prisma:53 (4), `FolderUser` folder.prisma:38 (4), `OAuthCode` oauth.prisma:14 (4),
`NotificationPreference` notification.prisma:10 (3), `DefaultDomains` domain.prisma:47 (2),
`OAuthRefreshToken` oauth.prisma:36 (1). Six models have a correct found link (true call-site counts: `Link` 88,
`Folder` 22, `User` 64, `Account` 2, `VerificationToken` 9, `ProjectInvite` 18; other calls on them are missing too).
Missing 715 call sites (689 `prisma.*`, 26 `tx.*`) share one cause: `apps/web/lib/prisma/index.ts:16`
`export const prisma = global.prisma ?? prismaClientSingleton()` loses the imported alias
(`prismaClientSingleton` :3 returns `new PrismaClient`; callers import `@/lib/prisma`). Working:
`prismaEdge = new PrismaClient(...)` (`lib/prisma/edge.ts:11`, 8 found calls) and `p: PrismaClient`
parameter (`lib/auth/options.ts:35`, 3 found calls). Representative missing calls: `apps/web/app/(ee)/api/customers/route.ts:63`
(`prisma.customer.create`), `apps/web/app/api/workspaces/route.ts:21` (`prisma.project.findMany`),
`apps/web/app/api/tags/route.ts:58` (`prisma.tag.findMany`),
`apps/web/app/(ee)/api/cron/domains/renewal-payments/route.ts:93` (`tx.invoice.count`).
Full list command: `grep -rnE '\b(prisma|tx)\.[A-Za-z0-9_]+\.(findMany|findUnique|findUniqueOrThrow|findFirst|findFirstOrThrow|count|aggregate|groupBy|create|createMany|update|updateMany|upsert|delete|deleteMany)\(' apps/web --include='*.ts' --include='*.tsx'`.

## Causes and where they belong

| # | Form of writing (frequency) | Cause | Belongs in |
|---|---|---|---|
| 1 | `app/**/page.tsx` (77 pages) | `next.routes` has no app page router; only route handlers and pages/api | `support/typescript/web/nextjs/routes.yaml` (then `rules/typescript/next.routes`) |
| 2 | `export const prisma = global.prisma ?? prismaClientSingleton()` (715 calls, 28 models) | imported const alias with `??` + local function return not resolved; `value_of.behind` takes only left of `|` | `src/languages/typescript/value_of.blood:153-157`, `src/systems/values/{fields,eval}.blood` |
| 3 | `export * from "../route"` (35 endpoints, 18 files) | `route_links` lists only `meta.exported`, does not expand star re-exports | `src/languages/typescript/routes.blood:52-67` |
| 4 | `const api = Router().use(a).use(b); export default Router().use('/api', api)` (19 endpoints) | chained `.use()` loses router instance; outer mounts and `/api` prefix never seen | `src/systems/values/needs/offers.blood:356-398`, `src/systems/values/eval/call.blood` |
| 5 | `export { handler as GET }` with `handler = NextAuth(...)`; `export const { POST } = serve<Input>(...)` (3 endpoints) | `route_links` skips endpoint when no project function node exists | `src/languages/typescript/routes.blood:62-66` |
| 6 | `CREATE TABLE ...` then later `DROP TABLE "ArticleTags"` (1 stale table) | each migration `.sql` is scanned alone; DROP never removes the earlier table node | `src/systems/files/scan.blood:165`, `src/documents/sql/sql_script.blood` |

## Proposal (10-20 minute tasks, most frequent first)

1. **Prisma singleton alias.** Goal: calls on an imported const initialized by `global.x ?? localFactory()` where the factory returns `new PrismaClient(...)` get the client library type. Folders: `src/languages/typescript/value_of.blood`, `src/systems/values/{fields,eval}.blood`, `support/typescript/data/prisma/example/`. Input `export const prisma = global.prisma ?? make(); const make=()=>new PrismaClient();` then `prisma.user.findUnique()` → `user -READS-> User`. Edge cases: `||`/ternary both branches; unknown left branch still uses right; factory returning non-client (no link); recursion cap; direct `new PrismaClient` and typed parameter unchanged.
2. **Next.js app pages.** Goal: every `app/**/page.tsx` makes route kind 6 with `ROUTES_TO` the default-export function. Folders: `support/typescript/web/nextjs/routes.yaml`, `rules/typescript/next.routes`, examples. Input `apps/web/app/cloaked/[url]/page.tsx` → `route /cloaked/{url}` → `CloakedPage`; `(dashboard)` group omitted. Edge cases: `export { default } from` (link target), missing default (route only), `(group)`/`[x]`/`[...x]`/`[[...x]]`, layout/not-found not pages, no `next` dependency (nothing).
3. **Next.js star re-exports.** Goal: `route.ts` with `export * from "../target"` makes the target's exported HTTP endpoints at this file's address. Folders: `src/languages/typescript/routes.blood`, `link_load.blood`, examples. Input `app/api/(old)/projects/route.ts:1 export * from "../../workspaces/route"` → GET/POST `/api/projects`. Edge cases: named export shadows star; star chains/cycles; target missing or outside `app` (nothing); `export { POST } from` unchanged; line 1 when no local declaration.
4. **Express chained routers.** Goal: `.use()` returns its router value so chains and `export default Router().use('/api', api)` mount all routers with prefixes. Folders: `src/systems/values/needs/offers.blood`, `call.blood`, `examples/typescript/express-router-mounted/`. Input `const api=Router().use(a).use(b); export default Router().use('/api', api);` → endpoints `/api/<route>` with handlers from `a`/`b`. Edge cases: no prefix; multiple prefixes (two endpoints); unknown prefix (no endpoint + open note); router never mounted (no endpoint); `.use` on non-router (no change); mounted inline handlers survive.
5. **Next.js endpoint without project function.** Goal: route endpoint exists even when its export resolves to a call/member with no project function, with no `IMPLEMENTS` link. Folders: `src/languages/typescript/routes.blood`, examples. Input `const handler = NextAuth(opts); export { handler as GET, handler as POST }` → two endpoints no handler; `export const { POST } = serve(...)` → POST endpoint. Edge cases: imported function re-export still links to project function; missing export (no endpoint); alias to non-function (endpoint only); duplicate method names (one endpoint/one link).
6. **SQL DROP removes table.** Goal: table created in an earlier migration and dropped later is not a current datastore/`CREATES` target. Folders: `src/systems/files/scan.blood`, `src/documents/sql/sql_script.blood`, SQL example. Input migration1 `CREATE TABLE "T"`, migration2 `DROP TABLE "T"` → current tables exclude `T`; same-file create/drop still empty. Edge cases: DROP before CREATE (no current); `DROP IF EXISTS`; quoted/schema names; files ordered by path; other tables unchanged.
