# Check on Django and DRF depth

Checked 2026-12-31. This checkout has no external Django or DRF project corpus, so the
frequencies below are occurrences in the 41 Python fixture files under
`support/python/django/orm/` and `support/python/django/rest-framework/`. They measure
the forms already written down in the support examples, not prevalence in production
repositories. Real-repository frequency is not known and needs a public Django/DRF
project before wider implementation. Coverage was read from the fixture sources and
their `expected/graph.txt` files.

## Commands used

```sh
. tools/env.sh
find support/python/django/orm support/python/django/rest-framework -name '*.py' | wc -l  # 41
grep -RIn --include='*.py' -E '\.objects\.[a-z_]+\(' support/python/django/orm support/python/django/rest-framework | wc -l  # 26
grep -RIn --include='*.py' -E '^class .*ViewSet|^class .*ModelSerializer|^class .*Serializer' support/python/django/orm support/python/django/rest-framework | wc -l  # 18
grep -RIn --include='*.py' -E '\.objects\.(create|bulk_create|update_or_create|get_or_create|bulk_update)\(' support/python/django/orm support/python/django/rest-framework | wc -l  # 7
grep -RIn --include='*.py' -E 'Migration\(migrations\.Migration\)|migrations\.(CreateModel|AddField|AlterField|RemoveField|DeleteModel|RenameModel|RunPython)|ModelForm|permission_classes|BasePermission|has_permission|has_object_permission' support/python/django/orm support/python/django/rest-framework | wc -l  # 0
```

The counts in the tables are direct regex occurrences in those 41 files; a frequency of
`0` means the form is absent from the checked fixtures, not absent from real projects.
`Keep` below means the fixture's lookalike produces no wrong link.

## Counts

### Django ORM

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `models.Model`, project abstract base, `AbstractBaseUser`/`AbstractUser` model class | 10 | covered: table node and `MAPS_TO`; custom user models included | `support/python/django/orm/` |
| `Meta.abstract = True` | 1 | covered: no table for the abstract class | `support/python/django/orm/` |
| `Meta.db_table` | 2 | covered: table name override | `support/python/django/orm/` |
| custom manager class or manager assignment | 6 | covered: manager type and model owner | `support/python/django/orm/` |
| `ForeignKey` / `related_name` declaration | 3 | covered: reverse relation type; scalar lookalike ignored | `support/python/django/orm/` |
| manager reads `objects.all/filter/order_by/get` | 17 | covered: `READS` | `support/python/django/orm/` |
| queryset read chain `.first()` | 3 | covered: `READS` | `support/python/django/orm/` |
| reverse relation read `.items.all()` | 1 | covered: `READS` related model table | `support/python/django/orm/` |
| manager writes `create/bulk_create/update_or_create/get_or_create/bulk_update` | 7 | covered: `WRITES` | `support/python/django/orm/` |
| instance `save` / `delete` | 6 | covered: `WRITES` | `support/python/django/orm/` |
| queryset writes `.filter(...).update/delete` | 2 | covered: `READS` and `WRITES` | `support/python/django/orm/` |
| lookalike scalar FK `.owner.all()` and non-model `Ghost.objects.*` | 2 | Keep: no link | `support/python/django/orm/` |

### Django migrations

No migration file is present in the checked fixtures.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `class Migration(migrations.Migration)` | 0 | missing | none |
| `migrations.CreateModel/AddField/AlterField/RemoveField/DeleteModel/RenameModel/RunPython` | 0 | missing | none |
| migration `dependencies` / `initial` metadata | 0 | missing | none |

### Django admin

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `@admin.register(Model)` | 1 | partial: generic outside `CALLS` and import only; no admin-to-model link | none |
| `class X(admin.ModelAdmin)` | 1 | partial: generic outside `EXTENDS` only; no admin mapping | none |
| `list_display`, `search_fields` and other admin options | 2 | partial: extracted as plain fields only; no admin semantics | none |
| `admin.site.urls` include | 2 | missing: no admin route/endpoint | none |

The admin fixture lives at `support/python/django/orm/example/users/admin.py`; there is
no admin rule folder. The rest-framework fixture also includes `admin.site.urls`.

### Django forms

No form file is present in the checked fixtures.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `forms.ModelForm` / `forms.Form` / formset subclass | 0 | missing | none |
| form fields/widgets, `clean`, `form.save()` | 0 | missing | none |

### DRF viewsets

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| plain `ViewSet` class | 3 | covered: routed methods become endpoints | `support/python/django/rest-framework/` |
| `ModelViewSet` | 5 | covered: standard actions and router endpoints; table reads/writes via serializer/queryset | `support/python/django/rest-framework/`, `support/python/django/orm/` |
| `ReadOnlyModelViewSet` | 3 | covered: GET collection/item endpoints and table read | `support/python/django/rest-framework/`, `support/python/django/orm/` |
| `GenericViewSet` with mixins | 1 | covered: mixin actions become GET endpoints | `support/python/django/rest-framework/` |
| `router.register` (`DefaultRouter` and `SimpleRouter`) | 9 | covered: prefixes, basenames, nested parameter patterns, include mounts | `support/python/django/rest-framework/` |
| `@action` customization (`detail`, `methods`, `url_path`, regex params) | 5 | covered: endpoint method and address | `support/python/django/rest-framework/` |
| `ViewSet.as_view({...})` action map | 2 | covered: explicit verb to method endpoints | `support/python/django/rest-framework/` |
| `@api_view([...])` function view | 1 | covered: verb endpoints and handler link | `support/python/django/rest-framework/` |

### DRF serializers

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `ModelSerializer` with nested `Meta.model` | 5 | covered: serializer model map; `save()` gives model `WRITES` | `support/python/django/rest-framework/`, `support/python/django/orm/` |
| plain `Serializer` | 1 | covered: `MAY_CALL` create/update, no guessed table | `support/python/django/rest-framework/` |
| `serializer_class` attribute | 4 | covered: view to serializer model | `support/python/django/rest-framework/`, `support/python/django/orm/` |
| `queryset` attribute | 4 | covered: view table read | `support/python/django/rest-framework/`, `support/python/django/orm/` |
| `get_serializer_class()` returns | 1 | covered: multiple serializer models unioned | `support/python/django/rest-framework/` |
| `get_serializer`, `get_object`, `get_queryset`, `filter_queryset` calls | 6 | covered: serializer/model/queryset type and reads | `support/python/django/rest-framework/` |
| `serializer.is_valid()` | 3 | covered: call link | `support/python/django/rest-framework/` |
| `serializer.save()` | 5 | covered: model `WRITES`, `MAY_CALL` serializer create/update | `support/python/django/rest-framework/` |
| custom serializer `create` / `update` | 4 | covered: `MAY_CALL` from `save()` | `support/python/django/rest-framework/` |

### DRF permissions

No permission declaration is present in the checked fixtures.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `permission_classes = [...]` on view/viewset | 0 | missing | none |
| `@permission_classes([...])` on function view | 0 | missing | none |
| `get_permissions()` returning permission classes | 0 | missing | none |
| `BasePermission` subclass with `has_permission` / `has_object_permission` | 0 | missing (definitions exist only as generic classes/functions) | none |
| built-in permission names (`IsAuthenticated`, `IsAdminUser`, `DjangoModelPermissions`, `AllowAny`) | 0 | missing | none |

## Ranked gaps

Ranked by checked-fixture evidence first, then by the graph surface already present in
the fixtures. Production frequency is not known, so the first task should be confirmed
on a public Django/DRF repository before broader work.

1. **Django admin registration to model and table (partial coverage, 4 admin rows / 6 fixture occurrences).**
   Goal: an admin class registered with `@admin.register(User)` or declaring
   `model = User` links to its model/table, and literal admin options attach to the admin
   class; `admin.site.urls` stays a route include without invented endpoints.
   Folders: new `support/python/django/admin/` (`about.yaml`, `rules.yaml`, `example/`);
   reuse `support/python/django/orm/` for model/table resolution.
   Proof sketch: input `@admin.register(Note) class NoteAdmin(admin.ModelAdmin):
   list_display = ("text",)` gives `NoteAdmin` linked to `Notes`/`notes_note` and a
   literal `list_display` field. Edge cases: `admin.register(Unknown)` gives no link;
   a plain `admin.ModelAdmin` subclass with no `model`/registration gives no model link;
   `admin.site.urls` alone gives no guessed admin endpoint.
2. **DRF permissions on views, actions and custom permission classes (0 declarations; 12 ViewSet classes, 5 `@action`, 1 `@api_view` in fixtures).**
   Goal: literal `permission_classes` list and `@permission_classes([...])` attach
   permission classes to their view/action, `get_permissions()` literal returns are
   followed, and a `BasePermission` subclass with `has_permission` /
   `has_object_permission` is recognized as a permission definition.
   Folders: `support/python/django/rest-framework/` (`rules.yaml`, `library.yaml` if
   needed, `example/`); `src/languages/python/rest.blood` only if action-level
   attribution needs it.
   Proof sketch: add `permission_classes = [IsAuthenticated]` to a `ModelViewSet` and
   `class IsOwner(BasePermission): def has_permission(...)`; expected has a view/action
   link to `IsAuthenticated` and the `IsOwner.has_permission` function. Edge cases:
   dynamic `permission_classes = get_permissions()` gives no guessed class; unknown
   imported name stays unresolved; `AllowAny` is an explicit empty permission list, not
   a guessed custom class.
3. **Django migration `CreateModel` and `AddField` table facts (0 fixture files).**
   Goal: a literal `migrations.CreateModel(name="...")` in a `Migration` subclass gives
   the normal table node shared with Django models, and a literal `AddField` does not
   create a second table; `DeleteModel`/`RenameModel` are left for a later slice.
   Folders: new `support/python/django/migrations/` (`about.yaml`, `rules.yaml`,
   `example/`); reuse `support/python/django/orm/` table naming.
   Proof sketch: `class Migration(migrations.Migration): operations =
   [migrations.CreateModel(name="Note", fields=[])]` gives table `notes_note`; a model
   `class Note(models.Model)` in the same fixture shares that node. Edge cases: dynamic
   migration name gives no table; ordinary project class `CreateModel(...)` gives none;
   `RunPython` gives no guessed table; migration file outside a Django app still uses
   the same literal name rule only when it is a `Migration` subclass.
4. **Django `ModelForm` model map and form save writes (0 fixture forms).**
   Goal: `forms.ModelForm` with nested `Meta.model` maps the form to its model/table,
   and `form.save()` writes that table; plain `forms.Form` and `form.save(commit=False)`
   do not create a write.
   Folders: new `support/python/django/forms/` (`about.yaml`, `rules.yaml`, `example/`);
   reuse model/serializer model lookup in `support/python/django/orm/` and
   `src/languages/python/rest.blood` only if needed.
   Proof sketch: input `class NoteForm(forms.ModelForm): class Meta: model = Note; fields =
   ["text"]` plus `f = NoteForm(request.POST); if f.is_valid(): f.save()` gives
   `NoteForm` mapped to `Note`/`notes_note` and the view function `WRITES notes_note`.
   Edge cases: `forms.Form` gives no model/table write; `commit=False` gives no write;
   `Meta.model = Unknown` gives no link; direct `NoteForm(data=...)` without save gives
   no write.
