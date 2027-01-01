# Depth check: React Router, Redux/Zustand, TanStack Query and forms

Checked 2026-12-31. Read-only check: no program, support table, rule or example changed.

## Scope and counting

Sources counted are the checked-in representative sources for this area:

- React Router: `support/typescript/web/react-router/example/`
- Redux Toolkit: `support/typescript/web/redux-toolkit/example/`
- TanStack Query: `support/typescript/web/tanstack-query/example/`
- Zustand and Redux in a React app: `examples/typescript/small/f/`

Only tracked `.ts`, `.tsx`, `.js`, `.jsx` and `.vue` files under those folders were read;
`expected/`, tests that are not source, and `node_modules/` were left out. The counts are
syntactic occurrences of the form in those files, including lookalikes that the examples
use as negative cases. The examples are representative of real writing, but they are not a
production repository: their counts show which forms are exercised and covered, not how
often a whole application writes them. Production frequency is not known; a
production-frequency refresh is listed under Open. There was no external React project checkout in this offline run.

## Counts

### React Router

Support folder: `support/typescript/web/react-router/` (`about.yaml`, `routes.yaml`,
`example/`). Packages: `react-router-dom`, `react-router`.

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `<Route path element Component>` tag | 2 | `support/typescript/web/react-router/` | Covered: route node by full address and `ROUTES_TO` component. |
| Route object `path:` tree | 15 | `support/typescript/web/react-router/` | Covered: path joining, nested objects, constants, parameters as written (`:name`). |
| Nested `children:` route objects | 5 | `support/typescript/web/react-router/` | Covered; parent address is passed to children. |
| `index: true` route | 1 | `support/typescript/web/react-router/` | Covered; index route uses the parent address. |
| `useNavigate()` call | 5 | `support/typescript/web/react-router/` | Covered for literal and resolvable addresses; unknown arguments stay open. |
| `<Link to>`, `<NavLink to>`, `<Navigate to>` | 5 | `support/typescript/web/react-router/` | Covered for literals and known routes; query/hash is stripped for the route link. |
| `createBrowserRouter(routes)` | 1 | `support/typescript/web/react-router/` | Partly covered: route array is read; the router call itself is an external call. |
| `lazy: () => import(...)` route | 0 | `support/typescript/web/react-router/` | Missing: `routes.yaml` has no `lazy` key, although the generic route engine can use one. |
| Route `loader` / `action` | 1 / 0 | `support/typescript/web/react-router/` | Missing: `routes.js:10` writes `loader: guard`; route objects keep no loader/action function. |
| `useParams`, `useSearchParams`, `useLocation`, `Outlet` | 0 | `support/typescript/web/react-router/` | Missing: calls resolve only as external imports, with no route data link. |
| `createRoutesFromElements` / `RouterProvider` | 0 | `support/typescript/web/react-router/` | Missing as data-router forms; plain `<Route>` still works. |

### Redux Toolkit and Zustand

Support folder: `support/typescript/web/redux-toolkit/` (`about.yaml`, `rules.yaml`,
`library.yaml`, `example/`). Zustand has no support folder.

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `createSlice(...)` | 6 | `support/typescript/web/redux-toolkit/` | Covered for imported `@reduxjs/toolkit`; local/other-package lookalikes make no slice. |
| `configureStore({ reducer: { ... } })` | 4 | `support/typescript/web/redux-toolkit/` | Covered: state map names each slice part. |
| `combineReducers({ ... })` | 1 | `support/typescript/web/redux-toolkit/` | Covered: parts are followed through the combined map. |
| `useSelector(state => state.part)` | 7 | `support/typescript/web/redux-toolkit/` | Covered: inline, named and imported selectors give `READS` to the owning slice. |
| `slice.actions` / destructured action creators | 6 | `support/typescript/web/redux-toolkit/` | Covered: action call links to the matching slice reducer. |
| `extraReducers` / `builder.addCase(...)` | 1 / 1 | `support/typescript/web/redux-toolkit/` | Missing: the callback is a function node, but its case reducer is not linked. |
| Zustand `create<T>()((set, get) => ({ ... }))` | 1 | none | Missing: only the generic call/import and member calls exist. |
| Zustand hook call `useStore(selector)` | 1 | none | Missing: one selector call exists (`App.tsx:18`); no state `READS` from a selector to the store. |
| Zustand `useStore.getState().action()` | 1 | none | Partly covered: generic `CALLS` reaches the store member; no state/action link. |
| RTK Query `createApi`, `builder.query/mutation`, `useGetXQuery` | 0 | `support/typescript/web/redux-toolkit/` | Missing: no library entry for `@reduxjs/toolkit/query` or `query/react`. |
| Redux `createAsyncThunk`, `createEntityAdapter`, legacy `createStore` | 0 | `support/typescript/web/redux-toolkit/` | Missing; not exercised by the checked examples. |

### TanStack Query

Support folder: `support/typescript/web/tanstack-query/` (`about.yaml`, `rules.yaml`,
`example/`). Packages: `@tanstack/react-query`, `react-query`, `@tanstack/vue-query`.

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `useQuery({ queryKey, queryFn })` | 15 (14 library + 1 lookalike/local) | `support/typescript/web/tanstack-query/` | Covered for library calls and key resolution; local `useQuery` holds nothing. |
| `useInfiniteQuery({ queryKey, queryFn })` | 2 | `support/typescript/web/tanstack-query/` | Covered as a query holder. |
| `useMutation({ mutationFn, onSuccess })` | 1 | `support/typescript/web/tanstack-query/` | Partly covered: library call and callback `MAY_CALL`; no mutation-specific link. |
| `useQueryClient()` | 2 | `support/typescript/web/tanstack-query/` | Covered as the client call; refresh rules key on the method name. |
| `invalidateQueries({ queryKey })` | 13 (12 library + 1 local-class lookalike) | `support/typescript/web/tanstack-query/` | Covered: matching query holders get `TRIGGERS`; local class does not. |
| `refetchQueries({ queryKey })` | 3 | `support/typescript/web/tanstack-query/` | Covered: same key matching and `TRIGGERS`. |
| Query key helpers, spreads, conditionals, `exact: true` | 16 query-key sites | `support/typescript/web/tanstack-query/` | Covered with unknown-part handling; unknown first part makes no link. |
| `useQueries([...])`, suspense query variants | 0 | `support/typescript/web/tanstack-query/` | Missing: only `useQuery` and `useInfiniteQuery` are query-hold rules. |
| `setQueryData`, `getQueryData`, `prefetchQuery`, `removeQueries` | 0 | `support/typescript/web/tanstack-query/` | Missing: no cache read/write or prefetch relation. |
| Mutation lifecycle `onMutate`, `onError`, `onSettled` optimistic writes | 0 | `support/typescript/web/tanstack-query/` | Missing as named lifecycle links; only generic callback links exist. |

### Forms

No support folder exists for forms or validation schemas. Frequency is 0 for every form
below in the checked sources; this means the area is unmeasured in a real React form
screen, not that projects do not use forms.

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| React Hook Form `useForm`, `register`, `handleSubmit` | 0 | none | Missing; no `support/typescript/web/react-hook-form/` folder. |
| React Hook Form `Controller`, `useFieldArray`, `FormProvider`, `useWatch` | 0 | none | Missing. |
| Formik `useFormik`, `<Formik>`, `<Field>`, `<Form>` | 0 | none | Missing; no `support/typescript/web/formik/` folder. |
| React Final Form / Final Form | 0 | none | Missing. |
| TanStack Form | 0 | none | Missing. |
| Zod/Yup resolver (`zodResolver(schema)`, `yupResolver(schema)`) | 0 | none | Missing; no validation library folder either. |
| Raw `<form onSubmit={...}>` event handler | 0 | none | Missing as a form submission relation; JSX handler resolution is generic. |

## Ranked gaps

Ranking weighs observed uncovered use in the fixtures together with missing core surface
named by the React epic. Because the checked fixtures are not a production sample, every
candidate has a negative lookalike and a real-repository check before merge.

| Rank | Area | Missing form | Current support folder | First bounded task candidate |
|---:|---|---|---|---|
| 1 | Redux/Zustand | Zustand `create<T>()((set, get) => ({...}))`, selectors and `getState()` action | none | Add `support/typescript/web/zustand/` and state links for store creation and selector reads. |
| 2 | Redux Toolkit | RTK Query `createApi`, `builder.query/mutation`, generated `useGetXQuery` hooks | `support/typescript/web/redux-toolkit/` | Recognise RTK Query endpoints and link generated hooks to the endpoint function. |
| 3 | React Router | `lazy: () => import(...)` route component | `support/typescript/web/react-router/` | Add the `lazy` key to the route table and verify lazy route links. |
| 4 | Forms | React Hook Form `useForm` / `handleSubmit` submit handler | none | Add `support/typescript/web/react-hook-form/` and link form submission to the project handler. |
| 5 | Redux Toolkit | `extraReducers` / `builder.addCase(action, reducer)` | `support/typescript/web/redux-toolkit/` | Link a named extra-reducer case function to the action that triggers it. |
| 6 | React Router | Route `loader` / `action` and data hooks | `support/typescript/web/react-router/` | First expose loader/action route facts; do not guess handler targets. |
| 7 | TanStack Query | Suspense/bulk query hooks and cache writes | `support/typescript/web/tanstack-query/` | Add `useSuspenseQuery` / `useSuspenseInfiniteQuery` to the query-hold table. |
| 8 | Forms | Formik `<Formik onSubmit={...}>` / `useFormik` | none | Add a minimal Formik submit link with a local-component lookalike. |
| 9 | Forms | Validation resolvers and other form libraries | none | Wait for a real count; then add schema-to-form links only when a schema is a project value. |

### R1. Zustand store creation and selector reads

Goal: a store made with `create<T>()((set, get) => ({ ... }))` from `zustand` and read
with `useStore(state => state.part)` gives `READS` from the selector's function to the
store node, while local `create` or another package gives nothing.

Folders: new `support/typescript/web/zustand/` (`about.yaml`, `rules.yaml`, `example/`);
`src/languages/typescript/state/state.blood` only if the existing state facts cannot carry
the store rule.

Proof sketch: input `import { create } from "zustand"; export const useCart = create()((set, get) => ({ count: 0, clear: () => set({ count: 0 }) })); export function Badge() { return useCart((s) => s.count); }` gives `Badge -READS-> useCart`; `useCart.getState().clear()` gives `Badge -CALLS-> useCart.clear`. Negative: `create` imported from `./local` and `useCart` imported from another file with no Zustand store give no `READS`. Unknown selector body gives no link. Run the support example and `$BLOOD check`.

### R2. RTK Query endpoints and generated hooks

Goal: an endpoint declared by `createApi({ endpoints: builder => ({ getNote: builder.query(...) }) })` from `@reduxjs/toolkit/query` or `query/react` is a project endpoint function, and `useGetNoteQuery(...)` in a component links to that function; `builder.mutation` is a separate mutation endpoint. An endpoint name declared by two APIs with the same hook name gives no link.

Folders: `support/typescript/web/redux-toolkit/` (`rules.yaml`, `library.yaml`,
`example/`); `src/languages/typescript/link/` and `src/languages/typescript/state/` if
generated hook names need a new resolver step.

Proof sketch: input a minimal API with `getNote: builder.query({ query: (id) => \`/notes/${id}\` })` and `export function Note() { useGetNoteQuery("1"); }` gives `Note -CALLS-> getNote` (and, if query text is literal, `getNote -REQUESTS-> GET /notes/{id}`). Negative: `useGetNoteQuery` from a local helper or a plain function named `getNote` gives no RTK Query link; a dynamic endpoint key gives no generated hook name. Run the support example, limits, and the paired example test.

### R3. React Router lazy route component

Goal: a route object with `lazy: () => import("./Admin")` (also `.then(m => m.Admin)`)
gets a route node at its full address and `ROUTES_TO` the imported component. The generic
route engine already follows lazy values for tables that declare the key; React Router
does not declare it yet.

Folders: `support/typescript/web/react-router/routes.yaml`,
`support/typescript/web/react-router/example/`.

Proof sketch: add `lazy: [lazy]` to `routes.yaml`; input `{ path: "admin", lazy: () => import("./Admin") }` with `Admin` exported from `Admin.jsx` gives `route /admin` and `/admin -ROUTES_TO-> Admin`; a route with `lazy: () => loadAdmin()` and no component gives a route node with no `ROUTES_TO`. Negative: a lazy object outside a React Router project and a module whose export is not a function/class give no link. Run the React Router example and `$BLOOD check`; no source change if the table alone is enough.

### R4. React Hook Form submit handler

Goal: importing `useForm` and `handleSubmit` from `react-hook-form` and passing a project
function to `handleSubmit(save)` links the enclosing component to `save` with
`MAY_CALL`; `register("email")` creates no guessed function link. A local `useForm`
helper is not the library and gives nothing.

Folders: new `support/typescript/web/react-hook-form/` (`about.yaml`, `rules.yaml`,
`example/`); `src/languages/typescript/state/` or `src/languages/typescript/link/` only
if the existing call-argument resolver does not already hand the callback to `handleSubmit`.

Proof sketch: input `export function Login() { const { register, handleSubmit } = useForm(); const submit = handleSubmit(save); return <form onSubmit={submit}><input {...register("email")} /></form>; }` with `function save(data) {}` gives `Login -MAY_CALL-> save`; negative: `useForm` imported from `./forms` gives no React Hook Form link and `save` is not linked through it. Unknown `handleSubmit(unknown)` gives no link. Run the support example and limits.

### R5. Redux Toolkit `extraReducers` / `addCase`

Goal: in `createSlice({ extraReducers: builder => { builder.addCase(actionCreator, onLoad); } })`, when both `actionCreator` and `onLoad` resolve, the case reducer is linked from the action/reducer relation; a string action name with no action node and a local `addCase` method give no link.

Folders: `support/typescript/web/redux-toolkit/` (`rules.yaml`, `library.yaml`,
`example/`); `src/languages/typescript/state/state.blood`.

Proof sketch: input `export const load = createAction("load"); export const slice = createSlice({ name: "x", initialState: 0, reducers: {}, extraReducers: (b) => { b.addCase(load, onLoad); } }); function onLoad(state) { return state; }` gives a link to `onLoad` on the `load`/slice path; negative: `b.addCase("seed", (s) => s)` gives no action link, a local `builder.addCase` gives nothing, and two cases for two named reducers give one link each. Run the Redux Toolkit example and `$BLOOD check`.

### R6. React Router `loader` and `action` route facts

Goal: route objects and `<Route>` tags with `loader` or `action` keep the named project
function on the route node as a literal route fact, without guessing when the value is
conditional, imported ambiguously or a call result. This is a bounded reader/fact step;
linking those handlers to other nodes can follow only after a real repository shows what
consumers need. Do not emit a wrong `ROUTES_TO` to a loader.

Folders: `support/typescript/web/react-router/routes.yaml`,
`support/typescript/web/react-router/example/`, and the route reader in
`src/languages/typescript/routes/` / `src/link/rules/routes.blood` only where route facts
are written.

Proof sketch: input `{ path: "/items", loader: loadItems, element: <Items /> }` gives route `/items` with `ROUTES_TO Items` and fact `loader = loadItems`; `loader: loadItems()` (a call result) keeps the route and no loader fact; a route without loader keeps only existing facts. Negative: a non-router object with a `loader` key and a project with no React Router dependency give nothing. Run the React Router support example and its edit check.

### R7. TanStack Query suspense and bulk hooks

Goal: `useSuspenseQuery` and `useSuspenseInfiniteQuery` from `@tanstack/react-query`
hold queries with the same key matching and `TRIGGERS` as `useQuery` and
`useInfiniteQuery`. `useQueries([{ queryKey }])` is left for a separate task because its
array entries need a different fact shape; do not fake it by linking every query.

Folders: `support/typescript/web/tanstack-query/rules.yaml`,
`support/typescript/web/tanstack-query/example/`, and
`src/languages/typescript/state/query_keys.blood` only if the rule needs a new method
name mapping.

Proof sketch: add query-hold rules for `useSuspenseQuery` and
`useSuspenseInfiniteQuery`; input `const q = useSuspenseQuery({ queryKey: ["notes"], queryFn: load })` and `queryClient.invalidateQueries({ queryKey: ["notes"] })` gives `refresh -TRIGGERS-> SuspenseNotes`; negative: same hook name imported from a local module and a key with an unknown first part give no trigger. Run the TanStack Query example and `$BLOOD check`.

### R8. Formik submit baseline

Goal: `<Formik onSubmit={save}>` and `useFormik({ onSubmit: save })` from `formik`
link the enclosing component/function to the project submit function with `MAY_CALL`;
a local component called `Formik` gives nothing.

Folders: new `support/typescript/web/formik/` (`about.yaml`, `rules.yaml`, `example/`);
`src/languages/typescript/link/` only if JSX callbacks are not already preserved.

Proof sketch: input `export function Profile() { return <Formik initialValues={{}} onSubmit={save}><Form /></Formik>; }` gives `Profile -MAY_CALL-> save`; negative: `import { Formik } from "./local"` gives no Formik link and no submit link from that import, and an unknown inline expression `onSubmit={makeHandler()}` gives no guessed target. Run the support example and limits.

### R9. Validation resolvers and remaining form libraries

Goal: add no guessed support until a real repository count shows which of React Hook Form
advanced fields (`Controller`, `useFieldArray`, `FormProvider`, `useWatch`), Zod/Yup
resolvers, React Final Form and TanStack Form are actually used. First bounded task:
extend the same fixture scan to one public React form repository and record counts; then
open one resolver task, for example linking `zodResolver(schema)` to a project schema
object/function only when the schema value resolves uniquely, with a local `zodResolver`
lookalike and an unresolved import giving no link.

Folders: `support/typescript/web/react-hook-form/` and
`support/typescript/web/formik/` plus a new `support/typescript/web/zod/` only after the
count names the winner; example under that folder. Proof sketch for the resolver task:
`useForm({ resolver: zodResolver(loginSchema) })` links the component to `loginSchema`
when `loginSchema` is imported from a project file and is a schema call; a schema from an
unknown re-export or an inline `z.object({...})` gives no guess unless a node for it
exists. Run the chosen support example and `$BLOOD check`.

## Open

- No public React application checkout was available in this offline run, so the
  frequencies above are fixture counts, not production frequencies. Before any form or
  RTK Query implementation task is opened, repeat the same scan on one real React
  repository and replace the frequency column; the primary gaps above already have
  concrete negative-case proofs, but their ranking may move with production counts.
- React Router data APIs (`loader` at `routes.js:10` with undefined `guard`; `action`,
  `useParams`, `useSearchParams`, `useLocation`, `Outlet`) and advanced React Hook Form
  fields are barely or not exercised by the checked fixtures; they are listed as missing,
  not as guesses.
- No program, rule table or example was changed in this check; the proof only verifies
  this document and repository limits.
