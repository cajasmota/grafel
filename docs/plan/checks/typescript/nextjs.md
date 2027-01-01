# Check depth: Next.js pages, layouts, route handlers, server actions and metadata

Checked 2026-12-31 against public repository **dub** at commit `583cebf` (`apps/web`,
Next.js 15.5.8, 2206 files). No private repositories or paths are used. Source truth is
`find`/`grep` in `apps/web`; graph numbers come from `./grafel index` and SQL on `graph.db`.
The check covers the app router conventions named in the task; `loading`, `error`,
`not-found`, `template`, `default` and route segment config exports are outside this count.

## Commands

```sh
# in a checkout of dub
A=apps/web/app
find "$A" -name 'page.tsx' | wc -l                                  # 77
find "$A" -name 'layout.tsx' | wc -l                                # 23
find "$A" \( -name 'route.ts' -o -name 'route.tsx' \) | wc -l       # 210
grep -rlE "^[\"']use server[\"']" apps/web --include='*.ts' --include='*.tsx' | wc -l  # 33 top-level files; indented inline directives are not seen
grep -rnE '^export\s+(const|let)\s+metadata\b' "$A" --include='*.ts' --include='*.tsx' | wc -l  # 11
grep -rnE '^export\s+(async\s+)?function\s+generateMetadata\b' "$A" --include='*.ts' --include='*.tsx' | wc -l  # 7
find "$A" \( -name 'robots.ts' -o -name 'sitemap.ts' -o -name 'manifest.ts' \) | wc -l  # 3

# graph after ./grafel index <dub> <out>
sqlite3 <out>/graph.db "select kind,extra,count(*) from node where kind in (6,7) and extra in ('next-app-page','next-app-route') group by kind,extra;"
# 6|next-app-page|77   7|next-app-route|304
sqlite3 <out>/graph.db "select count(*) from link l join node s on s.id=l.src where s.kind=6 and l.kind=6;"  # 77
sqlite3 <out>/graph.db "select count(*) from link l join node d on d.id=l.dst where d.kind=7 and d.extra='next-app-route' and l.kind=4;"  # 301
```

## Counts

| Area / form | Real files or exports | Found in graph | Current support folder / coverage | Gap |
|---|---:|---|---|---|
| Pages `app/**/page.tsx`, default export | 77 files: 75 function defaults (36 `async function`, 39 `function`), 2 `export { default } from` | 77 route nodes kind 6 (`next-app-page`); 77 `ROUTES_TO` links, one per page | Covered by `support/typescript/web/nextjs/` (`routes.yaml`, router `next-app-page` → generated `rules/typescript/next.routes`) | none |
| Layouts `app/**/layout.tsx`, default export | 23 files: 22 function defaults, 1 `export { default } from`; 2 also export static metadata | 0 route/layout nodes and 0 links; only generic function nodes | Not covered; `support/typescript/web/nextjs/routes.yaml` has no layout router | #2 |
| Route handler direct `export async function METHOD` | 35 files, 37 endpoints | All found as packaging kind 7 `next-app-route` | Covered by `support/typescript/web/nextjs/` (`routes.yaml`, router `next-app-route`) and `src/languages/typescript/routes/routes.blood` | none |
| Route handler direct `export const METHOD` | 152 files, 219 endpoints | All found | Same | none |
| Route handler `export * from "..."` star re-export | 18 files, 35 endpoints | All 35 endpoints found; handler links resolve to the target export | Same (`star_line`/`exports_name`) | none |
| Route handler named re-export `export { POST } from "..."` | 2 files, 2 endpoints | Both endpoints found with target handler links | Same | none |
| Route handler alias `export { handler as GET, ... }` | 4 files, 10 endpoints | 10 endpoints; 8 project-handler links, 2 NextAuth call exports have endpoint only | Same | none (no project function to link) |
| Route handler destructured `export const { POST } = serve(...)` | 1 file, 1 endpoint | 1 endpoint; no handler link (external call) | Same | none (no project function to link) |
| **Route handlers total** | **210 files, 304 endpoints** | **304 endpoints kind 7; 301 `IMPLEMENTS` links; 0 wrong** | Covered | none |
| Server actions: top-level `"use server"` files | 33 files (2 under `app/`, 31 under `lib/`), 33 exported actions (4 `export async function`, 29 `export const`); indented inline `"use server"` directives were not checked | All 33 exported actions are generic function nodes kind 4; 3 have incoming `CALLS`; 0 Next-specific facts, nodes or links | No action coverage; `support/typescript/web/nextjs/` holds routes only | #1 |
| Metadata: static `export const metadata` | 11 files (9 pages, 2 layouts) | 11 generic field rows named `metadata` on file nodes; 0 route facts or links | No metadata coverage in `support/typescript/web/nextjs/` | #3 |
| Metadata: dynamic `generateMetadata` | 7 files (all pages, `export async function`) | 7 generic function nodes; 0 facts or links from their page route | No metadata coverage | #3 |
| Metadata route files: `robots.ts`, `sitemap.ts`, `manifest.ts` | 3 files, one default export each | 3 generic function nodes (`robots`, `sitemap`, `manifest`); 0 route/endpoint nodes | No metadata-route coverage | #4 |

Known limitation, not a missing form: 3 of 304 route-handler endpoints have no project
handler link because their exported value is an external call (`/api/auth/*` GET and POST
from `NextAuth(...)`, `/api/workflows/renew-domains` POST from `serve(...)`). The endpoint
nodes are still present, so there is nothing to link. Adjacent Next forms not counted:
`generateStaticParams` 6, `dynamic` 44, `revalidate` 10, `runtime` 8, `maxDuration` 5,
`loading.tsx` 5, `not-found.tsx` 1.

## Ranked gaps

Ranked by real frequency in the checked repository and effect on route/call answers.
Every candidate belongs to `support/typescript/web/nextjs/` where framework names are
needed, with its example under the same folder; shared code stays language-generic.

### 1. Server actions (33 files, 33 exported actions)

Missing: a top-level `"use server"` file marks its exported async functions and const
arrow functions as server actions. The generic resolver already makes the function nodes
and resolves some callers, but nothing tells a caller or query that the function crosses
the server-action boundary.

Candidate task: **Next.js server action markers.**
- Folders: `support/typescript/web/nextjs/` (example plus a rule/table for the directive if
  one is needed), `src/languages/typescript/extract/` (read the top-level directive as a
  `K` metadata row or equivalent), and the TypeScript linking path that turns it into a
  fact on the action function.
- Input: `app/password/[linkId]/action.ts` with `"use server"; export async function
  verifyPassword(...) {}`, `export const sendOtpAction = async (...) => {}` and a
  non-exported `helper()`.
- Output: the two exported function nodes kind 4 get fact `server-action = next`; `helper`
  gets none; existing `CALLS` links stay.
- Edge cases: `"use server"` inside a comment/string or after a statement is not a
  directive; a non-exported function gets no fact; a file without the directive gets none;
  projects without the `next` package get nothing; inline `"use server"` inside a function
  body is out of scope for this bounded task.
- Proof sketch: add the input to `support/typescript/web/nextjs/example/` with one
  lookalike file that only mentions `"use server"` in a string; fresh index shows exactly
  two `server-action` facts; edit the directive away and edit-index matches fresh (both
  facts gone); `python3 tools/examples.py` and `$BLOOD check` stay clean.

### 2. Layout handlers (23 files)

Missing: every app router page can share a root or nested layout, but layouts make no
route entity and no link to their default export. The page side already has the address
normalizer and re-export handling, so this is the most direct route gap.

Candidate task: **Next.js app layouts.**
- Folders: `support/typescript/web/nextjs/routes.yaml` (add router `next-app-layout`, root
  `app`, file `layout`, extensions, `default_export: default`, `page: true`),
  `rules/typescript/next.routes` (generated), `support/typescript/web/nextjs/example/`.
  Touch `src/languages/typescript/routes/routes.blood` only if the route identity must
  keep a layout route beside a page route at the same address.
- Input: `app/(dashboard)/settings/layout.tsx` exporting
  `export default function SettingsLayout() {}` and a page at the same folder.
- Output: route node `/settings` with rule `next-app-layout` and
  `SettingsLayout -ROUTES_TO-> /settings`; the existing `next-app-page` route `/settings`
  stays and links to its page component.
- Edge cases: root `app/layout.tsx` gives `/`; `(group)` omitted and `[x]`/`[...x]`/
  `[[...x]]` normalized as for pages; `export { default } from` resolves to the target
  function; missing default gives a route node only; `loading`/`error`/`not-found`/
  `template` and files outside `app` give no layout; no `next` dependency gives nothing.
- Proof sketch: add layout plus page at one address to the nextjs example; fresh graph has
  one route per rule at that address, layout `ROUTES_TO` link and the inherited page link;
  edit the layout default export and edit-index equals fresh; a lookalike `loading.tsx`
  and a `layout.tsx` outside `app` produce no `next-app-layout` node.

### 3. Metadata exports (18 files: 11 static `metadata` + 7 dynamic `generateMetadata`)

Missing: pages and layouts declare static `export const metadata` or dynamic
`export async function generateMetadata`, but the graph only stores a generic field/function
and never says which route has which metadata or links a route to its dynamic function.

Candidate task: **Next.js page and layout metadata facts.**
- Folders: `support/typescript/web/nextjs/` (metadata export names in the next route
  table or a small support table; example), `src/languages/typescript/routes/routes.blood`
  (read the route file's exported names when emitting a page/layout route), and generated
  `rules/typescript/next.routes`. Blocked only on #2 for layouts; page metadata can be
  tested first.
- Input: `app/x/page.tsx` with `export const metadata = { title: "X" }`; another page with
  `export async function generateMetadata() {}`; a layout with `export const metadata`.
- Output: on the corresponding page/layout route node, fact `metadata = static` for
  `metadata` and `metadata = dynamic` for `generateMetadata`; the existing function node
  for `generateMetadata` is kept.
- Edge cases: a metadata const or function in a non-route file gets nothing; a non-exported
  `generateMetadata` gets nothing; both exports in one file give no guessed fact (Next
  rejects both); missing default page export still leaves a route and its metadata fact;
  `generateViewport`/`viewport` are not counted here; no `next` dependency gives nothing.
- Proof sketch: add both forms plus a lookalike `lib/meta.ts` and non-exported function to
  the nextjs example; query route facts `metadata=static` and `metadata=dynamic`; editing
  `metadata` to `generateMetadata` changes only that route's fact and matches a fresh
  index; `grafel show` on the route lists the fact.

### 4. Metadata route files (3 files: `robots.ts`, `sitemap.ts`, `manifest.ts`)

Missing: the app router serves these files at fixed URLs through their default export, but
the graph has only the generic function nodes and no route or endpoint addresses.

Candidate task: **Next.js metadata routes.**
- Folders: `support/typescript/web/nextjs/routes.yaml` (a small fixed-address/form entry
  for `robots`, `sitemap`, `manifest` if an existing route-table word can say it; otherwise
  extend that word in the shared rule table for all languages), generated
  `rules/typescript/next.routes`, `support/typescript/web/nextjs/example/`.
- Input: `app/robots.ts` with `export default async function robots()
  : Promise<MetadataRoute.Robots>`, same for `sitemap.ts` and `manifest.ts`.
- Output: endpoint nodes `http:GET:/robots.txt`, `http:GET:/sitemap.xml`,
  `http:GET:/manifest.webmanifest` (rule `next-app-metadata`) with `IMPLEMENTS` links to
  `robots`, `sitemap`, `manifest`.
- Edge cases: only app-root or nested convention files produce the fixed address; a plain
  `lib/robots.ts` produces nothing; missing default export produces no endpoint; missing
  `next` dependency gives nothing; `route.ts` and `page.tsx` behavior unchanged.
- Proof sketch: add one robots and one lookalike `lib/robots.ts` to the nextjs example;
  fresh graph has one metadata endpoint with the correct default-export handler and no
  node for the lookalike; edit the default export and edit-index equals fresh; no-`next`
  example gains nothing.
