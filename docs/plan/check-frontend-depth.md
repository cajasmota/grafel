# Frontend depth check: React, Angular and Vue

Checked 2026-12-31 on public repositories only, read only. React counts use
`full-stack-fastapi-template` (frontend, `7578e89`) and `dub` (`apps/web`, `583cebf`).
Vue counts use `vue3-realworld-example-app` (R, `741c215`), `elk` (E, `8b6ffc7`) and
`vue-vben-admin` (V, `eb059db`), following the counting rule of `docs/plan/vue.md`.
An occurrence is a match in tracked `.ts`, `.tsx`, `.js`, `.jsx` and `.vue` files;
tests, generated clients and playgrounds are included. Generic call counts allow
`useForm<T>(...)` and similar type arguments.

No Angular project is in the local public corpora. Angular real-project frequency is
therefore **not known**; its fixture forms are shown separately and are not counts of
real use. Redux and React Router occur `0` times in the two measured React projects;
their support folders are fixture-covered only.

## Counts

`FS` = `full-stack-fastapi-template` frontend; `D` = `dub` `apps/web`;
`R/E/V` = the three Vue projects above. `—` means the form is covered and needs no
new task. Candidate IDs refer to `## Ranked gaps`.

### React

| Area | Form | Frequency | Current support folder | First bounded candidate |
|---|---|---|---|---|
| Router | React Router imports, `<Route>`, `createBrowserRouter` | FS 0, D 0 | `support/typescript/web/react-router/` (covered by fixture) | — |
| Router | TanStack Router imports / file routes: `@tanstack/react-router`, `createFileRoute`, `createRootRoute` | FS 20 / 9 / 1, D 0 | none | R4 |
| Router | TanStack Router wiring and navigation: `createRouter`, `RouterProvider`, `useNavigate`, `<Link>`/`<RouterLink>`, `redirect` | FS 1 / 1 / 2 / 3 / 7 / 7, D 0 | none | R4 |
| Query | `useQuery` (including generic type arguments) | FS 1, D 0 | `support/typescript/web/tanstack-query/` (covered; indexed FS applied `query-hold` 1) | — |
| Query | `useSuspenseQuery` | FS 2, D 0 | `support/typescript/web/tanstack-query/` (partial) | R2 |
| Query | `useMutation` | FS 13, D 0 | `support/typescript/web/tanstack-query/` (partial) | R2 |
| Query | `useQueryClient`, `invalidateQueries`, `queryKey` | FS 9 / 9 / 9, D 0 | `support/typescript/web/tanstack-query/` (covered; indexed FS applied `query-refresh` 1) | — |
| Redux | `configureStore`, `createSlice`, `combineReducers` | FS 0, D 0 | `support/typescript/web/redux-toolkit/` (covered by fixture) | — |
| Redux | `useSelector` | FS 0, D 0 | `support/typescript/web/redux-toolkit/` (covered by fixture) | — |
| Redux | `useDispatch`, `createAsyncThunk`, `extraReducers`, `createSelector`, plain `createStore` | FS 0, D 0 | `support/typescript/web/redux-toolkit/` (partial) | R9 |
| Forms | React Hook Form `useForm` | FS 13, D 14 (14 / 55 imports) | none | R1 |
| Forms | `handleSubmit`, `register`, `FormProvider`, `useFormContext`, `Controller`, `useFieldArray`, `zodResolver` | FS 16 / 0 / 2 / 1 / 1 / 0 / 10; D 76 / 37 / 22 / 3 / 19 / 2 / 0 | none | R1 |

Formik, `final-form` and `@tanstack/react-form` occur 0 times in both React projects.

### Angular

Angular frequency is not known: no local public project depends on `@angular/core`.
Fixture counts below come from `support/typescript/angular/example/` and
`support/typescript/web/ngrx/example/`, not from a real repository.

| Area | Form | Frequency | Current support folder | First bounded candidate |
|---|---|---|---|---|
| RxJS | RxJS operators and subscriptions (`rxjs`, `rxjs/operators`, `pipe`/`subscribe`, `Subject`/`BehaviorSubject`) | not known; fixture has 3 operator calls (exhaustMap twice, map once) recorded as outside `ext:rxjs/operators.*` | none | R7 |
| NgRx | `createAction`, `createEffect`, `ofType`, `createReducer`, `on`, `Store.dispatch` | not known; fixture covered | `support/typescript/web/ngrx/` (covered) | — |
| NgRx | `createActionGroup`, `createSelector`, `createFeature`, `Store.select` | not known; fixture `createActionGroup` is only an outside call | `support/typescript/web/ngrx/` (partial) | R8 |
| Router | Route arrays (path/component/children), lazy `loadChildren`/`loadComponent`, `routerLink`, `Router.navigate`/`navigateByUrl` | not known; fixture has 16 route entries, 8 lazy entries, 3 `routerLink`, 4 navigate calls | `support/typescript/angular/` (covered) | — |
| Router | Standalone `provideRouter` / route registration outside the fixture | not known; fixture 0 | `support/typescript/angular/` (partial; not in fixture/rules) | R11 |
| Forms | Reactive forms (`FormGroup`, `FormControl`, `FormBuilder`, `Validators`, `formControlName`) and template forms (`ngModel`, `FormsModule`, `ReactiveFormsModule`) | not known; fixture 0 | none | R6 |

### Vue

| Area | Form | Frequency R / E / V | Current support folder | First bounded candidate |
|---|---|---|---|---|
| Router | Route arrays (`routes:` / `routes =`) | 1 / 0 / 55 | `support/typescript/web/vue-router/` (covered) | — |
| Router | Lazy route `component: () => import(` | 12 / 0 / 118 | `support/typescript/web/vue-router/` (covered) | — |
| Router | Nested `children:` fields | 0 / 0 / 50 (44 non-empty) | `support/typescript/web/vue-router/` (covered) | — |
| Router | `router.push` (name/path/string/other total) | 7 / 13 / 38 | `support/typescript/web/vue-router/` (covered) | — |
| Router | `<RouterLink>` opening tags | 1 / 0 / 1 | `support/typescript/web/vue-router/` (covered) | — |
| Pinia | `defineStore` options / setup | 0 / 1, 0 / 1, 4 / 11 | `support/typescript/web/pinia/` (covered) | — |
| Pinia | `storeToRefs` | 6 / 0 / 3 | `support/typescript/web/pinia/` (covered) | — |
| Vuex | `from 'vuex'` store imports | 0 / 0 / 0 | none | R10 |
| Nuxt | `app/pages/**/*.vue` file routes | 0 / 59 / 0 (16 top, 43 nested, 29 dynamic) | `support/typescript/web/nuxt/` (covered) | — |
| Nuxt | `definePageMeta` | 0 / 38 / 0 | `support/typescript/web/nuxt/` (covered) | — |
| Nuxt | `$fetch` / `useFetch` | 0 / 4 / 0 and 0 / 0 / 0 | `support/typescript/web/nuxt/` (covered) | — |
| Nuxt | `useAsyncData` | 0 / 5 / 0 | `support/typescript/web/nuxt/` (partial) | R3 |
| Nuxt | `navigateTo` (Nuxt auto-import; V's local helper excluded) | 0 / 23 / 0 | `support/typescript/web/nuxt/` (partial) | R3 |
| Nuxt | Script-setup files calling common APIs without import | 0 / 13, 149 / 153, 0 / 291 | `support/typescript/web/nuxt/` (partial; only named helper rules) | R5 |

## Ranked gaps

1. **R1 — React Hook Form (highest measured use: FS 13 `useForm`, 14 imports; D 14 `useForm`, 55 imports, 76 `handleSubmit`, 37 `register`).**
   Goal: add `support/typescript/web/react-hook-form/` (`about.yaml`, `rules.yaml`,
   `library.yaml` if needed, `example/`) that recognizes `useForm`,
   `useFormContext`, `FormProvider`, `Controller`, `register`, `handleSubmit`,
   `useFieldArray` and `zodResolver` only when imported from `react-hook-form` or
   `@hookform/resolvers`. Example uses the generic `useForm<FormData>` form, a
   destructured `{ handleSubmit }`, `FormProvider`/`Controller`, and a local
   lookalike imported from another module. Expected graph: one form fact per
   component/form hook and the submit handler linked to the project function;
   the local lookalike and Formik imports give nothing. Edge cases: generic type
   arguments, wrapped `Form = FormProvider`, `register('name')`, resolver import,
   missing package; no guessed link for an unknown target.

2. **R2 — TanStack Query mutations and suspense (FS 13 `useMutation`, 2 `useSuspenseQuery`, 9 `useQueryClient`, 9 `invalidateQueries`).**
   Goal: extend `support/typescript/web/tanstack-query/rules.yaml` and its example
   with `useSuspenseQuery` as a query hold and `useMutation` as a mutation fact,
   keeping existing query-key and invalidation links. Input:
   `useSuspenseQuery(getItemsQueryOptions())` and
   `useMutation({ mutationFn: save, onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }) })`;
   that `useMutation` input already exists at
   `support/typescript/web/tanstack-query/example/src/refresh.ts:7`, so extend it
   and keep one mutation fact.
   Expected graph: query-hold for the suspense hook, mutation fact for the
   mutation, and the existing refresh link from the literal key; local
   `useMutation`/`useSuspenseQuery` imports give no fact. Edge cases: generic type
   arguments, `useQueryClient` receiver type, `queryOptions` helper, legacy
   `react-query`, Vue package unchanged, invalidated key still unknown when not
   literal.

3. **R3 — Nuxt async and navigation helpers (E 5 `useAsyncData`, 23 `navigateTo`).**
   Goal: extend `support/typescript/web/nuxt/rules.yaml` and its example for
   `useAsyncData` (literal URL inside its callback keeps the existing HTTP fact;
   that input is already at `example/site/app/pages/articles/[id].vue:4` with
   `GET /api/articles` at expected:14, so reuse it and keep one HTTP fact) and
   auto-imported `navigateTo` with a literal path. Input: add
   `navigateTo('/settings')` in a Nuxt page. Expected graph: existing
   `GET /api/articles` request plus a navigation target for `/settings`, not an
   unknown call; the same `navigateTo` helper in a non-Nuxt package (`V` has a
   local helper) gives no Nuxt link. Edge cases: two-argument
   `useAsyncData(key, fn)`, dynamic URL/path stays unresolved, `useLazyAsyncData`,
   `definePageMeta` and existing `$fetch` unchanged.

4. **R4 — TanStack Router routes and navigation (FS 20 imports, 9 `createFileRoute`, 1 `createRootRoute`, 1 `createRouter`, 1 `RouterProvider`, 2 `useNavigate`, 10 `<Link>`/`<RouterLink>`, 7 `redirect`).**
   Goal: add `support/typescript/web/tanstack-router/` (`about.yaml`,
   `routes.yaml`, `example/`) for `createFileRoute('/path')`/`createRootRoute`,
   `createRouter`/`RouterProvider`, `useNavigate`, `Link`/`RouterLink` and
   `redirect`. Input: `createFileRoute('/_layout/items')({ component: Items })`,
   `useNavigate()` + `navigate({ to: '/items' })`, `<Link to="/login">`, and
   `throw redirect({ to: '/' })`. Expected graph: route `/items` or `/_layout/items`
   as the file route (pathless layout handling stated in the table), and
   navigation links to known routes; a local `createFileRoute` lookalike gives
   nothing. Edge cases: pathless `_layout` segments, dynamic `$id` segments,
   aliased `Link as RouterLink`, generated `routeTree.gen.ts` ignored, unknown
   target gives no route link.

5. **R5 — Nuxt auto-import resolution (E 149 of 153 script-setup files call APIs without import).**
   Goal: resolve the common Nuxt/Vue auto-imported names listed in
   `docs/plan/vue.md` (`ref`, `reactive`, `computed`, `watch`, `useRoute`,
   `useRouter`, `useHead`, `useAsyncData`) without an explicit import only when the
   project has `nuxt`; keep explicit imports winning. Input: a Nuxt page with
   `const route = useRoute()` and `const items = ref([])` and no import, plus a
   plain Vue file with the same calls and no Nuxt dependency. Expected graph: the
   Nuxt page resolves the helpers to the Nuxt/Vue library types; the plain file
   leaves them outside/unknown. Edge cases: `#imports`, explicit import shadowing,
   nested `package.json`, custom `imports.dirs` not guessed, unknown helper stays
   unresolved.

6. **R6 — Angular forms (Reactive and template forms; frequency not known, fixture 0).**
   Goal: extend `support/typescript/angular/rules.yaml` and its example for
   `FormGroup`/`FormControl`/`FormBuilder`/`Validators`, `formControlName`, and
   `ngModel`/`FormsModule`/`ReactiveFormsModule` dependencies. Input:
   `const form = this.fb.group({ email: ['', Validators.required] })` with a
   template binding `formControlName="email"` and an input `[(ngModel)]="name"`.
   Expected graph: form facts on the component and template-binding links to the
   matching control; local `FormGroup` lookalike gives nothing. Edge cases:
   nested groups, `fb.group` vs `new FormGroup`, standalone imports,
   `Validators.required` inside arrays, dynamic control names stay unresolved.

7. **R7 — Angular RxJS operators and subjects (frequency not known; fixture records only outside calls).**
   Goal: add `support/typescript/web/rxjs/` (`about.yaml`, `library.yaml`,
   `rules.yaml`, `example/`) for common `of`/`from`, `map`/`switchMap`/
   `exhaustMap`/`catchError`/`takeUntil`, `Subject`/`BehaviorSubject`, `pipe` and
   `subscribe`. Input: `this.route.params.pipe(takeUntil(this.destroy$)).subscribe(...)`
   with imports from `rxjs` and `rxjs/operators`. Expected graph: RxJS facts/type
   links for the pipeline and subject, not just an untyped outside call; a local
   `map` function or an `other-rx` package gives no RxJS link. Edge cases: barrel
   imports, chained operators, method references, unknown operators remain
   outside, NgRx effect pipe still links its `ofType`.

8. **R8 — NgRx selectors, features and action groups (frequency not known; fixture has `createActionGroup` outside).**
   Goal: extend `support/typescript/web/ngrx/rules.yaml` and its example for
   `createSelector`, `createFeature`, `createActionGroup` and `Store.select`,
   preserving covered `createAction`/`createEffect`/`createReducer`/`on`/
   `Store.dispatch`. Input: `createFeature({ name: 'auth', reducer })`,
   `createSelector(selectAuth, s => s.user)` and
   `this.store.select(selectUser)`. Expected graph: NgRx feature/selector facts
   and selector-to-store links; local same-name helpers and a non-Store `select`
   give nothing. Edge cases: array of selectors, `props` in action groups,
   incorrectly typed store, `createActionGroup` currently only an outside call.

9. **R9 — Redux Toolkit extension (0 observed in measured React projects; keep low until real use).**
   Goal: extend `support/typescript/web/redux-toolkit/rules.yaml` and example for
   `useDispatch`, `createAsyncThunk`, `extraReducers`/`builder.addCase`,
   `createSelector` and plain Redux `createStore`/`useStore`. Input:
   `const dispatch = useDispatch(); dispatch(loadUser())` with
   `createAsyncThunk('users/load', ...)` and a selector from `createSelector`.
   Expected graph: action thunk fact, dispatch link and selector link; local
   `createAsyncThunk` lookalike ignored. Edge cases: `extraReducers` callback
   builders, `useSelector` unchanged, legacy plain Redux separated from Toolkit
   only when package is present.

10. **R10 — Vuex deferred (0 of 3 Vue projects import `vuex`).**
    Goal: only if a real Vuex project appears, add `support/typescript/web/vuex/`
    with `createStore`, `useStore`, `mapState`/`mapActions`, `commit`/`dispatch`
    and an example. Input: options store with `state`/`mutations`/`actions` and a
    component calling `useStore()`/`dispatch('save')`. Expected graph: store and
    action facts plus dispatch link; a local `createStore` helper gives nothing.
    Edge cases: namespaced modules, `map*` helpers, `commit` vs `dispatch`,
    missing package gives no facts. Not ranked higher because measured frequency
    is zero.

11. **R11 — Angular standalone router registration (frequency not known; fixture 0 `provideRouter`).**
    Goal: extend `support/typescript/angular/routes.yaml` and example for
    `provideRouter([...])` and standalone `Routes` without `RouterModule.forRoot`.
    Input: `bootstrapApplication(App, { providers: [provideRouter(routes)] })`
    with a lazy `loadComponent` route. Expected graph: the same route nodes and
    lazy component links as the module fixture; a local `provideRouter` lookalike
    gives nothing. Edge cases: spread route arrays, `withComponentInputBinding`
    and guards ignored, module-based routes unchanged.

## Limits and commands

- React forms and TanStack Router counts were measured with `git ls-files` and
  `git grep -o -E` in the two public projects, counting regex matches in tracked
  source files; all tracked scopes include tests/generated code, so the React form
  and query counts are upper bounds on production use. Commands (in a checkout at
  each pinned commit; `$FS` and `$D` are the two paths above):

  ```sh
  ext=(-- '*.ts' '*.tsx' '*.js' '*.jsx' '*.vue')
  count() { git -C "$1" grep -o -E "$2" "${ext[@]}" | wc -l; }
  # Router rows: $D has 0 files importing @tanstack/react-router; count those files in $FS.
  r() { git -C "$FS" grep -o -E "$1" -- $(git -C "$FS" grep -l '@tanstack/react-router' "${ext[@]}") | wc -l; }
  count "$FS" '@tanstack/react-router'
  r 'createFileRoute\('; r 'createRootRoute\('
  r 'createRouter\('; r '<RouterProvider\b'; r 'useNavigate\('
  r '<Link\b'; r '<RouterLink\b'; r 'redirect\('
  count "$FS" 'useQuery\s*[<(]'; count "$D" 'useQuery\s*[<(]'
  count "$FS" 'useSuspenseQuery\s*[<(]'
  count "$FS" 'useMutation\s*[<(]'
  count "$FS" 'useQueryClient\s*\('
  count "$FS" 'invalidateQueries\s*\('
  count "$FS" 'queryKey\b'
  count "$FS" 'configureStore\s*\(|createSlice\s*\(|combineReducers\s*\('
  count "$FS" 'useSelector\s*\('
  count "$FS" 'useDispatch\s*\(|createAsyncThunk\s*\(|extraReducers\b|createSelector\s*\(|createStore\s*\('
  rhf() { for f in $(git -C "$1" grep -l -E "from ['\"]react-hook-form['\"]" -- '*.ts' '*.tsx' '*.js' '*.jsx' '*.vue'); do git -C "$1" grep -o -E "$2" -- "$f"; done | wc -l; }
  count "$FS" "from ['\"]react-hook-form['\"]"   # imports: 14 / 55
  rhf "$FS" '\buseForm\s*[<(]'; rhf "$D" '\buseForm\s*[<(]'
  count "$FS" '\bhandleSubmit\b'
  rhf "$FS" '\bregister\s*\('; rhf "$D" '\bregister\s*\('
  count "$FS" '\bFormProvider\b'; count "$D" '\bFormProvider\b'
  rhf "$FS" '\buseFormContext\s*\('; rhf "$D" '\buseFormContext\s*\('
  rhf "$FS" '<Controller\b'; rhf "$D" '<Controller\b'
  rhf "$FS" '\buseFieldArray\s*\('; rhf "$D" '\buseFieldArray\s*\('
  count "$FS" '\bzodResolver\s*\('
  ```
- Vue counts are the same file/commit basis as `docs/plan/vue.md`; `R/E/V` meanings
  are repeated above so this check can be read alone.
- Angular has no public project in the local corpus: all `not known` cells must be
  measured on a real Angular repository before sizing those tickets. The fixture
  counts only prove what the current support examples cover, not how common a form
  is.
- The proof for this check is only document presence and the required headings;
  no program, support rule or example was changed.
