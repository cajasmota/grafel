# Check on Angular: components/services, RxJS, NgRx, router and forms

Checked 2026-12-31. Scope: Angular components/services, RxJS, NgRx, Angular router and
Angular forms (reactive and template-driven), with Angular `HttpClient` as the service
boundary.

## Inputs and limits

No public Angular repository is present in the local corpora and this check uses no
network. The counts below therefore come from the **44 tracked fixture source files** in
this repository's Angular and NgRx fixture folders and Angular/`HttpClient` examples (31
import Angular, NgRx, RxJS or Angular `HttpClient`; 13 are templates or plain components):

- `support/typescript/angular/example/src` (Angular component, template and router fixture)
- `support/typescript/web/ngrx/example/src` (NgRx action, effect, reducer and dispatch fixture)
- the six Angular/`HttpClient` files under `examples/`:
  `examples/search-decorators/angular/`, `examples/shared-folder/web/`,
  `examples/openapi-requests/ui/` and `examples/together/versioned-base-url-join/web/`

These are form-presence counts, not real-repository frequencies. They show which forms
have a place in the checked-in examples and which forms are entirely absent from both the
fixtures and the support tables. Real-repository frequency for each form is **not known**
until a public Angular project is indexed in a later check. Counts include every tracked
source occurrence (tests and fixture lookalikes are included); the commands are in
`## Commands`.

## Counts

Count is occurrences; files is number of source files containing the form. "Current
support" names the folder or code that knows the form today; `none` means no support
folder and no rule.

### Angular components and services

| Form | Count | Files | Current support | Status |
|---|---:|---:|---|---|
| `@Component(...)` | 19 | 15 | `support/typescript/angular/rules.yaml` | covered: selector and `templateUrl` facts |
| `@Injectable(...)` | 4 | 4 | `support/typescript/angular/` (class only; no provider rule) | partial: class callable, no DI graph |
| `@Directive(...)` | 2 | 2 | `support/typescript/angular/rules.yaml` | covered: selector fact |
| `@Pipe(...)` | 1 | 1 | `support/typescript/angular/rules.yaml` | covered: `|name` selector fact |
| `@NgModule(...)` | 7 | 7 | none | missing: module imports/exports/providers not linked |
| `selector:` decorator field | 21 | 15 | `support/typescript/angular/rules.yaml` | covered |
| `templateUrl:` | 7 | 5 | `support/typescript/angular/rules.yaml` + `src/systems/templates/unit.blood` | covered: template file links tags, attributes, pipes, methods |
| inline `template:` | 1 | 1 | none (rule comment says inline gives no fact) | missing |
| constructor injection | 7 | 7 | none (TypeScript calls only) | missing: injected service is not linked to the field |
| `standalone: true` | 0 | 0 | none | missing, not seen in fixtures |
| signals / `input()` / `output()` / `model()` | 0 | 0 | none | missing, not seen in fixtures |
| `@Input()` / `@Output()` | 0 | 0 | none | missing, not seen in fixtures |
| lifecycle hooks (`ngOnInit`, ...) | 0 | 0 | none | missing, not seen in fixtures |
| `HttpClient` constructor injection | 4 | 4 | `src/systems/values/eval/classes.blood`, `library.blood` | covered in values engine; no support folder |
| `@angular/common/http` import | 4 | 4 | `src/systems/values/eval/classes.blood` | covered in values engine; absent from `support/typescript/angular/about.yaml` packages |
| `http.get/post/put/delete/patch/request(...)` | 8 | 4 | `src/systems/values/eval/library.blood` | covered: request rows; no support example in `support/` |
| `HttpInterceptor` | 0 | 0 | none | missing, not seen in fixtures |

Checked-in Angular fixture (`support/typescript/angular/example/expected/graph.txt`) shows
19 selector facts, 10 route nodes, template `CREATES`/`CALLS` links and `routerLink` /
`Router.navigate` links. The NgRx fixture shows `LoginPage.submit` reaching
`AuthEffects.login$`, `AuthEffects.logout$` and `authReducer`.

### RxJS

| Form | Count | Files | Current support | Status |
|---|---:|---:|---|---|
| `from "rxjs"` / `"rxjs/operators"` import | 1 | 1 | none | missing: import is external only |
| `.pipe(...)` | 2 | 1 | none | missing: treated as external call |
| `exhaustMap` / `map` call | 3 | 1 | none | missing: shows as `outside ext:rxjs/operators.*` |
| `Subject` / `BehaviorSubject` / `ReplaySubject` | 0 | 0 | none | missing, not seen in fixtures |
| `.subscribe(...)` | 0 | 0 | none | missing, not seen in fixtures |
| `of(` / `from(` / `forkJoin(` / `combineLatest(` / `timer(` | 0 | 0 | none | missing, not seen in fixtures |

### NgRx

| Form | Count | Files | Current support | Status |
|---|---:|---:|---|---|
| `createAction(...)` | 4 | 1 | `support/typescript/web/ngrx/rules.yaml` | covered: action creator |
| `props<...>()` | 3 | 1 | `support/typescript/web/ngrx/rules.yaml` | partial: `createAction` covered; `props` call stays outside |
| `createActionGroup(...)` | 1 | 1 | none | missing |
| `createEffect(...)` | 2 | 1 | `support/typescript/web/ngrx/rules.yaml` | covered: effect method |
| `ofType(...)` | 2 | 1 | `support/typescript/web/ngrx/rules.yaml` | covered: action listener |
| `createReducer(...)` | 1 | 1 | `support/typescript/web/ngrx/rules.yaml` | covered: reducer |
| `on(...)` | 2 | 1 | `support/typescript/web/ngrx/rules.yaml` | covered: reducer action listener |
| `store.dispatch(...)` | 6 | 1 | `support/typescript/web/ngrx/rules.yaml` + `src/languages/typescript/state/ngrx.blood` | covered: links dispatch to matching effect/reducer |
| `store.select(...)` / `createSelector(...)` / `createFeatureSelector(...)` | 0 | 0 | none | missing, not seen in fixtures |
| `createEntityAdapter` / `EntityState` | 0 | 0 | none | missing, not seen in fixtures |
| `provideStore` / `provideEffects` / `provideState` | 0 | 0 | none | missing, not seen in fixtures |

### Angular router

| Form | Count | Files | Current support | Status |
|---|---:|---:|---|---|
| `@angular/router` import | 7 | 7 | `support/typescript/angular/routes.yaml` | covered package |
| `Routes` type / route array | 12 | 6 | `support/typescript/angular/routes.yaml` | covered |
| route `path:` object | 16 | 6 | `support/typescript/angular/routes.yaml` | covered |
| route `component:` | 8 | 6 | `support/typescript/angular/routes.yaml` | covered: `ROUTES_TO` |
| `loadChildren:` | 7 | 2 | `support/typescript/angular/routes.yaml` | covered: lazy child routes joined |
| `loadComponent:` | 1 | 1 | `support/typescript/angular/routes.yaml` | covered: `ROUTES_TO` |
| `redirectTo:` | 1 | 1 | none | missing: redirect route `/old` is absent from graph |
| `canActivate` / guard | 1 | 1 | none | missing: guard class is not connected to route |
| `router.navigate(...)` | 3 | 1 | `support/typescript/angular/routes.yaml` | partial: absolute array links; relative/`relativeTo` left unresolved |
| `router.navigateByUrl(...)` | 1 | 1 | `support/typescript/angular/routes.yaml` | covered |
| `routerLink` attribute | 3 | 1 | `support/typescript/angular/routes.yaml` + `src/languages/typescript/routes/route_templates.blood` | covered: static, bound array, relative left unresolved |
| `ActivatedRoute` / `paramMap` / `snapshot` | 0 | 0 | none | missing, not seen in fixtures |
| `RouterModule.forRoot/forChild(...)` | 6 | 6 | `support/typescript/angular/routes.yaml` | covered as route-table entry point |
| `provideRouter(...)` | 0 | 0 | none | missing, not seen in fixtures |

### Angular forms

| Form | Count | Files | Current support | Status |
|---|---:|---:|---|---|
| `@angular/forms` import | 0 | 0 | none | missing |
| `FormsModule` / `ReactiveFormsModule` | 0 | 0 | none | missing |
| `FormBuilder` | 0 | 0 | none | missing |
| `FormGroup` / `FormControl` / `FormArray` | 0 | 0 | none | missing |
| `formControlName` / `formGroup` / `ngSubmit` | 0 | 0 | none | missing |
| `ngModel` / `[(ngModel)]` | 0 | 0 | none | missing |
| `Validators.*` | 0 | 0 | none | missing |

Angular forms have zero coverage in support tables and zero fixture occurrences. This is a
complete gap, not a partial one.

## Ranked gaps

Ranked by missing coverage in the epic areas first, then by forms present in the fixtures.
Each candidate is one bounded task with a proof sketch; no code is changed in this check.
Frequency is the fixture count from `## Counts`, not a real-repository count.

1. **Angular forms (reactive and template-driven).** Missing: all forms rows, 0 fixture
   occurrences; no folder. Candidate: add Angular forms rules and a bounded example in
   `support/typescript/angular/` (`rules.yaml`, optional `library.yaml`, `example/`) that
   records form declarations and template bindings. Proof sketch: input a component with
   `import { FormBuilder, FormGroup, Validators } from "@angular/forms"`,
   `form = this.fb.group({ email: ["", Validators.required] })`, and a template
   `<form [formGroup]="form" (ngSubmit)="save()"><input formControlName="email" [(ngModel)]="name">`;
   output facts/links for the form name `form`, control `email`, submit method `save`, and
   template binding names, with `formControlName` matching a control. Edge cases: a class
   named `FormBuilder` or `formControlName` without an `@angular/forms` import gives no
   form fact; a plain `<input>` with no binding gives nothing; both reactive and
   template-driven forms link to the component method; comment/attribute lookalikes are
   ignored. Proof command: run the support example and compare `expected/graph.txt`.
2. **RxJS streams and subscriptions.** Missing: `rxjs` has no support folder; imports are
   external, `.pipe` and `exhaustMap`/`map` are `outside ext:rxjs/operators.*` (1 import, 2
   pipe chains, 3 operator calls in fixtures). Candidate: add
   `support/typescript/web/rxjs/` (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`)
   for `Subject`/`BehaviorSubject`, creation helpers, `.pipe` operators and `.subscribe`.
   Proof sketch: input `subject = new Subject<string>()`, `this.subject.pipe(map(x =>
   x), takeUntil(this.destroy$)).subscribe(v => this.save(v))`; output a `Subject` node,
   links from the subscribing method to the subject/operator chain instead of only
   `outside ext:rxjs/...`, and `next`/`subscribe` links on the subject. Edge cases: a local
   class named `Subject` without an `rxjs` import gives nothing; operator names called
   without importing `rxjs` give nothing; chained pipe calls and comments are handled;
   `unsubscribe` is not a subject access.
3. **NgRx action groups and selectors.** Missing: `createActionGroup` (1 fixture call),
   `store.select`/`createSelector`/`createFeatureSelector` (0), `provideStore`/`provideEffects`
   (0); current support is `support/typescript/web/ngrx/` rules only. Candidate: extend
   `support/typescript/web/ngrx/rules.yaml` (and `library.yaml` if selector classes are
   needed) plus `example/` for `createActionGroup` and selector factories. Proof sketch:
   input `const group = createActionGroup({ source: "Auth", events: { ping: props<{ id: string }>() } })`,
   a reducer/effect listening to `group.ping`, and `this.store.select(selectAuth)`; output
   dispatch of `group.ping` reaches the reducer/effect, and `selectAuth` resolves to its
   selector function. Edge cases: a group event with no listener creates an action fact but
   no effect/reducer link; `otherStore.select` stays outside; a plain `createSelector` not
   imported from `@ngrx/store` gives nothing; `props` without `createAction*` gives no
   action.
4. **Angular redirect routes and guards.** Missing: `redirectTo` (1; `/old` route is absent
   from the graph) and `canActivate` (1; guard class not connected); router current support
   is `support/typescript/angular/routes.yaml` and `src/link/rules/routes.blood`. Candidate:
   extend the Angular route table/emission for `redirectTo` routes only (smallest slice),
   linking the route node to its target route. Proof sketch: input `{ path: "old", redirectTo:
   "login" }` under `/` alongside `{ path: "login", component: LoginComponent }`; output
   route `/old` with a redirect link to `/login` (one bounded change), and relative/absolute
   redirect targets resolved against the parent path. Edge cases: redirect target missing
   still emits the `/old` route without a target link; wildcard redirect `**` does not
   create a wrong path; child redirect joins the parent path; `loadChildren`/`loadComponent`
   routes and `routerLink` links remain unchanged. Guard work stays a separately bounded
   follow-up because it needs a new route-to-class link.
5. **Angular inline templates.** Missing: inline `template:` (1 fixture) produces no
   `template` fact and is skipped by `tpl_write`; external `templateUrl` works via
   `support/typescript/angular/rules.yaml` + `src/systems/templates/unit.blood`. Candidate:
   emit an inline-template fact and parse it with the existing template reader for
   component methods/pipes/tags. Proof sketch: input `@Component({ selector: "x", template:
   \`<button (click)="save()">{{ d | shortDate }}</button>\` }) class X { save() {} }`;
   output `X -IMPORTS/CALLS/CREATES` links to `save` and `shortDate` as the external HTML
   example does. Edge cases: escaped backticks/`${}` text; empty template gives no link;
   a non-`@Component` class with `template:` gives no fact; external `templateUrl` output
   is unchanged.
6. **Angular `HttpClient` support folder alignment.** Present: 4 imports, 4 constructor
   injections, 8 `http.*` calls work in `src/systems/values/eval/classes.blood` and
   `library.blood`, but Angular knowledge is outside `support/`, there is no
   `@angular/common/http` package record or support example. Candidate: record
   `@angular/common/http` in `support/typescript/angular/about.yaml` and add a minimal
   support example (or library entry) so the folder owns the framework name while the
   values engine stays generic. Proof sketch: index an example importing `HttpClient` from
   `@angular/common/http`, `constructor(private http: HttpClient) {}`, `this.http.get("/api/orders")`;
   output an HTTP request node and a `REQUESTS`/caller link consistent with
   `examples/openapi-requests/ui/orders.ts`; edge cases: a class named `HttpClient` without
   the Angular import gives no request; `http.request("GET", url)` still emits one request;
   non-`http` receiver calls do not. This is a consistency/small gap, not a new form.

## Commands

Fixture file list (44 files):

```sh
cd "$(git rev-parse --show-toplevel)"
find support/typescript/angular/example/src support/typescript/web/ngrx/example/src \
  -type f \( -name '*.ts' -o -name '*.html' \) | sort
printf '%s\n' examples/openapi-requests/ui/orders-service.ts \
  examples/openapi-requests/ui/orders.ts examples/openapi-requests/ui/shipping.ts \
  examples/search-decorators/angular/orders.component.ts \
  examples/shared-folder/web/page.ts examples/together/versioned-base-url-join/web/order.service.ts
```

Occurrence counts over those 44 files (same definitions as `## Counts`):

```sh
python3 - <<'PY'
import os, re
files = []
for root in ('support/typescript/angular/example/src', 'support/typescript/web/ngrx/example/src'):
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(('.ts', '.html')):
                files.append(os.path.join(dp, f))
files += [
    'examples/openapi-requests/ui/orders-service.ts',
    'examples/openapi-requests/ui/orders.ts',
    'examples/openapi-requests/ui/shipping.ts',
    'examples/search-decorators/angular/orders.component.ts',
    'examples/shared-folder/web/page.ts',
    'examples/together/versioned-base-url-join/web/order.service.ts',
]
files = sorted(set(files))
rows = [
    ('A1 @Component', r'@Component\s*\('),
    ('A2 @Injectable', r'@Injectable\s*\('),
    ('A3 @Directive', r'@Directive\s*\('),
    ('A4 @Pipe', r'@Pipe\s*\('),
    ('A5 @NgModule', r'@NgModule\s*\('),
    ('A6 templateUrl', r'\btemplateUrl\s*:'),
    ('A7 inline template', r'\btemplate\s*:'),
    ('A8 selector', r'\bselector\s*:'),
    ('A9 constructor injection', r'constructor\s*\('),
    ('A10 standalone true', r'\bstandalone\s*:\s*true'),
    ('A11 signals/input/output', r'\b(input|output|signal|computed|effect|model)\s*\('),
    ('A12 @Input/@Output', r'@(Input|Output)\s*\('),
    ('A13 lifecycle', r'\bng(OnInit|OnDestroy|OnChanges|AfterViewInit)\s*\('),
    ('H1 common/http import', r'from\s+[\'"]@angular/common/http[\'"]'),
    ('H2 HttpClient', r'\bHttpClient\b'),
    ('H3 http verb', r'\.http\.(get|post|put|delete|patch|request)\s*\('),
    ('H4 HttpInterceptor', r'\bHttpInterceptor\b'),
    ('X1 rxjs import', r'from\s+[\'"]rxjs'),
    ('X2 pipe', r'\.pipe\s*\('),
    ('X3 RxJS operators', r'\b(exhaustMap|map)\s*\('),
    ('X4 Subject', r'\b(Subject|BehaviorSubject|ReplaySubject)\b'),
    ('X5 subscribe', r'\.subscribe\s*\('),
    ('X6 creation helpers', r'(?<![A-Za-z0-9_$])(of|from|forkJoin|combineLatest|timer)\s*\('),
    ('N1 createAction', r'\bcreateAction\s*\('),
    ('N2 createActionGroup', r'\bcreateActionGroup\s*\('),
    ('N3 props', r'\bprops\s*<'),
    ('N4 createEffect', r'\bcreateEffect\s*\('),
    ('N5 ofType', r'\bofType\s*\('),
    ('N6 createReducer', r'\bcreateReducer\s*\('),
    ('N7 on', r'\bon\s*\('),
    ('N8 dispatch', r'\.dispatch\s*\('),
    ('N9 selectors', r'\.select\s*\(|\bcreateSelector\s*\(|\bcreateFeatureSelector\s*\('),
    ('N10 entities', r'\b(createEntityAdapter|EntityState)\b'),
    ('N11 provideStore/Effects/State', r'\bprovide(Store|Effects|State)\s*\('),
    ('R1 router import', r'from\s+[\'"]@angular/router[\'"]'),
    ('R2 Routes', r'\bRoutes\b'),
    ('R3 route path', r'\bpath\s*:'),
    ('R4 route component', r'\bcomponent\s*:'),
    ('R5 loadChildren', r'\bloadChildren\s*:'),
    ('R6 loadComponent', r'\bloadComponent\s*:'),
    ('R7 redirectTo', r'\bredirectTo\s*:'),
    ('R8 guard', r'\b(canActivate|canDeactivate|canMatch)\s*:'),
    ('R9 navigate', r'\.navigate\s*\('),
    ('R10 navigateByUrl', r'\.navigateByUrl\s*\('),
    ('R11 routerLink', r'\brouterLink\b'),
    ('R12 ActivatedRoute', r'\b(ActivatedRoute|paramMap|queryParamMap|snapshot)\b'),
    ('R13 RouterModule forRoot/forChild', r'RouterModule\.(forRoot|forChild)\s*\('),
    ('R14 provideRouter', r'\bprovideRouter\s*\('),
    ('F1 forms import', r'from\s+[\'"]@angular/forms[\'"]'),
    ('F2 form modules', r'\b(FormsModule|ReactiveFormsModule)\b'),
    ('F3 FormBuilder', r'\bFormBuilder\b'),
    ('F4 FormGroup/Control/Array', r'\bForm(Group|Control|Array)\b'),
    ('F5 form bindings', r'\b(formControlName|formGroup|ngSubmit)\b'),
    ('F6 ngModel', r'\bngModel\b'),
    ('F7 Validators', r'\bValidators\.'),
]
text = [open(f).read() for f in files]
print('files', len(files))
for name, pat in rows:
    occ = sum(len(re.findall(pat, s)) for s in text)
    nfiles = sum(bool(re.search(pat, s)) for s in text)
    print(f'{name:38} {occ:3} {nfiles:3}')
PY
```

Document proof (checked before the write-up was committed):

```sh
. tools/env.sh && test -f docs/plan/checks/typescript/angular-ecosystem.md \
  && grep -q '^## Counts' docs/plan/checks/typescript/angular-ecosystem.md \
  && grep -q '^## Ranked gaps' docs/plan/checks/typescript/angular-ecosystem.md \
  && ! python3 tools/limits.py | grep allowed
```

## Open

- Real-repository frequencies are not known: no public Angular repository is available in
  this offline environment, so the counts are fixture counts only. A follow-up check needs
  three public Angular projects (one small standalone app, one NgRx app, one forms-heavy
  app) to turn the fixture presence table into real frequency counts.
- Angular forms has zero fixture occurrence and zero code support; its real-repository
  frequency is the largest unknown and should be measured first.
- RxJS Subjects/subscriptions, NgRx selectors/entities/providers, Angular standalone
  components/signals/`@Input`/`@Output`, `ActivatedRoute`, guards and `provideRouter` are
  absent from the fixtures; their gaps are listed as missing but not counted from real use.
- `HttpClient` is implemented in `src/systems/values/*` rather than under `support/`; this
  check did not move it because no program or support rule changes are allowed here.
