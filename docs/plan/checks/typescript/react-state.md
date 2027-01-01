# Check depth: Zustand, MobX, React Hook Form, Formik and validation forms

Checked 2026-12-31 against the local public corpus, read only. Two public React
projects have the relevant packages: **dub** (`583cebf`; scope `apps/web`) and
**full-stack-fastapi-template** (`7578e89`; scope `frontend`). No repository was
fetched (network is off). Zustand, MobX and Formik have no dependency, import or
source occurrence in the local public corpus, so their real-use frequency is
**not known**, not zero in the wider world.

Counts are tracked `.ts`/`.tsx` files in the named React frontend unless a row says
otherwise; tests and generated files are included. Zustand, MobX and Formik counts
were checked across all local public checkouts, including `package.json`,
`*.ts`, `*.tsx`, `*.js`, `*.jsx` and `*.vue`. Set `D` and `F` to local checkouts
of those public projects; paths are not written here. The corpus checkouts are
outside this workspace, so those real-project counts were not re-run in review;
the support-folder inventory and fixture counts were checked locally.

## Commands

```sh
. tools/env.sh
OUT=$(mktemp -d)
./grafel index "$D" "$OUT/dub" --yes --one-process
./grafel index "$F" "$OUT/fastapi" --yes --one-process

git -C "$D" rev-parse --short HEAD                         # 583cebf
git -C "$F" rev-parse --short HEAD                         # 7578e89
git -C "$D" ls-files 'apps/web/**/*.ts' 'apps/web/**/*.tsx' | wc -l  # 1546
git -C "$F" ls-files 'frontend/**/*.ts' 'frontend/**/*.tsx' | wc -l  # 101

# Dependencies and imports (zero for Zustand/MobX/Formik in the local corpus)
grep -rlE 'from "(zustand|mobx|mobx-react|mobx-react-lite|formik)"' \
  "$D/apps/web" "$F/frontend" --include='*.ts' --include='*.tsx' | wc -l

# React Hook Form occurrences in source
rg -l --glob '*.{ts,tsx}' 'from "react-hook-form"' "$D/apps/web" | wc -l
rg -l --glob '*.{ts,tsx}' 'from "react-hook-form"' "$F/frontend" | wc -l
rg -l --glob '*.{ts,tsx}' 'z\.object\s*\(' "$D/apps/web" | wc -l
rg -o --glob '*.{ts,tsx}' 'z\.object\s*\(' "$D/apps/web" | wc -l
rg -l --glob '*.{ts,tsx}' 'from "zod(/v4)?"' "$D/apps/web" | wc -l
rg -o --glob '*.{ts,tsx}' 'zodResolver\s*\(' "$F/frontend" | wc -l

# Graph coverage: generic nodes/calls only, no form-specific facts or rules
sqlite3 "$OUT/dub/graph.db" "select kind,count(*) from node group by kind order by kind;"
sqlite3 "$OUT/dub/graph.db" "select o.name,count(*) from link l join outside o on o.id=-l.dst where o.name like 'ext:react-hook-form%' group by o.name order by count(*) desc;"
sqlite3 "$OUT/fastapi/graph.db" "select o.name,count(*) from link l join outside o on o.id=-l.dst where o.name like 'ext:react-hook-form%' or o.name like 'ext:@hookform%' or o.name like 'ext:zod%' group by o.name order by count(*) desc;"
sqlite3 "$OUT/dub/graph.db" "select count(*) from fact where key like '%form%' or value like '%react-hook-form%' or value like '%zod%';"
```

## Counts

### Current index coverage

| Project | indexed files | React TS/TSX files | functions (kind 4) | calls (kind 1) | form/validation facts, nodes or links | rule hits in `index.log` |
|---|---:|---:|---:|---:|---:|---|
| dub (`583cebf`) | 2206 | 1546 | 3223 | 15483 | 0 | `next-app-page 77`, `next-app-route 304`, `prisma-model-*`; no form rule |
| full-stack-fastapi-template (`7578e89`) | 151 | 101 | 453 | 1431 | 0 | `query-hold 1`, `query-refresh 1`, `fastapi-*`; no form rule |

Both graphs contain only generic imports, calls and outside stubs such as
`ext:react-hook-form.useForm.useForm`, `ext:zod/v4.object`,
`ext:@hookform/resolvers/zod.zodResolver.zodResolver` and
`ext:react-hook-form.FormProvider.FormProvider`. There are 0 facts whose key or
value mentions a form library or validation, 0 dedicated form nodes and 0 form
specific links.

### Zustand, MobX and Formik

No local public project has any of these packages or imports. Current support
folders: none (`support/typescript/web/` holds axios, expo-router, nextjs, ngrx,
nuxt, pinia, react-router, redux-toolkit, tanstack-query, vue and vue-router;
pinia, ngrx and redux-toolkit are other state libraries). Their status is **not known**
(0 observed in the local corpus), not covered.

| Library | dub `apps/web` | fastapi `frontend` | all local public checkouts | Current support folder | Coverage |
|---|---:|---:|---:|---|---|
| Zustand | 0 deps, 0 imports, 0 calls | 0 | 0 | none | not known (0 observed) |
| MobX / mobx-react | 0 | 0 | 0 | none | not known (0 observed) |
| Formik | 0 | 0 | 0 | none | not known (0 observed) |

### React Hook Form

Current support folder: none. The nearest existing folders
`support/typescript/web/react-router/`, `support/typescript/web/redux-toolkit/`
and `support/typescript/web/tanstack-query/` cover different libraries and
contribute nothing here.

| Form | dub `apps/web` | fastapi `frontend` | Total | Current coverage |
|---|---:|---:|---:|---|
| files importing `react-hook-form` | 54 | 14 | 68 | Imports only; no form rules |
| `useForm(...)` calls | 28 in 28 files | 13 in 13 files | 41 | Only generic outside call links (28/13); no form handling |
| `FormProvider` providers | 7 `<FormProvider>` JSX in 7 files | 1 `const Form = FormProvider` alias + 10 `<Form {...form}>` uses in 10 files | 17 provider uses (7 JSX + 10 alias uses) | Only external import/alias/call rows; no provider→consumer link |
| `useFormContext(...)` calls | 42 in 29 files | 1 in 1 file | 43 | Only generic outside call links; no form context link |
| `useWatch(...)` calls | 16 in 15 files | 0 | 16 | Only generic outside call links |
| `useFormState(...)` calls | 5 in 5 files | 1 in 1 file | 6 | Only generic outside call links |
| `Controller` JSX uses | 19 in 11 files | 1 in 1 file | 20 | One external path per file, not per field; no field link |
| `useFieldArray(...)` calls | 2 in 2 files | 0 | 2 | Only generic outside call links |
| `handleSubmit(...)` calls (context) | 33 in 30 files | 13 in 13 files | 46 | Generic calls only; no link from form to submit function |
| `useFormStatus(...)` from `react-dom` (not RHF) | 2 in 2 files | 0 | 2 | Counted as adjacent React DOM use; not an RHF form |

### Validation forms

Current support folder: none. Zod is the validation library used with React Hook
Form in fastapi (`@hookform/resolvers/zod`); dub validates many web and API
objects with `zod/v4` but does not use `zodResolver`.

| Form | dub `apps/web` | fastapi `frontend` | Total | Current coverage |
|---|---:|---:|---:|---|
| files importing `zod` or `zod/v4` | 276 (271 `zod/v4`, 5 `zod`) | 10 (`zod`) | 286 | Imports only; no validation rules |
| `z.object(...)` calls | 288 in 145 files | 6 in 6 files | 294 in 151 files | Only generic outside call links; no schema facts |
| `zodResolver(...)` calls | 0 | 10 in 10 files | 10 | Only generic outside call links; no link to a schema |
| `<form>` tags (context) | 81 in 79 files | 13 in 13 files | 94 | Native HTML tags; no form or submit link |

Lookalikes excluded from these counts: dub packages/cli has 2 Zod files and 1
`z.object` outside React; `vue-vben-admin` uses Zod in a Vue package, not a
React project; `zod-openapi` and `@chronark/zod-bird` are not bare `zod` imports;
`react-dom`'s `useFormStatus` is not React Hook Form.

## Ranked gaps

Ranked by real-use frequency in the two public React projects, then by graph
value. Each ranked item is one bounded task candidate with a proof sketch; no
code is changed in this check.

1. **React Hook Form hooks, providers and form context (68 import files; 41
   `useForm`, 43 `useFormContext`, 16 `useWatch`, 6 `useFormState`, 20
   `Controller`, 17 provider uses; 0 covered).**
   - **First bounded task candidate:** add `support/typescript/web/react-hook-form/`
     (`about.yaml`, `rules.yaml`, `example/`) and use the existing rule engine to
     mark functions that call imported RHF hooks and components that render
     `FormProvider` (including a direct alias such as `const Form = FormProvider`).
     First slice: form-hook and form-provider facts only; do not guess cross-component
     provider→consumer edges until that separate link task. Add the
     provider/consumer relation only when it can resolve an unambiguous provider.
     No framework name in shared code.
   - **Input:** `LoginForm` imports `useForm` and `FormProvider`, calls
     `useForm<LoginData>({ resolver: ... })`, renders `<FormProvider {...form}>` and
     passes `onSubmit` to `handleSubmit`; `FieldWatcher` imports
     `useFormContext` and `useWatch`, calls both, and `Field` uses imported
     `Controller`. Add a `const Form = FormProvider` alias form.
   - **Expected:** facts on `LoginForm` (`useForm`, provider), `FieldWatcher`
     (`useFormContext`, `useWatch`) and the `Controller` call site; `Form` alias is
     a provider; existing generic function/call nodes stay.
   - **Must not find:** a local `useForm` imported from `./hooks`, a local
     component named `FormProvider` or `Form`, `useFormStatus` imported from
     `react-dom`, and a local `useWatch` shadow produce no RHF fact; a dynamic
     resolver or dynamic form variable stays unresolved; projects without
     `react-hook-form` get nothing.
   - **Proof sketch:** add the input to
     `support/typescript/web/react-hook-form/example/`; fresh graph has the expected
     hook/provider facts and no fact on the lookalike file; edit the import away and
     edit-index matches a fresh index; `python3 tools/examples.py` and `$BLOOD check`
     stay clean. Reindex the two public projects and check 41 `useForm`, 43
     `useFormContext`, 16 `useWatch`, 6 `useFormState`, 2 `useFieldArray`, 20
     `Controller` and 17 provider uses with no wrong links.

2. **Zod validation schemas and resolver links (286 import files; 294
   `z.object`, 10 `zodResolver`; 0 covered).**
   - **First bounded task candidate:** add `support/typescript/web/zod/`
     (`about.yaml`, `rules.yaml`, `example/`) for imported bare `zod`/`zod/v4`
     schemas and `@hookform/resolvers/zod` resolver calls. First slice: record a
     validation-schema fact on schema declarations and a validation-resolver fact on
     the form caller; when `zodResolver(Identifier)` names a statically declared
     `z.object` schema (same file or imported project module), link or name that
     schema deterministically, otherwise leave it unresolved. Do not treat
     `zod-openapi`, `@chronark/zod-bird` or arbitrary objects named `z` as bare Zod.
   - **Input:** `const LoginSchema = z.object({ email: z.string().email() })`;
     `LoginForm` calls `useForm({ resolver: zodResolver(LoginSchema) })`; another
     file imports `LoginSchema` from the schema module; a dynamic
     `zodResolver(getSchema())` stays unresolved.
   - **Expected:** `LoginSchema` gets a validation-schema fact, `LoginForm` gets a
     validation-resolver fact naming `LoginSchema` (and a link when the existing
     constant/import resolution can follow it); imported project schema resolves;
     dynamic resolver and unknown schema produce no guessed link.
   - **Must not find:** `zod-openapi`/`zod-bird` imports, a local object named `z`
     with `.object`, a schema in a comment/string, and a plain project function
     named `zodResolver` without the resolver import produce no Zod fact; server/CLI
     schemas outside React remain validation facts only and get no React form link.
   - **Proof sketch:** add the schema/import/resolver input plus negative lookalikes
     to `support/typescript/web/zod/example/`; fresh graph has 1 schema fact and 1
     resolver fact on the positive case and 0 on lookalikes; edit a schema name and
     edit-index matches fresh; `python3 tools/examples.py` and `$BLOOD check` stay
     clean. On the public projects expect 294 `z.object` schema facts in the 151
     files, 10 resolver facts in fastapi, and links only where the schema resolves.

### Unranked missing state/form libraries (0 observed, not known)

No bounded implementation task should start for these until a public React project
using the form is added to the local corpus and counted. The candidate sketches
record what to measure and prove once such a project exists.

| Gap | Frequency in local corpus | Current support folder | Bounded candidate / proof sketch after a real corpus exists |
|---|---|---|---|
| Zustand store factories and selector hooks | not known (0 projects, 0 imports) | none | Add `support/typescript/web/zustand/` (`about.yaml`, `rules.yaml`, `example/`) for `create`/`createStore` from `zustand`, selector hooks and `set`/`get` actions. Sketch: `const useCart = create((set) => ({ items: [], add: () => set(...) }))` and `useCart((s) => s.add)`; expect a store fact/node and action caller link; a local `create` from another module gives nothing; dynamic selector stays unresolved. Fail before (0 store facts), pass after. |
| MobX stores, `observer` components and providers | not known (0 projects, 0 imports) | none | Add `support/typescript/web/mobx/` (`about.yaml`, `rules.yaml`, `example/`) for `observable`/`makeAutoObservable`, `observer` components and `Provider`/`useLocalObservable` from `mobx-react*`. Sketch: observable store plus `observer(function Cart() { ... })`; expect store/component facts and member call links; local `observer` not imported from MobX and a dynamic store expression give nothing. Fail before (0 facts), pass after. |
| Formik forms, providers and fields | not known (0 projects, 0 imports) | none | Add `support/typescript/web/formik/` (`about.yaml`, `rules.yaml`, `example/`) for `useFormik`, `<Formik>`, `FormikProvider`, `Field` and `ErrorMessage` from `formik`. Sketch: `useFormik({ initialValues, onSubmit })` plus `<Formik>`/`<Field>`; expect form-hook/provider facts and submit handler link; a local `Field` component or `useFormik` helper without the `formik` import gives nothing; dynamic `validationSchema` stays unresolved. Fail before (0 facts), pass after. |

Not ranked: native `<form>` tags (94, no library), `react-dom` `useFormStatus`
(2), and Zustand/MobX/Formik (0 observed, not known).
