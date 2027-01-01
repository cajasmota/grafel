# Check on real projects: Django and DRF fields, relations, migrations, access, throttling, errors

Checked 2026-12-31 against `django-realworld` and `netbox` in
`~/Developer/grafel-work/corpora/`. Both projects were indexed with the present
`./grafel index` into a fresh directory (`graph.db`). "In the source" is read
with the commands below, never from a graph. "In the graph" is read from that
index with `sqlite3`. The old claims are from the old generated documents
`old-grafel/docs/coverage/detail/lang.python.orm.django.md`,
`lang.python.framework.django.md`, `lang.python.framework.django-drf.md`, and
`old-grafel/docs/coverage/registry.json` (same content as commit
`09e3ddc7669c12fea7f2fca72c23ee664b74deee` of the main line). `git show
origin/main:docs/coverage/detail/lang.python.framework.django.md` fails in this
worktree (`fatal: invalid object name 'origin/main'`), so the local copy of the
old documents was read instead.

Main source means Python files excluding tests and migrations; migration rows
mean non-`__init__.py` files under `migrations/` that define `class Migration`.
The graph counts include whatever the indexer read, including test/dummy files
in `netbox`; those extras are named below.

## Counting rules

- A **model class** is a class whose base chain resolves to Django
  `models.Model`/`AbstractBaseUser`. A concrete model has no
  `Meta.abstract = True` in its own body.
- **Association** means a `ManyToManyField` declaration; **foreign key** means
  a `ForeignKey` or `OneToOneField` declaration. A target link is the old
  field-level `REFERENCES` or model-level `GRAPH_RELATES` relation. Raw `field`
  rows in the present graph carry only a name and class line; `field.type` is
  empty for every row in both databases.
- **Migration parsing** counts migration files, `migrations.<Op>(` operation
  calls, and two-element entries in `dependencies`. A hit needs per-file
  operations/dependencies/sequence metadata, not only a class named `Migration`.
- **Serializer fields** counts class-body assignments in classes whose base
  chain reaches DRF `Serializer`/`RelatedField`; also counted separately are
  `SerializerMethodField` declarations and entries in `Meta.fields`. A hit
  needs type, direction (`read_only`/`write_only`), `source`/`required`/
  `allow_null` and target binding, not only the field name.
- An **auth guard site** is one `@login_required`/`@permission_required`/
  `@permission_classes` decorator, one auth mixin in a view class base
  (`LoginRequired`/`PermissionRequired`/`UserPassesTest`, excluding mixin
  definitions), one class `permission_classes` assignment, one `get_permissions`
  method, or one `DEFAULT_PERMISSION_CLASSES` settings entry.
- A **throttle site** is a real `throttle_classes`/`throttle_scope` attribute,
  `@throttle_classes`/`@ratelimit` decorator, `DEFAULT_THROTTLE_RATES` entry, or
  custom `*Throttle` class; comments are excluded.
- An **error-flow event** is one typed `raise` statement or one typed exception
  token in an `except` clause (a tuple contributes one token per type), matching
  the old claim. Bare `except:` and bare `raise` are excluded and counted
  separately.

## Table at the top

| Ability (old status) | In the source (django-realworld / netbox) | In the graph (django-realworld / netbox) | Verdict |
|---|---:|---:|---|
| `model_extraction` (full) | 6 model classes (5 concrete, 1 abstract) / 195 (148 concrete, 47 abstract) | 5 tables, 5 `MAPS_TO` / 153 tables, 153 `MAPS_TO` (all 148 main concrete plus 5 test/dummy table links) | **same** |
| `association_extraction` (full) | 3 / 44 `ManyToManyField` declarations | 0 association/target links / 0 (raw untyped `field` rows exist; no relation link kind) | **missing** |
| `foreign_key_extraction` (full) | 4 / 239 `ForeignKey`+`OneToOneField` declarations | 0 target links / 0 (raw untyped `field` rows exist; `rel_rows_present` = 7 / 283 total relation rows) | **missing** |
| `migration_parsing` (full) | 7 files, 8 operations, 8 dependencies / 302 files, 2144 operations, 572 dependencies | 7 `Migration` class nodes, 0 operation/dependency/sequence facts, 0 table-modify links / 305 `Migration` class nodes (302 main + 3 test dummy), 0 metadata facts/links | **missing** |
| serializer fields (old DRF `dto_extraction` partial; `serializer_method_field_inference` full) | 8 classes, 25 declared fields, 8 method fields, 31 `Meta.fields` entries / 225 classes, 832 declared fields, 27 method fields, 2770 `Meta.fields` entries | 25 / 832 field-name rows present, all with empty `type` and class line; 8 / 27 method-field rows present; 0 typed/validated/direction/source/target links, 0 method resolution links | **missing** |
| `auth_coverage` (full) | 11 sites (11 `permission_classes`) / 54 sites (10 `permission_classes`, 4 `get_permissions`, 39 mixins, 1 `DEFAULT_PERMISSION_CLASSES`) | 0 guard facts/links; 0 / 2 endpoint nodes | **missing** |
| `throttle` (old Django `rate_limit_stamping` partial; DRF full) | 0 / 0 | 0 / 0 (no throttle fact or link kind) | **missing** (below five: no proposal) |
| `error_flow` (full) | 33 events (21 `raise`, 12 except tokens from 12 clauses; 1 bare except, 1 bare raise) / 1623 events (958 `raise`, 665 except tokens from 537 clauses; 0 bare except, 31 bare raise) | 0 `THROWS`/`CATCHES` links, 0 error facts / 0 | **missing** |

`model_extraction` is the one same path: every main concrete model is mapped
(`main_concrete_missing=0` in both). `netbox` adds 5 table links from its
tests/dummy plugin (`DummyModel` twice, `DummyNetBoxModel`,
`DummySiteAttachment`, `TestModel`). `django-realworld` has 0 endpoint nodes;
`netbox` has only 2 endpoint nodes (`http:GET:/api/v1`, `http:GET:/v1/plugins`).

## Answers to the questions

**Which fields does a serializer take and give?**
Source: `django-realworld/conduit/apps/articles/serializers.py:9-35`
(`ArticleSerializer`). It declares 8 class fields: `author =
ProfileSerializer(read_only=True)` (line 10, read-only), `description` and
`slug` (`required=False`, lines 11-12), `favorited`, `favoritesCount`,
`createdAt`, `updatedAt` (`SerializerMethodField`, lines 14-17, 26-27), and
`tagList = TagRelatedField(many=True, required=False, source='tags')` (line 19).
Its `Meta.fields` (lines 31-35) also includes model fields `body` and `title`
that are not declared on the serializer. So the serializer **gives** the
read-only/computed fields (`author`, `favorited`, `favoritesCount`,
`createdAt`, `updatedAt`) and **takes** the writable/optional fields
(`description`, `slug`, `tagList`/`tags`, plus model `body` and `title` via
`Meta.fields`). The present graph has 8 raw `field` rows on
`ArticleSerializer`: all have `line=9` (the class line, not the declaration
line) and `type=''`; it has no `read_only`, `write_only`, `source`, `required`,
`many`, type, `Meta.fields` entry, or serializer-field-to-model link. Across the
two projects the source has 6/198 `read_only`, 4/8 `write_only`, 4/33 `source=`,
5/368 `required=False`, 1/67 `many=`, 0/269 `nested=`, and 0/264 `allow_null`
serializer-field declarations, none of them represented in the graph.

**Which models point to this one?**
Source: in `django-realworld`, `Profile` is pointed to by `Article.author =
models.ForeignKey('profiles.Profile', related_name='articles')`
(`conduit/apps/articles/models.py:18-20`) and by `Comment.author =
models.ForeignKey('profiles.Profile', related_name='comments')`
(`conduit/apps/articles/models.py:37-39`). `Profile` itself points to
`authentication.User` through `OneToOneField`
(`conduit/apps/profiles/models.py:10-12`), to itself through
`ManyToManyField('self', related_name='followed_by')` (lines 29-33), and to
`Article` through `ManyToManyField('articles.Article',
related_name='favorited_by')` (lines 35-38). In `netbox`, `Device.rack` points
to `Rack` (`netbox/dcim/models/devices.py:611-616`). The graph has 0 relation
target links/facts for both projects, so it cannot answer which models point to
a given model; it only has untyped `field` names.

**Which permission guards a view?**
Source: `django-realworld/conduit/apps/articles/views.py:21` gives
`ArticleViewSet` `permission_classes = (IsAuthenticatedOrReadOnly,)`; line 161
gives `ArticleCreateAPIView` `permission_classes = (IsAuthenticated,)`.
In `netbox`, `DataSourceViewSet.get_permissions` returns
`[TokenSyncPermission()]` for `self.action == 'sync'`
(`netbox/core/api/views.py:43-45`), and `ProfileView` inherits
`LoginRequiredMixin` (`netbox/account/views.py:234`). The graph has 0 guard
facts/links; in addition, `django-realworld` has 0 endpoint nodes and `netbox`
only 2 endpoint nodes, so the present graph cannot answer which permission
guards a view.

## Old claims that the old code does not hold

- **`auth_coverage` (full) does not hold for `get_permissions()` return
  lists.** `old-grafel/internal/extractors/python/django_drf_permissions.go:175-218`
  says `get_permissions()` "falls through to `return [...]` expressions", but
  `collectPermissionAssignments` only handles `assignment` nodes and never
  inspects `return_statement`. All 4 `get_permissions` implementations in
  `netbox` return a literal list directly:
  `netbox/core/api/views.py:43-45` (`TokenSyncPermission`),
  `netbox/netbox/api/features.py:14-16` (`TokenSyncPermission`),
  `netbox/extras/api/mixins.py:89-92` (`TokenWritePermission`), and
  `netbox/extras/api/views.py:246-249` (`TokenWritePermission`). The old
  extractor cannot see any of these guards from its own documented rule.
- **`foreign_key_extraction` (full) does not hold for
  `to=settings.AUTH_USER_MODEL`.** `old-grafel/internal/extractors/python/django_relational.go:390-425`
  passes the `to=` value to `parseTargetExpr`; the attribute case at
  lines 443-456 takes the last segment, so `settings.AUTH_USER_MODEL` becomes
  a reference to a class named `AUTH_USER_MODEL` instead of the project user
  model. `netbox` has 9 such model fields in main source (for example
  `netbox/core/models/change_logging.py:33`, `netbox/core/models/jobs.py:97`,
  `netbox/dcim/models/racks.py:749`, `netbox/extras/models/models.py:609`), so
  the old full claim is wrong for this common form.
- The old `rate_limit_stamping`, migration-sequence, and auth-posture
  implementation files cited by the registry are not present in the local
  `old-grafel` partial checkout (`internal/engine/http_endpoint_python_ratelimit.go`,
  `internal/engine/migration_sequence.go`, `internal/engine/migration_schema_ops.go`,
  `internal/authposture/django.go`). Their claims are therefore reported from
  the old generated documents only. For `migration_parsing` and `error_flow`,
  the available old parser code matches its stated narrow shapes; no
  contradiction was found there.

## Ranked gaps (most frequent first)

Ranking is by the primary source occurrence count in the table (migration
operations 2152, error events 1656, serializer fields 857, foreign-key fields
243, guard sites 65, many-to-many fields 47). Each example is one place the
present graph misses.

1. **Migration parsing: 309 migration files, 2152 operations, 580 dependencies;
   0 metadata in the graph.** Examples:
   `django-realworld/conduit/apps/articles/migrations/0001_initial.py:18`
   (`migrations.CreateModel`) and
   `netbox/netbox/dcim/migrations/0250_cooling_infrastructure.py:490`
   (`migrations.CreateModel`); the graph has only a `Migration` class node and
   no operation or dependency or sequence. Proposal: add a Django migration
   rule that stores `op_count`, `operations`, `dependencies` and the four-digit
   sequence on each migration node and emits table-modify links for
   CreateModel/AddField/RemoveField/AlterField/RenameModel/DeleteModel.
2. **Error flow: 1656 typed raise/except events; 0 links/facts.** Examples:
   `django-realworld/conduit/apps/articles/views.py:77`
   (`raise NotFound(...)`) and
   `netbox/netbox/core/models/jobs.py:430` (`raise ValueError(...)`), neither
   with a `THROWS` link. Proposal: emit `THROWS`/`CATCHES` links from the
   enclosing function to shared exception-type nodes for typed `raise` and
   `except` clauses, dropping bare and dynamic forms.
3. **Serializer fields: 857 declared fields, 2801 `Meta.fields` entries and 35
   method fields; only untyped names exist in the graph.** Examples:
   `django-realworld/conduit/apps/articles/serializers.py:10`
   (`author = ProfileSerializer(read_only=True)`) and
   `netbox/netbox/dcim/api/serializers_/racks.py:108`
   (`site = SiteSerializer(nested=True)`), both reduced to a bare name/class
   line. Proposal: record serializer field type, direction/validation flags,
   `source`, `Meta.model`/`Meta.fields`, related/nested target and
   `SerializerMethodField` method links on field facts.
4. **Foreign key extraction: 243 `ForeignKey`/`OneToOneField` declarations;
   0 target links.** Examples:
   `django-realworld/conduit/apps/articles/models.py:18-20`
   (`Article.author` -> `'profiles.Profile'`) and
   `netbox/netbox/dcim/models/devices.py:611-616` (`Device.rack` -> `'dcim.Rack'`).
   Proposal: emit model-field `REFERENCES` and model-model `GRAPH_RELATES`
   links with cardinality, field name and `related_name` for literal, quoted
   `app.Model`, `'self'` and settings-based targets.
5. **Auth coverage: 65 guard sites; 0 guard links/facts.** Examples:
   `django-realworld/conduit/apps/articles/views.py:21`
   (`permission_classes = (IsAuthenticatedOrReadOnly,)`) and
   `netbox/netbox/core/api/views.py:43-45`
   (`get_permissions` returning `[TokenSyncPermission()]`). Proposal: emit a
   guard fact/edge per view/action from literal `permission_classes`,
   `get_permissions` return lists, auth mixins, decorators and
   `DEFAULT_PERMISSION_CLASSES`, and attach it to the endpoint once routes are
   present.
6. **Association extraction: 47 `ManyToManyField` declarations; 0
   association links.** Examples:
   `django-realworld/conduit/apps/profiles/models.py:29-33`
   (`Profile.follows = models.ManyToManyField('self', related_name='followed_by')`)
   and `netbox/netbox/dcim/models/modules.py:173-178`
   (`ModuleType.module_bay_types = models.ManyToManyField(to='dcim.ModuleBayType', ...)`).
   Proposal: emit an association link for every `ManyToManyField`, including
   `'self'` and app-qualified targets, with `related_name` and explicit/implicit
   through table when present.
7. **Model extraction: no gap.** All 148 `netbox` main concrete models and all
   5 `django-realworld` concrete models have a table and `MAPS_TO`; abstract
   models correctly have no table.
8. **Throttle: 0 occurrences in both projects (below five), so no proposal.**
   The only matching words in main source are 4 comments in
   `netbox/netbox/search/deferred.py` about a search scheduling lock, not HTTP
   throttling; the graph also has 0 throttle facts.

## Sampled places (ten at random, file and line of each miss)

Samples are drawn with `random.seed(1282)` from the occurrence lists of the
same scan (all occurrences when fewer than ten); that list script is not
included here. Every sampled place is a miss for its ability except the ten
model samples, which hit.

- `model_extraction` (10 hits): `django-realworld/conduit/apps/profiles/models.py:6`,
  `netbox/netbox/virtualization/models/clusters.py:30`,
  `netbox/netbox/vpn/models/tunnels.py:90`,
  `netbox/netbox/vpn/models/crypto.py:21`,
  `netbox/netbox/dcim/models/device_component_templates.py:445`,
  `netbox/netbox/dcim/models/device_component_templates.py:571`,
  `netbox/netbox/dcim/models/device_component_templates.py:928`,
  `netbox/netbox/dcim/models/racks.py:43`,
  `netbox/netbox/ipam/models/asns.py:123`,
  `netbox/netbox/extras/models/notifications.py:192`.
- `association_extraction` (10 of 47): `netbox/netbox/circuits/models/providers.py:32`
  (`Provider.asns -> ipam.ASN`),
  `netbox/netbox/vpn/models/crypto.py:185` (`IPSecPolicy.proposals -> vpn.IPSecProposal`),
  `netbox/netbox/dcim/models/modules.py:173` (`ModuleType.module_bay_types -> dcim.ModuleBayType`),
  `netbox/netbox/users/models/owners.py:57` (`Owner.users -> users.User`),
  `netbox/netbox/ipam/models/services.py:176` (`Service.ipaddresses -> ipam.IPAddress`),
  `netbox/netbox/extras/models/configs.py:118` (`ConfigContext.sites -> dcim.Site`),
  `netbox/netbox/extras/models/configs.py:123` (`ConfigContext.locations -> dcim.Location`),
  `netbox/netbox/extras/models/configs.py:128` (`ConfigContext.device_types -> dcim.DeviceType`),
  `netbox/netbox/extras/models/configs.py:168` (`ConfigContext.tags -> extras.Tag`),
  `netbox/netbox/extras/models/models.py:588` (`SavedFilter.object_types -> contenttypes.ContentType`).
- `foreign_key_extraction` (10 of 243): `netbox/netbox/virtualization/models/virtualmachines.py:117`
  (`VirtualMachine.virtual_machine_type -> virtualization.VirtualMachineType`),
  `netbox/netbox/tenancy/models/contacts.py:131` (`ContactAssignment.object_type -> contenttypes.ContentType`),
  `netbox/netbox/dcim/models/device_component_templates.py:1063`
  (`InventoryItemTemplate.manufacturer -> dcim.Manufacturer`),
  `netbox/netbox/dcim/models/device_components.py:1164` (`Interface.wireless_link -> wireless.WirelessLink`),
  `netbox/netbox/dcim/models/racks.py:741` (`RackReservation.tenant -> tenancy.Tenant`),
  `netbox/netbox/dcim/models/devices.py:611` (`Device.rack -> dcim.Rack`),
  `netbox/netbox/ipam/models/asns.py:128` (`ASN.rir -> ipam.RIR`),
  `netbox/netbox/ipam/models/fhrp.py:85` (`FHRPGroupAssignment.interface_type -> contenttypes.ContentType`),
  `netbox/netbox/ipam/models/fhrp.py:94` (`FHRPGroupAssignment.group -> ipam.FHRPGroup`),
  `netbox/netbox/ipam/models/vlans.py:51` (`VLANGroup.scope_type -> contenttypes.ContentType`).
- `migration_parsing` (10 of 2152 operations):
  `netbox/netbox/core/migrations/0001_squashed_0005.py:95` (`CreateModel`),
  `netbox/netbox/circuits/migrations/0038_squashed_0042.py:63` (`RemoveField`),
  `netbox/netbox/dcim/migrations/0250_cooling_infrastructure.py:490` (`CreateModel`),
  `netbox/netbox/dcim/migrations/0196_qinq_svlan.py:28` (`AlterField`),
  `netbox/netbox/dcim/migrations/0221_cable_connector_positions.py:213` (`AddField`),
  `netbox/netbox/dcim/migrations/0160_squashed_0166.py:459` (`AddConstraint`),
  `netbox/netbox/dcim/migrations/0131_squashed_0159.py:860` (`AddField`),
  `netbox/netbox/wireless/migrations/0001_squashed_0008.py:187` (`AddConstraint`),
  `netbox/netbox/ipam/migrations/0093_alter_prefix__region_alter_prefix__site_group.py:13` (`AlterField`),
  `netbox/netbox/extras/migrations/0060_squashed_0086.py:255` (`AlterField`).
- serializer fields (10 of 857):
  `netbox/netbox/core/api/serializers_/tasks.py:12`
  (`BackgroundTaskSerializer.id`), `netbox/netbox/vpn/api/serializers_/tunnels.py:85`
  (`TunnelTerminationSerializer.termination = GFKSerializerField(read_only=True)`),
  `netbox/netbox/dcim/api/serializers_/devicetype_components.py:123`
  (`PowerPortTemplateSerializer.type = ChoiceField(..., required=False, allow_null=True)`),
  `netbox/netbox/dcim/api/serializers_/devicetype_components.py:262`
  (`InterfaceTemplateSerializer.device_type = DeviceTypeSerializer(nested=True, ...)`),
  `netbox/netbox/dcim/api/serializers_/cooling.py:28`
  (`CoolingSourceSerializer.status = ChoiceField(...)`),
  `netbox/netbox/dcim/api/serializers_/cooling.py:64`
  (`CoolingFeedSerializer.max_flow_unit = ChoiceField(..., required=False, allow_null=True)`),
  `netbox/netbox/dcim/api/serializers_/racks.py:108`
  (`RackSerializer.site = SiteSerializer(nested=True)`),
  `netbox/netbox/wireless/api/serializers_/wirelesslans.py:23`
  (`WirelessLANGroupSerializer.wirelesslan_count = IntegerField(read_only=True, ...)`),
  `netbox/netbox/wireless/api/serializers_/wirelesslans.py:35`
  (`WirelessLANSerializer.group = WirelessLANGroupSerializer(nested=True, ...)`),
  `netbox/netbox/users/api/serializers_/owners.py:28`
  (`OwnerSerializer.user_groups = SerializedPKRelatedField(..., many=True)`).
- `auth_coverage` (10 of 65): `netbox/netbox/netbox/api/features.py:14`
  (`get_permissions`), `netbox/netbox/netbox/api/views.py:52`
  (`permission_classes = [IsAuthenticatedOrLoginNotRequired]`),
  `netbox/netbox/netbox/views/generic/feature_views.py:48`
  (`ConditionalLoginRequiredMixin`), `netbox/netbox/netbox/views/generic/feature_views.py:95`
  (`ConditionalLoginRequiredMixin`), `netbox/netbox/netbox/views/generic/base.py:13`
  (`ObjectPermissionRequiredMixin`), `netbox/netbox/dcim/views.py:5222`
  (`ObjectPermissionRequiredMixin`), `netbox/netbox/dcim/views.py:5319`
  (`ObjectPermissionRequiredMixin`), `netbox/netbox/account/views.py:234`
  (`LoginRequiredMixin`), `netbox/netbox/account/views.py:373`
  (`LoginRequiredMixin`), `netbox/netbox/extras/api/mixins.py:89`
  (`get_permissions`).
- `error_flow` (10 of 1656): `netbox/netbox/netbox/tables/columns.py:750`
  (`except Exception`), `netbox/netbox/netbox/models/ltree.py:347`
  (`except FieldDoesNotExist`), `netbox/netbox/netbox/api/authentication.py:69`
  (`raise DoesNotExist`), `netbox/netbox/netbox/api/viewsets/mixins.py:892`
  (`except PermissionDenied`), `netbox/netbox/core/models/jobs.py:430`
  (`raise ValueError`), `netbox/netbox/dcim/models/mixins.py:345`
  (`except ValidationError`), `netbox/netbox/dcim/models/device_components.py:230`
  (`raise ValidationError`), `netbox/netbox/dcim/api/serializers_/devices.py:132`
  (`except DoesNotExist`), `netbox/netbox/utilities/querysets.py:127`
  (`raise TypeError`), `netbox/netbox/extras/models/customfields.py:773`
  (`raise ValidationError`).

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1282
mkdir -p "$T"
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/django-realworld "$T/django-realworld"
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/netbox "$T/netbox"
DR=~/Developer/grafel-work/corpora/django-realworld
NB=~/Developer/grafel-work/corpora/netbox

# The count script is reproduced below; save it as counts.py and run:
python3 counts.py "$DR" "$T/django-realworld/graph.db"
python3 counts.py "$NB" "$T/netbox/graph.db"
# Outputs:
# django-realworld: main_files=34 models=6 concrete=5 abstract=1 fk_o2o=4 m2m=3
#   mig_files=7 mig_ops=8 mig_deps=8 serializers=8 ser_fields=25
#   ser_method_fields=8 ser_meta_fields=31
#   ser_sem={'read_only': 6, 'write_only': 4, 'source=': 4, 'required=False': 5, 'many=': 1, 'nested=': 0, 'allow_null': 0}
#   auth={'permission_classes': 11, 'get_permissions': 0, 'mixin': 0, 'settings': 0, 'decorator': 0}
#   auth_total=11 throttle=0 errors=33 raises=21 except_clauses=12 except_tokens=12 bare_except=1 bare_raise=1
# graph: tables=5 maps_to=5 main_concrete_missing=0 main_concrete_mapped=5
#   migration_nodes=7 facts=38 fact_keys=calls left out field_rows=179 typed_fields=0
#   endpoints=0 rel_rows_present=7 ser_fields_present=25 method_fields_present=8
# netbox: main_files=781 models=195 concrete=148 abstract=47 fk_o2o=239 m2m=44
#   mig_files=302 mig_ops=2144 mig_deps=572 serializers=225 ser_fields=832
#   ser_method_fields=27 ser_meta_fields=2770
#   ser_sem={'read_only': 198, 'write_only': 8, 'source=': 33, 'required=False': 368, 'many=': 67, 'nested=': 269, 'allow_null': 264}
#   auth={'permission_classes': 10, 'get_permissions': 4, 'mixin': 39, 'settings': 1, 'decorator': 0}
#   auth_total=54 throttle=0 errors=1623 raises=958 except_clauses=537 except_tokens=665 bare_except=0 bare_raise=31
# graph: tables=153 maps_to=153 main_concrete_missing=0 main_concrete_mapped=148
#   migration_nodes=305 facts=4876 fact_keys=calls left out field_rows=24055 typed_fields=0
#   endpoints=2 rel_rows_present=283 ser_fields_present=832 method_fields_present=27

# Graph cross-checks
sqlite3 "$T/django-realworld/graph.db" "select count(*) from node where kind=9;"   # 5 tables
sqlite3 "$T/netbox/graph.db" "select count(*) from node where kind=9;"            # 153 tables
sqlite3 "$T/django-realworld/graph.db" "select count(*) from link where kind=9;"   # 5 MAPS_TO
sqlite3 "$T/netbox/graph.db" "select count(*) from link where kind=9;"             # 153 MAPS_TO
sqlite3 "$T/django-realworld/graph.db" "select key,count(*) from fact group by key;" # calls left out|38
sqlite3 "$T/netbox/graph.db" "select key,count(*) from fact group by key;"           # calls left out|4876
sqlite3 "$T/django-realworld/graph.db" "select kind,count(*) from link group by kind order by kind;" # 1,2,3,5,7,9,10,14,15 only
sqlite3 "$T/netbox/graph.db" "select kind,count(*) from link group by kind order by kind;" # 1,2,3,4,5,7,8,9,10,14,15,22 only
sqlite3 "$T/django-realworld/graph.db" "select count(*) from node where kind=7;"   # 0 endpoints
sqlite3 "$T/netbox/graph.db" "select count(*) from node where kind=7;"            # 2 endpoints
sqlite3 "$T/netbox/graph.db" "select name from node where kind=7 order by name;"   # http:GET:/api/v1, http:GET:/v1/plugins
sqlite3 "$T/django-realworld/graph.db" "select f.line,f.name,f.type from field f join node o on o.id=f.owner where o.name='ArticleSerializer' order by f.line;" # 8 rows, line 9, type ''
sqlite3 "$T/django-realworld/graph.db" "select count(*),sum(type!='') from field;" # 179|0
sqlite3 "$T/netbox/graph.db" "select count(*),sum(type!='') from field;"           # 24055|0
sqlite3 "$T/netbox/graph.db" "select count(*) from node n join file f on f.node=n.file where n.name='Migration' and f.path like '%/migrations/%';" # 305
sqlite3 "$T/netbox/graph.db" "select count(*) from node n join file f on f.node=n.file where n.name='Migration' and f.path like '%/migrations/%' and f.path not like '%/tests/%';" # 302
find "$NB" -path '*/tests/*' -path '*/migrations/*.py' | grep -v __init__ | wc -l # 3
grep -rnE '^class (DummyModel|DummyNetBoxModel|DummySiteAttachment|TestModel)\b' --include='*.py' "$NB" | wc -l # 5 test/dummy model classes
grep -rn 'to=settings.AUTH_USER_MODEL' --include='*.py' "$NB" | grep -v '/tests/' | grep -v '/migrations/' | wc -l # 9
grep -rnE 'throttle_classes\s*=|@throttle_classes|throttle_scope\s*=|@ratelimit|DEFAULT_THROTTLE_RATES|class .*Throttle' --include='*.py' "$DR" "$NB" | grep -v '/tests/' | wc -l # 0 real sites
grep -n -i throttle "$NB/netbox/netbox/search/deferred.py" | wc -l # 4 scheduling-lock comments
grep -rnE '^\s+def get_permissions|return \[.*Permission' --include='*.py' "$NB" | grep -v '/tests/' | head # the 4 direct return lists
```

### Count script (`counts.py`)

```python
import ast,os,re,sys,sqlite3
root=os.path.abspath(os.path.expanduser(sys.argv[1])); graph=sys.argv[2] if len(sys.argv)>2 else None
allp=[]
for dp,dn,fn in os.walk(root):
    if '.git' in dp.split(os.sep): continue
    allp += [os.path.join(dp,f) for f in fn if f.endswith('.py')]
main=[]; mig=[]
for p in allp:
    rel=os.path.relpath(p,root); parts=rel.split(os.sep); f=parts[-1]
    test=any(x in ('tests','test','testing') for x in parts[:-1]) or f.startswith('test_') or f=='tests.py'
    if test: continue
    if 'migrations' in parts[:-1]:
        if f!='__init__.py': mig.append(p)
    else: main.append(p)
def findmod(m):
    if not m: return None
    a=m.replace('.','/')+'.py'; b=m.replace('.','/')+'/__init__.py'
    c=[p for p in allp if os.path.relpath(p,root).replace(os.sep,'/').endswith(a) or os.path.relpath(p,root).replace(os.sep,'/').endswith(b)]
    c.sort(key=lambda p:len(os.path.relpath(p,root))); return c[0] if c else None
class F:
    def __init__(s,p):
        s.p=p; s.rel=os.path.relpath(p,root).replace(os.sep,'/'); s.t=ast.parse(open(p,encoding='utf-8',errors='ignore').read()); s.imp={}; s.cls={}
        for n in s.t.body:
            if isinstance(n,ast.ClassDef): s.cls[n.name]=n
            elif isinstance(n,ast.Import):
                for a in n.names: s.imp[a.asname or a.name.split('.')[0]]=(a.name if a.asname else a.name.split('.')[0],None)
            elif isinstance(n,ast.ImportFrom):
                m=n.module or ''
                if n.level:
                    d=os.path.dirname(s.rel).split(os.sep); b=d if n.level==1 else d[:len(d)-n.level+1]; m='.'.join([x for x in b if x]+([m] if m else []))
                for a in n.names:
                    if a.name=='*': s.imp['*'+m]=(m,'*')
                    else: s.imp[a.asname or a.name]=(m,a.name)
inf={}
for p in allp:
    try: inf[p]=F(p)
    except Exception: pass
def rimp(f,n,seen=None):
    if seen is None: seen=set()
    if n in seen or n not in f.imp: return None
    seen.add(n); m,o=f.imp[n]
    if o is None: return ('mod',findmod(m),m)
    t=findmod(m)
    if t and t in inf:
        tf=inf[t]
        if o in tf.cls: return ('cls',t,o)
        if o=='*': return ('mod',t,m)
        r=rimp(tf,o,seen)
        if r: return r
        for k in list(tf.imp):
            if k.startswith('*'):
                st=findmod(tf.imp[k][0])
                if st and st in inf:
                    sf=inf[st]
                    if o in sf.cls: return ('cls',st,o)
                    rr=rimp(sf,o,seen)
                    if rr: return rr
    return ('ext',m+'.'+o)
def rcls(f,n,seen=None):
    if seen is None: seen=set()
    key=(f.p,n)
    if key in seen: return None
    seen.add(key)
    if n in f.cls: return key
    r=rimp(f,n)
    return (r[1],r[2]) if r and r[0]=='cls' else None
DM={'Model','AbstractBaseUser','AbstractUser'}; memo={}
def ismodel(key,seen=None):
    if seen is None: seen=set()
    if key in memo: return memo[key]
    if key in seen: return False
    seen.add(key); f=inf[key[0]]; n=f.cls[key[1]]; ok=False
    for b in n.bases:
        if isinstance(b,ast.Attribute):
            if b.attr in DM and isinstance(b.value,ast.Name) and b.value.id=='models': ok=True
        elif isinstance(b,ast.Name):
            if b.id in DM: ok=True
            else:
                k=rcls(f,b.id)
                if k and ismodel(k,seen): ok=True
    memo[key]=ok; return ok
def abstract(n):
    for st in n.body:
        if isinstance(st,ast.ClassDef) and st.name=='Meta':
            for s in st.body:
                if isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='abstract' for t in s.targets) and isinstance(s.value,ast.Constant) and s.value.value is True: return True
    return False
def fields(n):
    out=[]
    for st in n.body:
        if isinstance(st,ast.Assign):
            for t in st.targets:
                if isinstance(t,ast.Name): out.append((st.lineno,t.id,st.value))
        elif isinstance(st,ast.AnnAssign) and isinstance(st.target,ast.Name): out.append((st.lineno,st.target.id,st.value))
    return out
def ft(v):
    if isinstance(v,ast.Call):
        x=v.func
        return x.attr if isinstance(x,ast.Attribute) else (x.id if isinstance(x,ast.Name) else '')
    return ''
models=[]; fks=0; m2ms=0; relpairs=[]
for p in main:
    f=inf[p]
    for nm,n in f.cls.items():
        if not ismodel((p,nm)): continue
        models.append((nm,abstract(n)))
        for _,fn,v in fields(n):
            t=ft(v)
            if t in ('ForeignKey','OneToOneField'): fks+=1; relpairs.append((nm,fn))
            elif t=='ManyToManyField': m2ms+=1; relpairs.append((nm,fn))
migf=0; ops=0; deps=0; opre=re.compile(r'\bmigrations\.([A-Z][A-Za-z0-9_]*)\s*\(')
for p in mig:
    f=inf.get(p)
    if not f or 'Migration' not in f.cls: continue
    migf+=1; src=open(p,encoding='utf-8',errors='ignore').read(); ops+=len(opre.findall(src))
    for st in f.cls['Migration'].body:
        if isinstance(st,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='dependencies' for t in st.targets) and isinstance(st.value,(ast.List,ast.Tuple)):
            deps+=sum(1 for e in st.value.elts if isinstance(e,(ast.Tuple,ast.List)) and len(e.elts)>=2)
def isser(f,n,seen=None):
    if seen is None: seen=set()
    for b in n.bases:
        x=b.id if isinstance(b,ast.Name) else (b.attr if isinstance(b,ast.Attribute) else '')
        if 'Serializer' in x or x.endswith('RelatedField'): return True
        if isinstance(b,ast.Name):
            k=rcls(f,b.id)
            if k and k not in seen:
                seen.add(k)
                if isser(inf[k[0]],inf[k[0]].cls[k[1]],seen): return True
    return False
sers=0; sf=0; smf=0; meta=0; serpairs=[]; mfpairs=[]; sem={k:0 for k in ('read_only','write_only','source=','required=False','many=','nested=','allow_null')}; sernames=set()
for p in main:
    f=inf[p]
    for nm,n in f.cls.items():
        if not isser(f,n): continue
        sers+=1; sernames.add(nm)
        for _,fn,v in fields(n):
            sf+=1; expr=ast.unparse(v) if v is not None else ''; serpairs.append((nm,fn))
            if ft(v)=='SerializerMethodField': smf+=1; mfpairs.append((nm,fn))
            for k in sem:
                if k in expr: sem[k]+=1
        for st in n.body:
            if isinstance(st,ast.ClassDef) and st.name=='Meta':
                for s in st.body:
                    if isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='fields' for t in s.targets) and isinstance(s.value,(ast.List,ast.Tuple)): meta+=len(s.value.elts)
auth={'permission_classes':0,'get_permissions':0,'mixin':0,'settings':0,'decorator':0}; th=0
for p in main:
    f=inf[p]
    for n in ast.walk(f.t):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            for d in n.decorator_list:
                x=d.func if isinstance(d,ast.Call) else d
                xm=x.id if isinstance(x,ast.Name) else (x.attr if isinstance(x,ast.Attribute) else '')
                if xm in ('login_required','permission_required','permission_classes'): auth['decorator']+=1
        if isinstance(n,ast.ClassDef):
            for b in n.bases:
                x=b.id if isinstance(b,ast.Name) else (b.attr if isinstance(b,ast.Attribute) else '')
                if x and any(y in x for y in ('LoginRequired','PermissionRequired','UserPassesTest')) and not n.name.endswith('Mixin'): auth['mixin']+=1
            for st in n.body:
                if isinstance(st,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='permission_classes' for t in st.targets): auth['permission_classes']+=1
                if isinstance(st,(ast.FunctionDef,ast.AsyncFunctionDef)) and st.name=='get_permissions': auth['get_permissions']+=1
    for line in open(p,encoding='utf-8',errors='ignore').read().splitlines():
        s=line.lstrip()
        if 'DEFAULT_PERMISSION_CLASSES' in line and not s.startswith(('#','from','import')): auth['settings']+=1
        if re.search(r'\bthrottle_classes\s*=|@throttle_classes\b|\bthrottle_scope\s*=|@ratelimit\b|DEFAULT_THROTTLE_RATES|\bclass\s+\w*Throttle\b',line) and not s.startswith('#'): th+=1
def ty(n):
    if isinstance(n,ast.Name): return n.id if n.id and n.id[0].isupper() else ''
    if isinstance(n,ast.Attribute): return n.attr
    if isinstance(n,ast.Call):
        f=n.func
        if isinstance(f,ast.Name): return f.id if f.id and f.id[0].isupper() else ''
        if isinstance(f,ast.Attribute): return f.attr
    return ''
er=0; ec=0; et=0; be=0; br=0
for p in main:
    for n in ast.walk(inf[p].t):
        if isinstance(n,ast.Raise):
            if n.exc is None: br+=1
            elif ty(n.exc): er+=1
        elif isinstance(n,ast.ExceptHandler):
            if n.type is None: be+=1
            else:
                ec+=1
                ts=[ty(e) for e in n.type.elts] if isinstance(n.type,ast.Tuple) else [ty(n.type)]
                et+=sum(1 for x in ts if x)
print(f'{os.path.basename(root)}: main_files={len(main)} models={len(models)} concrete={sum(1 for _,a in models if not a)} abstract={sum(1 for _,a in models if a)} fk_o2o={fks} m2m={m2ms} mig_files={migf} mig_ops={ops} mig_deps={deps} serializers={sers} ser_fields={sf} ser_method_fields={smf} ser_meta_fields={meta} ser_sem={sem} auth={auth} auth_total={sum(auth.values())} throttle={th} errors={er+et} raises={er} except_clauses={ec} except_tokens={et} bare_except={be} bare_raise={br}')
if graph:
    db=sqlite3.connect(graph)
    tables=db.execute('select count(*) from node where kind=9').fetchone()[0]
    maps=db.execute('select count(*) from link where kind=9').fetchone()[0]
    mapped=set(r[0] for r in db.execute('select distinct s.name from link l join node s on s.id=l.src where l.kind=9'))
    src_concrete=set(nm for nm,a in models if not a)
    def present(pairs):
        return sum(1 for cn,fn in pairs if db.execute('select count(*) from field f join node o on o.id=f.owner where o.name=? and f.name=?',(cn,fn)).fetchone()[0]>0)
    print(f'graph: tables={tables} maps_to={maps} main_concrete_missing={len(src_concrete-mapped)} main_concrete_mapped={len(src_concrete&mapped)} migration_nodes={db.execute("select count(*) from node n join file f on f.node=n.file where n.name=%s and f.path like %s"%(repr("Migration"),repr("%/migrations/%"))).fetchone()[0]} facts={db.execute("select count(*) from fact").fetchone()[0]} fact_keys={db.execute("select group_concat(distinct key) from fact").fetchone()[0]} field_rows={db.execute("select count(*) from field").fetchone()[0]} typed_fields={db.execute("select count(*) from field where type!=%s"%(repr(""))).fetchone()[0]} endpoints={db.execute("select count(*) from node where kind=7").fetchone()[0]} rel_rows_present={present(relpairs)} ser_fields_present={present(serpairs)} method_fields_present={present(mfpairs)}')
```

Samples were selected from the occurrence lists of the same scan with
`random.seed(1282)`; that list script is not included here. No number in this
document was copied from the old program.
