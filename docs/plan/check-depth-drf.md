# Check on real use: Django REST framework depth

Checked 2026-12-31. Scope: DRF viewsets, serializers, routers and permissions.
No Django REST framework project is present in the local public corpora, and no
private repository was read. The frequency counts below therefore come from the
DRF support example `support/python/django/rest-framework/example/` (the
`support/python/django/orm/auth/example/` and `.../orm/data/example/` examples
also contain DRF viewsets/serializers). They are example frequencies,
not real-repository frequencies; real-repository frequency is **not known** and
must be measured again when a public DRF corpus is available. Coverage and
missing-form findings come from reading `support/python/django/rest-framework/`
and the Python implementation in `src/languages/python/{rest,routes_targets,routes_boxes,routes_addr,orm}.blood`.

## Commands used

```sh
. tools/env.sh
E=support/python/django/rest-framework/example
grep -rhE '^class .*ViewSet' "$E" | wc -l                         # 8 viewset classes
grep -rh '@action' "$E" | wc -l                                   # 5 custom actions
grep -rhE '^class .*Serializer' "$E" | wc -l                      # 4 serializer classes
grep -rh '\.register(' "$E" | wc -l                               # 8 router registrations
grep -rhE '(DefaultRouter|SimpleRouter)\(' "$E" | wc -l           # 4 router instances
grep -rn 'include(.*router\|include(alt_router' "$E" | wc -l      # 6 router includes
grep -rn 'as_view' "$E" | grep -v expected | wc -l                # 3 as_view calls
grep -rni 'permission' "$E" || true                               # 0 occurrences
grep -c '^endpoint http:' "$E/expected/graph.txt"                 # 57 endpoints
grep -c 'IMPLEMENTS-> http:' "$E/expected/graph.txt"              # 57 endpoint links
grep -rn 'permission\|Permission' support/python/django/rest-framework src/languages/python/rest.blood || true  # 0
grep -rh '\.save()' "$E" | wc -l                                  # 7 save calls (5 serializer, 2 model)
grep -rn 'get_serializer_class\|get_serializer\|get_object\|filter_queryset' "$E" | grep -v expected
```

## Counts

All four categories live under `support/python/django/rest-framework/`
(`about.yaml`, `rules.yaml`, `example/`). The folder is `support/python/django/rest-framework/`
even where the behavior is implemented in `src/languages/python/rest.blood`.

### Viewsets

Frequency = occurrences in the support example. Coverage = behavior seen in
`example/expected/graph.txt`.

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `ModelViewSet` class | 3 | `support/python/django/rest-framework/` | Covered: CRUD router endpoints and read/write links |
| `ReadOnlyModelViewSet` class | 1 | `support/python/django/rest-framework/` | Covered: collection/item GET only |
| `GenericViewSet` + `ListModelMixin`/`RetrieveModelMixin` | 1 | `support/python/django/rest-framework/` | Covered: mixin base determines offered actions |
| `ViewSet` class with explicit methods | 3 | `support/python/django/rest-framework/` | Covered: method names map to router actions where implemented |
| `@action(detail=True, methods=[...], url_path=...)` | 1 | `support/python/django/rest-framework/` | Covered: item path, verb and handler link |
| `@action(detail=False, ...)` | 4 | `support/python/django/rest-framework/` | Covered: collection path, verb and handler link |
| `@action` explicit `methods` list | 4 | `support/python/django/rest-framework/` | Covered: one endpoint per verb |
| `@action` default verb (`GET`) | 1 | `support/python/django/rest-framework/` | Covered |
| `@action` explicit `url_path` | 4 | `support/python/django/rest-framework/` | Covered, including regex capture groups |
| `@action` default `url_path` (method name) | 1 | `support/python/django/rest-framework/` | Covered |
| `lookup_field = "uuid"` changes item parameter | 1 | `support/python/django/rest-framework/` | Covered: `{uuid}` item path |
| `as_view({"verb": "method"})` mapping | 3 mappings in 2 calls | `support/python/django/rest-framework/` | Covered: mapped methods get `IMPLEMENTS` links |
| `lookup_value_regex` | 1 | `support/python/django/rest-framework/` | No effect on endpoint names; ignored |
| `get_serializer_class` returning several serializers | 1 | `support/python/django/rest-framework/` | Covered: view reads/writes each returned serializer's model |
| `self.get_object()` / `self.get_serializer()` / `self.filter_queryset()` | 5 call sites | `support/python/django/rest-framework/` | Covered: typed receiver gives read/write links |
| `@action(url_name=...)` / `@action(serializer_class=...)` | 0 | `support/python/django/rest-framework/` | Not modeled; no graph fact for URL names, action serializer not used |

### Serializers

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `serializers.ModelSerializer` with `Meta.model` | 3 | `support/python/django/rest-framework/` | Covered: model, table, view reads/writes |
| Plain `serializers.Serializer` with no model | 1 | `support/python/django/rest-framework/` | Covered: `save()` gives `MAY_CALL` to `create`/`update`, no table write |
| Custom `create` / `update` methods | 4 methods in 2 classes | `support/python/django/rest-framework/` | Covered: `MAY_CALL` from serializer `save()` |
| `serializer.save()` in a view | 5 | `support/python/django/rest-framework/` | Covered: `WRITES` model table and `MAY_CALL` hooks |
| Serializer class not named directly (serializer variable) | 3 | `support/python/django/rest-framework/` | Covered: local variable followed to serializer type |
| `get_serializer()` return used for `save()` | 2 | `support/python/django/rest-framework/` | Covered via view serializer type |
| Nested serializer field / `many=True` / `source=...` | 0 | `support/python/django/rest-framework/` | Not modeled: only `Meta.model` and `save()` are read |
| `validate` / `validate_<field>` hooks | 0 | `support/python/django/rest-framework/` | Not modeled: only `create`/`update` get `MAY_CALL` |
| `SerializerMethodField` methods | 0 | `support/python/django/rest-framework/` | Not modeled |

### Routers

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `DefaultRouter()` | 3 | `support/python/django/rest-framework/` | Covered |
| `SimpleRouter()` | 1 | `support/python/django/rest-framework/` | Covered |
| `router.register(prefix, ViewSet, basename=...)` | 8 | `support/python/django/rest-framework/` | Covered: prefix, viewset type and endpoints; `basename` accepted but produces no fact |
| Regex prefix with named group | 1 | `support/python/django/rest-framework/` | Covered: `(?P<company_pk>...)` becomes `{company_pk}` |
| Same router included at two prefixes | 2 prefixes (`v1/`, `v2/`) | `support/python/django/rest-framework/` | Covered: one endpoint set per mounted prefix |
| `include(router.urls)` | 5 | `support/python/django/rest-framework/` | Covered, including a router in another module and two prefixes |
| `include("module.routers")` string target | 1 | `support/python/django/rest-framework/` | Covered: prefix joins router endpoints |
| `@action` routes under registered router | 5 | `support/python/django/rest-framework/` | Covered |
| Custom router subclass (`class MyRouter(DefaultRouter)`) | 0 | `support/python/django/rest-framework/` | Missing: only `DefaultRouter`/`SimpleRouter` constructors are accepted (`routes_targets.blood`) |
| Keyword `register(prefix=..., viewset=...)` | 0 | `support/python/django/rest-framework/` | Missing: registration reads positional prefix/viewset only |
| `router.register` with unknown/unfollowed prefix or viewset | 0 | `support/python/django/rest-framework/` | Counted as unresolved, no guessed endpoint |

### Permissions

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `permission_classes = [...]` on a view/viewset | 0 | none | Missing: no rule, fact or linker code |
| `get_permissions()` override returning permission instances | 0 | none | Missing |
| Built-in permission classes (`AllowAny`, `IsAuthenticated`, `IsAdminUser`, `IsAuthenticatedOrReadOnly`, `DjangoModelPermissions`, `DjangoObjectPermissions`) | 0 | none | Missing: no library/rule entries |
| Project permission class (`HasPermission(BasePermission)` with `has_permission`/`has_object_permission`) | 0 | none | Missing |
| `authentication_classes = [...]` on a view/viewset | 0 | none | Missing |
| `@permission_classes([...])` function decorator | 0 | none | Missing |

`support/python/django/rest-framework/rules.yaml` has only the six viewset
action rules; grep finds no `permission` occurrence in the support folder or
`src/languages/python/rest.blood`. Permission frequency in real repositories is
not known because no real DRF project is available locally.

## Ranked gaps

Ranking uses the local evidence: entire missing category first, then code-confirmed
forms whose absence is bounded. Real-repository frequency is not known.

### 1. View/viewset permission declarations (whole category, 0 covered)

**Gap.** `permission_classes = [IsAuthenticated, IsOwner]` and
`get_permissions()` are not read at all. No guard fact or permission link exists
for DRF views.

**First bounded task candidate.** Record view permission names as a `guard` fact
on the DRF view class, using the written names and resolving project permission
classes where possible.

- Folders: `support/python/django/rest-framework/rules.yaml` +
  `support/python/django/rest-framework/example/`; `src/languages/python/rest.blood`
  (or the Python linker hook for class facts).
- Input: `class NoteViewSet(ModelViewSet): permission_classes = [IsAuthenticated, IsOwner]`.
- Output: `fact NoteViewSet guard = IsAuthenticated, IsOwner` (names in source
  order, duplicates removed) and no permission names for a view without one.
- Edge cases: empty list gives no fact; a variable/dynamic list gives no guessed
  names; a view with `permission_classes` inherited from a project base class
  keeps the inherited fact; a class that is not a DRF view gives no fact;
  `get_permissions()` returning `[IsOwner()]` records `IsOwner` on the method or
  view; built-in and project classes are both named as written.
- Proof sketch: add the input above plus a negative class
  `class PlainView(View): permission_classes = [IsAuthenticated]` to the DRF
  support example; run `python3 tools/examples.py python/django/rest-framework` and
  check the expected graph has exactly one new guard line for `NoteViewSet`.

### 2. Custom router subclasses (0 observed, code-confirmed missing)

**Gap.** `rt_router_init_ok` accepts only a call whose imported simple type name
is `DefaultRouter` or `SimpleRouter`; a project router subclass produces no
endpoints even when it registers viewsets.

**First bounded task candidate.** Accept a project class whose base chain reaches
`DefaultRouter` or `SimpleRouter` as a router constructor.

- Folders: `src/languages/python/routes_targets.blood`;
  `support/python/django/rest-framework/example/orders/routers.py`.
- Input: `class AppRouter(DefaultRouter): pass; router = AppRouter(); router.register(r"orders", OrderViewSet, basename="order")`.
- Output: the same `http:GET:/api/orders` and item endpoints as `DefaultRouter`.
- Edge cases: direct `DefaultRouter`/`SimpleRouter` unchanged; a subclass of an
  unrelated class gives no endpoints; a router variable with an unknown
  constructor gives no guessed endpoint; include prefix still joins.
- Proof sketch: add `AppRouter` registration beside the existing one in the DRF
  example, run the example and verify one endpoint set and handler links.

### 3. Keyword arguments to `router.register` (0 observed, code-confirmed missing)

**Gap.** Router processing takes positional arguments (prefix at index 2, viewset at index 3).
A keyword registration makes `grafel index` fail in `stage-lean-resolve` (`corrupt data at byte 2`).

**First bounded task candidate.** Read `prefix` and `viewset` by keyword name as
well as by position.

- Folders: `src/languages/python/routes_targets.blood`; DRF support example.
- Input: `router.register(prefix=r"reports", viewset=views.ReportViewSet, basename="report")`.
- Output: same endpoints as the positional registration, linked to `ReportViewSet`.
- Edge cases: mixed positional/keyword arguments follow Python rules; missing or
  unknown prefix/viewset gives no endpoint and one unresolved; non-literal prefix
  gives no guess; `basename` remains accepted without a fact.
- Proof sketch: rewrite one existing registration with keyword names; it fails
  now, and after the change the expected graph must equal the positional baseline.

### 4. Serializer validation hooks (0 observed, code-confirmed missing)

**Gap.** `serializer.save()` emits `MAY_CALL` only to the serializer's own
`create` and `update`; `validate`, `validate_<field>`, and `to_internal_value`
are not linked.

**First bounded task candidate.** Link `serializer.save()` to project serializer
validation methods declared on the serializer class.

- Folders: `src/languages/python/rest.blood`; DRF support example serializer.
- Input: `class NoteSerializer(ModelSerializer): def validate(self, attrs): ...; def validate_title(self, value): ...`
  plus `serializer.save()` in a view.
- Output: `MAY_CALL` from the view method to both validation methods at the
  `save()` line, in addition to existing model `WRITES` / `create`/`update` links.
- Edge cases: validation methods on a base serializer are followed through
  project inheritance; a plain `serializers.Serializer` follows the same link;
  a dynamically named method or non-project serializer gives no link; no write
  is added when the serializer has no `Meta.model`.
- Proof sketch: add `validate` and `validate_title` to `NoteSerializer` in the
  example, run `python3 tools/examples.py python/django/rest-framework`, and check the
  new `MAY_CALL` lines plus unchanged `WRITES notes_note`.

### 5. Authentication declarations (0 observed, code-confirmed missing)

**Gap.** `authentication_classes = [TokenAuthentication]` is not read, so clients
cannot see which authentication a view uses. Same absence as permissions.

**First bounded task candidate.** Record literal `authentication_classes` entries
as an authentication fact on the view class, mirroring the permission fact from
task 1.

- Folders: `support/python/django/rest-framework/` and
  `src/languages/python/rest.blood`; same example.
- Input: `class NoteViewSet(ModelViewSet): authentication_classes = [TokenAuthentication]`.
- Output: one view-level fact naming `TokenAuthentication`; no fact for a class
  without the field.
- Edge cases: empty/dynamic lists give no fact; multiple entries keep source
  order; subclass inheritance keeps the fact; non-DRF views give no fact.
- Proof sketch: add one authentication class to the DRF example and verify one
  new fact line and no change to endpoints or table links.

## Open

- Real-repository counts for all four categories are **not known**: no public
  DRF project is in the local corpora. Re-run the same grep/SQL counts on at
  least one real DRF repository before sizing these tasks.
- Nested serializer fields (`many=True`, `source=...`, `SerializerMethodField`)
  and `@action(serializer_class=...)` were not converted into bounded tasks here
  because the graph has no existing relation for nested serializer composition
  and no local use evidence; check real usage first.
- `@action(url_name=...)` has no graph fact for reverse URL names and is left out;
  it does not affect endpoint addresses and was not ranked.
