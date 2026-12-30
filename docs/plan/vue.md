# Vue 1: which forms are really used

Counts over three public repositories (read only): `vue3-realworld-example-app`
(short **R**, commit `741c215`), `elk` (Nuxt; **E**, `8b6ffc7`), and
`vue-vben-admin` (**V**, `eb059db`). Unless a row says otherwise, a count is the
number of `git grep -o -E` occurrences in all tracked `.vue`, `.ts`, `.tsx`,
`.js` and `.jsx` files. Commands are in section 6.

## 1. Counts

| ID | Form | R | E | V |
|---|---|---:|---:|---:|
| F1 | `<script setup lang="ts">` (exact) | 20 | 247 | 316 |
| F1g | same with `generic=` attribute | 0 | 1 | 1 |
| F2 | `<script lang="ts" setup>` (attribute order reversed) | 0 | 0 | 364 |
| F3 | `<script lang="ts">` (plain, no setup) | 0 | 2 | 3 |
| F4 | Options API `export default {` | 1 | 1 | 1 |
| F5 | `defineComponent(` calls | 1 | 2 | 110 |
| F6 | opening PascalCase tags in template blocks | 40 | 837 | 2379 |
| F7 | opening kebab-case tags in template blocks | 0 | 16 | 1 |
| F8a | `@click` / `v-on:click`: method reference or call | 8 | 193 | 406 |
| F8b | same: inline expression | 0 | 33 | 20 |
| F8c | same: arrow function | 1 | 5 | 30 |
| F9 | `defineProps` | 7 | 139 | 308 |
| F10 | `defineEmits` | 5 | 25 | 118 |
| F11 | `$emit` | 0 | 4 | 3 |
| F12 | composable/store calls matching `use[A-Z]*\(` | 39 | 651 | 1114 |
| F13a | `provide(` | 0 | 2 | 10 |
| F13b | `inject(` | 0 | 1 | 7 |
| F14a | `defineStore` options object | 0 | 0 | 4 (3 prod, 1 test) |
| F14b | `defineStore` setup function | 1 | 1 | 11 (8 prod, 3 test) |
| F15 | `storeToRefs(` | 6 | 0 | 3 |
| F16 | Vuex `from 'vuex'` | 0 | 0 | 0 — **not used** |
| F17 | route-array declarations/literals (`routes:` / `routes =`) | 1 | 0 | 55 |
| F18 | lazy route component `component: () => import(` | 12 | 0 | 118 |
| F19 | nested route `children:` fields (router paths only) | 0 | 0 | 50 (44 non-empty) |
| F20a | `router.push` by `{ name: ... }` | 1 | 0 | 10 |
| F20b | `router.push` by `{ path: ... }` | 0 | 0 | 7 |
| F20c | `router.push` with a string path | 4 | 1 | 0 |
| F20d | `router.push` with a dynamic/other expression | 2 | 12 | 21 |
| F21a | `<RouterLink` / `<router-link` opening tags | 1 | 0 | 1 |
| F21b | `RouterLink` mentions (tags, imports, render, types) | 4 | 4 | 2 |
| F22a | Nuxt file-route `app/pages/**/*.vue` files | 0 | 59 (16 top, 43 nested; 29 dynamic) | 0 |
| F22b | `definePageMeta(` | 0 | 38 | 0 |
| F23a | global `fetch(` | 1 | 3 | 6 (1 comment) |
| F23b | axios imports / direct `axios.` calls | 0 / 0 | 0 / 0 | 14 / 2 |
| F23c | `$fetch(` | 0 | 4 | 0 |
| F23d | `useFetch(` | 0 | 0 | 0 — **not used** |
| F23e | generated/typed client calls | 21 `api.*` (12 files) | 15 `.fetch()` (11 files) | 74 `requestClient.*` |
| F23f | `useAsyncData(` (Nuxt helper) | 0 | 5 | 0 |
| F24 | `@tanstack/vue-query` mentions / `useQuery(` calls | 0 / 0 | 0 / 0 | 6 / 3 (playground demos only) |
| F25 | script-setup files calling common Vue/Nuxt APIs without import | 0 of 13 | 149 of 153 | 0 of 291 |

Scope caveats: all counts include tests, docs and tracked generated code. R includes `playwright/`, `src/**/*.spec.ts`, `src/utils/test/` and the generated `src/services/api.ts`. E includes `tests/`, `mocks/` and `docs/` (5 `.vue`). V includes `**/__tests__/**`, `*.test.ts`, `docs/` demos (112 `.vue`), `playground/` and `backend-mock/` (209 test/doc/demo/playground `.vue` files). `v-on:click` is 0 everywhere; the raw click count is 9 / 235 / 459, including 0 / 4 / 3 modifier-only directives in F8 (excluded from F8a-c). The raw template-tag `git grep` counts include TypeScript generics (`<Props`, `<HTMLFormElement`); F6/F7 remove `<script>`/`<style>` blocks and comments. R's generated client is `swagger-typescript-api`; E uses the `masto` client library (no in-tree generated header); V has no generated client in-tree and wraps axios in `requestClient`. TanStack Query appears only in V playground demos, not production. There is no auto-import plugin in R/V; E relies on Nuxt's built-in auto-imports plus `nuxt.config.ts` `imports.dirs/imports`.

## 2. Real places (names changed), for forms used more than five times

| ID | Place | Shortened real code |
|---|---|---|
| F1 | R `src/App.vue:7` | `<script setup lang="ts">` |
| F2 | V `apps/web-antd/src/layouts/basic.vue:1` | `<script lang="ts" setup>` |
| F5 | E `app/components/content/ContentRich.vue:6` | `export default defineComponent({ render: () => h(RichText) })` |
| F6 | R `src/components/AppFooter.vue:4` | `<ItemLink :to="'/about'">` |
| F7 | E `app/components/common/CommonPreviewPrompt.vue:15` | `<i18n-t keypath="dialog.preview.help">` |
| F8a | E `app/components/account/AccountFollowRequestButton.vue:46` | `@click="acceptRequest"` |
| F8b | E `app/components/common/CommonCheckbox.vue:18` | `@click.prevent="active = !active"` |
| F8c | R `src/components/ArticlesListArticlePreview.vue:25` | `@click="() => saveItem()"` |
| F9 | R `src/components/AppPagination.vue:28` | `const props = defineProps<PageProps>()` |
| F10 | R `src/components/AppPagination.vue:30` | `const emit = defineEmits<{ (e: 'page-select', page: number): void }>()` |
| F11 | V `packages/effects/common-ui/src/ui/dashboard/workbench/workbench-project.vue:44` | `@click="$emit('select', row)"` |
| F12 | E `app/components/account/AccountAvatar.vue:12` | `const motion = usePrefersReducedMotion()` |
| F13a | V `packages/@core/ui-kit/form-ui/src/use-custom-field-value.ts:46` | `provide(FIELD_KEY, ctx);` |
| F13b | V same file `:64` | `const field = inject(FIELD_KEY, null);` |
| F14a/b | V `packages/stores/src/modules/access.ts:51`; R `src/store/user.ts:11` | `defineStore('access', { actions: { ... } })`; `defineStore('account', () => { ... })` |
| F15 | R `src/components/AppNavigation.vue:51` | `const { account } = storeToRefs(useAccountStore())` |
| F17 | R `src/router.ts:19` | `export const pages: PageRoute[] = [` |
| F18 | R `src/router.ts:23` | `component: () => import('./views/Feed.vue')` |
| F19 | V `apps/web-antd/src/router/routes/core.ts:50` | `children: [{ path: 'sign-in', component: () => import('./SignIn.vue') }]` |
| F20a | R `src/pages/EditArticle.vue:131` | `router.push({ name: 'post', params: { id: post.id } })` |
| F20b | V `apps/web-antd/src/layouts/basic.vue:171` | `router.push({ path: target, query: filters || {} })` |
| F20d | E `app/components/settings/SettingsItem.vue:36` | `router.push(to!)` |
| F21b | V `playground/src/views/demos/features/hide-menu-children/parent.vue:12` | `<RouterLink to="/help/details">` |
| F22a/b | E `app/pages/[[server]]/@[account]/[status].vue:6` | `definePageMeta({ name: 'post', key: r => r.path })` |
| F23a | E `app/composables/users.ts:84` | `fetch(url + '/meta/info').then(r => r.json())` |
| F23b | V `apps/web-antd/src/api/core/auth.ts:54`; `packages/effects/request/src/request-client/request-client.ts:76` | `requestClient.get('/auth/challenges')`; `axios.create(options)` |
| F23e | R `src/composable/use-articles.ts:25`; E `app/composables/masto/masto.ts:41` | `api.items.listItems({ tag: label.value })`; `client.value.v2.node.fetch()` |
| F24 | V `playground/src/views/demos/features/vue-query/query-retries.vue:17` | `const { error, pending, refetch } = useQuery({ queryKey: ['items'], queryFn: loadItems })` |
| F25 | E `app/app.vue:5` | `const current = useRoute()` (no import) |

F3 (5 total), F4 (3 total), F14a (4 total), F20c (5 total), F21a (2 total) and
F23c (4 total) are used but not over five; F16 and F23d are not used.

## 3. What works today: index each project

Indexed with `./grafel index <project> <tmp>/<p> --yes --one-process`; queries
and commands are in section 6. All three report every `.vue` file unsupported.

| Project | `.vue` file rows / all files | functions (kind 4) | calls (kind 1) | requests (kind 22) | pages/routes (kind 6) | endpoint nodes (kind 7) |
|---|---:|---:|---:|---:|---:|---:|
| R | 0 / 68 | 78 | 363 | 0 | 0 | 19 |
| E | 0 / 127 | 314 | 780 | 2 | 0 | 2 |
| V | 0 / 843 | 1443 | 5022 | 1 | 0 | 1 |

`index.log` says 22 / 264 / 701 `.vue` files not supported, and 0 / 2 / 39
TypeScript files with syntax errors. R's 19 endpoint nodes are OpenAPI offers
from `src/services/openapi.yml`, with 0 requests; E's 2 are open `GET
/nodeinfo/2.0` and `GET /api/v1/notifications/{}` (2 requests); V's 1 is open
`GET /collection` (1 request). Functions/calls come from `.ts` files only and
include tests, Playwright page objects and config (R); tests and modules (E);
tests, docs and playground (V). No Vue component, template, route or composable
exists in the graph because `.vue` is not extracted.

## 4. Angular templates, pages, and what could serve Vue as it is

- Angular HTML: `src/languages/typescript/pages.blood:pages_of` selects only
  `.html`/`.htm`; `page_rows` parses it with `grafel.documents.read_html` and
  `route_tpl_walk`; `nav_attrs` takes route-table navigation attributes (Angular
  `routerLink`). `route_templates.blood:route_template_navs` follows Angular
  `templateUrl`. `src/systems/templates/unit.blood:templates_plan/tpl_write`
  registers `.html`/`.htm` plus Android layouts, reads component `template` /
  `selector` facts, and uses `grafel.documents.template_uses` for `IMPORTS`,
  `CREATES` and `CALLS` links. Neither `pages_of` nor `templates_plan` includes
  `.vue`, so Vue SFCs produce nothing.
- Pages: `support/typescript/web/react-router/routes.yaml` gives the `Route`
  tag, `path/element/component/children` keys and `useNavigate`/`Link`/`NavLink`/
  `Navigate` navigation (`to`); `support/typescript/web/nextjs/routes.yaml` gives
  `next.config.`, segment transforms and app/API file routers. Both are tables
  read by `src/link/rules/routes.blood:read_route_tables/route_of_path`; no Vue Router
  or Nuxt table exists, hence 0 route nodes.
- Ready to reuse for Vue **as it is**: `src/documents/html/html.blood:read_html`
  parses Vue template HTML unchanged (it keeps `@`, `:`, `#` and capitals).
  `src/documents/html/template.blood:template_uses` already reads tags, attributes,
  `{{ ... }}` calls and methods, but only treats `* ( ) [ ]` as bindings, so Vue
  `@`/`:`/`v-` expressions need a small change. `src/link/rules/routes.blood:route_of_path`
  is generic enough for a new Nuxt/Vue file-route YAML table. The generic
  `src/systems/templates/unit.blood:tpl_write` cannot serve SFCs unchanged
  because it needs template/selector facts and `.vue` file nodes.

## 5. Proposal (10–20 minute tasks, most used first)

| # | Goal (one sentence) | Folders | Form/count (R/E/V) | Depends |
|---|---|---|---|---|
| P1 | Read `.vue` SFCs, split template/script/style and send script blocks to TypeScript extraction. | `src/languages/typescript/`, `src/core/languages.blood` (file routing) | F1–F3: 583 exact setup + 364 reversed + 5 plain; 22/264/701 files | — |
| P2 | Link Vue template PascalCase/kebab tags and event handlers to components/methods. | `src/documents/html/template.blood`, `src/systems/templates/unit.blood`, `support/typescript/web/vue/` + `example/` | F6/F7: 40/0, 837/16, 2379/1; F8a-c: 9/231/456 | P1 |
| P3 | Emit and link script macros, composables and provide/inject. | `support/typescript/web/vue/rules.yaml`, `src/languages/typescript/`, `example/` | F9/F10/F11: 7/139/308, 5/25/118, 0/4/3; F12: 39/651/1114; F13: 0/2/10 and 0/1/7 | P1 |
| P4 | Add Vue Router route arrays, lazy imports, children and navigation links. | `support/typescript/web/vue-router/` (`about.yaml`, `routes.yaml`, `example/`), `src/link/rules/routes.blood` only if arrays need a new reader | F17–F20: 1/0/55 routes, 12/0/118 lazy, 0/0/50 children, 7/13/38 `push`; F21 tags 1/0/1 | P1 |
| P5 | Add Pinia options/setup stores and `storeToRefs` links. | `support/typescript/web/pinia/` (`about.yaml`, `rules.yaml`, `example/`), `src/languages/typescript/state.blood` if store-state links are needed | F14: 0/0/4 options, 1/1/11 setup; F15: 6/0/3 | P1 |
| P6 | Add Nuxt file routes, `definePageMeta`, auto-import resolution and Nuxt request helpers. | `support/typescript/web/nuxt/` (`routes.yaml`, `rules.yaml`, `example/`) | F22: 59 pages/38 meta; F25: 149/153 files; F23c/F23f: `$fetch` 4, `useAsyncData` 5 | P1, P4 |
| P7 | Recognize axios/requestClient and generated/typed client requests. | `support/typescript/web/axios/`, `support/typescript/web/swagger-typescript-api/` or `masto/`, `rules/needs/http.json` if needed, `example/` | F23a 1/3/6, F23b 14/2 (V), F23e 21/15/74 | — (TS clients already parse) |
| P8 | Add TanStack Vue Query calls last, or defer because only playground demos use it. | `support/typescript/web/tanstack-query/` (`about.yaml`, `rules.yaml`, `example/`) | F24: 0/0/6 mentions, 0/0/3 calls | P1 |

Vuex (F16) and `useFetch` (F23d) are not used; options API/`defineComponent`
(F4/F5) are low-frequency and covered by the P1/P3 examples. Vue 1 stops here:
no code is changed in this task.

## 6. Commands

F19: `git grep -o -E 'children[[:space:]]*:' -- '*/router/*' '*/router.ts'` in each project (0/0/50).

`R`, `E`, `V` are the three repository paths. Every plain `git grep -o -E` row
(F1–F25) is printed by this block in R E V order:

```sh
R=~/Developer/grafel-work/corpora/vue3-realworld-example-app; E=~/Developer/grafel-work/corpora/elk; V=~/Developer/grafel-work/corpora/vue-vben-admin; export R E V
python3 - <<'PY'
import subprocess,os
R,E,V=(os.environ[k] for k in 'REV')
rows=[('F1',r'<script setup lang="ts">'),('F1g',r'<script setup lang="ts" generic='),('F2',r'<script lang="ts" setup>'),('F3',r'<script lang="ts">'),('F4',r'export default \{'),('F5',r'defineComponent\('),('F9',r'defineProps'),('F10',r'defineEmits'),('F11',r'\$emit'),('F12',r'(^|[^A-Za-z0-9_$])use[A-Z][A-Za-z0-9_]*\(')]
rows+=[('F13a',r'(^|[^A-Za-z0-9_$])provide\('),('F13b',r'(^|[^A-Za-z0-9_$])inject\('),('F14',r'defineStore\('),('F14a',r'defineStore\([^,]+,[[:space:]]*\{'),('F15',r'storeToRefs\('),('F16',r"from ['\"]vuex['\"]"),('F17',r'routes[[:space:]]*[:=]'),('F18',r'component:[[:space:]]*\(\)[[:space:]]*=>[[:space:]]*import\('),('F21a',r'<[Rr]outer[Ll]ink'),('F21b',r'RouterLink'),('F22b',r'definePageMeta\(')]
rows+=[('F23a',r'(^|[^A-Za-z0-9_$.])fetch\('),('F23b_i',r"from ['\"]axios['\"]"),('F23b_c',r'(^|[^A-Za-z0-9_$.])axios[.(]'),('F23c',r'\$fetch\('),('F23d',r'(^|[^A-Za-z0-9_$.])useFetch\('),('F23f',r'(^|[^A-Za-z0-9_$.])useAsyncData\('),('F24',r'@tanstack/vue-query'),('F24q',r'(^|[^A-Za-z0-9_$.])useQuery\(')]
fs=['*.vue','*.ts','*.tsx','*.js','*.jsx']
for name,pat in rows: print(name,*[len(subprocess.run(['git','-C',d,'grep','-o','-E',pat,'--']+fs,capture_output=True,text=True).stdout.splitlines()) for d in (R,E,V)])
PY
```

Template tags (F6/F7; strips comments and script/style blocks from tracked `.vue`):

```sh
python3 - <<'PY'
import subprocess,re,os
for p in ('vue3-realworld-example-app','elk','vue-vben-admin'):
 d=os.path.expanduser('~/Developer/grafel-work/corpora/'+p); ts=[]
 for f in subprocess.check_output(['git','-C',d,'grep','-l','<template','--','*.vue'],text=True).splitlines():
  s=re.sub(r'<(script|style)\b[^>]*>.*?</\1>','',re.sub(r'<!--.*?-->','',open(os.path.join(d,f),errors='ignore').read(),flags=re.S),flags=re.S|re.I)
  ts+=re.findall(r'<([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*)',s)
 print(p,sum('-' not in t and t[0].isupper() for t in ts),sum('-' in t and t[0].islower() for t in ts))
PY
```

Click classes (F8a-c; `@click`/`v-on:click` handlers with a value, excluding modifier-only):

```sh
python3 - <<'PY'
import subprocess,re,os
for p in ('vue3-realworld-example-app','elk','vue-vben-admin'):
 d=os.path.expanduser('~/Developer/grafel-work/corpora/'+p); c={'method':0,'inline':0,'arrow':0}; noval=0; vs=[]
 for f in subprocess.check_output(['git','-C',d,'ls-files','*.vue'],text=True).splitlines():
  s=open(os.path.join(d,f),errors='ignore').read()
  vs+=[m.group(1)[1:-1].strip() if m.group(1) else None for m in re.finditer(r'(?:@click|v-on:click)(?:[.\w-]+)*\s*(?:=\s*("[^"]*"|\'[^\']*\'))?',s,re.S)]
 for v in vs:
  if v is None: noval+=1; continue
  k='arrow' if '=>' in v else ('method' if re.match(r'^[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*\s*(?:\(.*\))?$',v,re.S) else 'inline'); c[k]+=1
 print(p,c,'no_value',noval)
PY
```

Route push (F20), Nuxt pages (F22) and clients (F23e); Pinia F14a is the
`defineStore\([^,]+,[[:space:]]*\{` row above and F14b = F14 - F14a:

```sh
python3 - <<'PY'
import subprocess,re,os
for p in ('vue3-realworld-example-app','elk','vue-vben-admin'):
 d=os.path.expanduser('~/Developer/grafel-work/corpora/'+p); c={'name':0,'path':0,'string':0,'other':0}; args=[]
 for f in subprocess.check_output(['git','-C',d,'ls-files','*.vue','*.ts','*.js'],text=True).splitlines():
  s=open(os.path.join(d,f),errors='ignore').read(); args+=[m for m in re.finditer(r'router\.push\s*\(([^)]*)',s,re.S) if '//' not in s[s.rfind('\n',0,m.start())+1:m.start()]]
 for m in args:
  a=m.group(1).strip(); k='name' if a.startswith('{') and re.search(r'\bname\s*:',a) else ('path' if a.startswith('{') and re.search(r'\bpath\s*:',a) else ('string' if a.startswith(('"',"'",'`')) else 'other')); c[k]+=1
 print(p,sum(c.values()),c)
PY
P=$(git -C "$E" ls-files 'app/pages/**/*.vue' 'app/pages/*.vue')
printf '%s\n' "$P" | wc -l; printf '%s\n' "$P" | grep -c '^app/pages/[^/]*\.vue$'; printf '%s\n' "$P" | grep -vc '^app/pages/[^/]*\.vue$'; printf '%s\n' "$P" | grep -c '\['
for d in "$R" "$E" "$V"; do git -C "$d" grep -o -E 'api\.(articles|profiles|tags|users|user)\.|\.fetch\(|requestClient\.(get|post|put|delete|upload|download)($|[^A-Za-z0-9_])' -- '*.vue' '*.ts' '*.tsx' '*.js' '*.jsx' | wc -l; done
git -C "$R" grep -l -E 'api\.(articles|profiles|tags|users|user)\.' -- src | wc -l; git -C "$E" grep -l -E '\.fetch\(' -- '*.vue' '*.ts' '*.tsx' '*.js' '*.jsx' | wc -l
```

Auto-imports (F25; among script-setup `.vue` files calling common Vue/Nuxt APIs):

```sh
python3 - <<'PY'
import subprocess,re,os
apis=r'\b(ref|reactive|computed|watch|watchEffect|onMounted|onUnmounted|nextTick|shallowRef|useRoute|useRouter|useI18n|useHead|useAsyncData)\('
for p in ('vue3-realworld-example-app','elk','vue-vben-admin'):
 d=os.path.expanduser('~/Developer/grafel-work/corpora/'+p); total=no=0
 for f in subprocess.check_output(['git','-C',d,'ls-files','*.vue'],text=True).splitlines():
  s=open(os.path.join(d,f),errors='ignore').read()
  if re.search(r'<script[^>]*\bsetup\b[^>]*>',s) and re.search(apis,s):
   total+=1
   if not re.search(r"from ['\"](vue|vue-router|#imports|nuxt|vue-i18n)['\"]|imports:",s): no+=1
 print(p,'without import',no,'of',total)
PY
```

Graph (section 3):

```sh
T=$(mktemp -d); ./grafel index "$R" "$T/r" --yes --one-process; ./grafel index "$E" "$T/e" --yes --one-process; ./grafel index "$V" "$T/v" --yes --one-process
for p in r e v; do sqlite3 "$T/$p/graph.db" "select 'vue_files',count(*) from file where path like '%.vue'; select 'all_files',count(*) from file; select 'functions',count(*) from node where kind=4; select 'calls',count(*) from link where kind=1; select 'requests',count(*) from link where kind=22; select 'routes',count(*) from node where kind=6; select 'endpoints',count(*) from node where kind=7;"; cat "$T/$p/index.log"; done
```
