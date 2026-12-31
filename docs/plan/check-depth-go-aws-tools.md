# Check on real projects: Go AWS SDK v2, Wire/FX, validation and testify

Checked 2026-12-31. Public repositories read (read only): `golang-echo-realworld-example-app`
at `e578590` (24 `.go` files, 4210 lines, 3 test files) and
`golang-gin-realworld-example-app` at `de2be2a` (21 `.go` files, 5479 lines, 4 test files);
`chi` at `7a71d40` (91 `.go` files, 13980 lines) was also checked for imports and has none
of the four libraries. "True" is read from source (`git grep`, `git ls-files` and reading),
never from grafel.

**Limitation:** no accessible public Go repository here imports AWS SDK v2, `google/wire`
or `uber-go/fx` (0 of 136 `.go` files in the three repositories). Their real-project
frequencies are **not known**, not zero in the wild. The AWS SDK v2 form list below counts
this repository's own fixtures only (33 Go files importing v2, 73 `*Input` constructions);
it is coverage evidence, not real-use frequency.

## Commands (every number)

```sh
. tools/env.sh
C=/path/to/corpora
E="$C/golang-echo-realworld-example-app"
G="$C/golang-gin-realworld-example-app"
T=/tmp/T1209idx
GRAFEL_METRICS=0 ./grafel index "$E" "$T/echo"   # 25 files, 141 functions, 739 calls
GRAFEL_METRICS=0 ./grafel index "$G" "$T/gin"    # 21 files, 213 functions, 1434 calls
for d in chi golang-echo-realworld-example-app golang-gin-realworld-example-app; do
  for p in aws-sdk-go-v2 google/wire uber-go/fx go-playground/validator stretchr/testify; do
    git -C "$C/$d" grep -l "$p" -- '*.go' | wc -l
  done
done
git -C "$E" grep -nE 'validate:"' -- '*.go' | wc -l             # 10 tagged fields
git -C "$E" grep -nE 'validator\.|\.Struct\(' -- '*.go'          # validator.New, Struct, ValidationErrors
git -C "$G" grep -nE 'binding:"' -- '*.go' | wc -l              # 27 tagged fields
git -C "$G" grep -nE 'validator\.|RegisterValidation|RegisterCustomTypeFunc|binding\.Validator' -- '*.go'
git -C "$E" grep -oE '\bassert\.[A-Z][A-Za-z0-9_]*\(' -- '*.go' | wc -l   # 116 direct calls
git -C "$G" grep -oE 'assert\.New\(t\)' -- '*.go' | wc -l         # 84 constructors
git -C "$G" grep -oE '\basserts?\.[A-Z][A-Za-z0-9_]*\(' -- '*.go' | wc -l  # 365 method calls
sqlite3 "$T/echo/graph.db" "select o.name,l.kind,count(*) from link l join outside o on o.id=l.dst where o.name like '%testify%' group by o.name,l.kind;"
sqlite3 "$T/gin/graph.db" "select o.name,l.kind,count(*) from link l join outside o on o.id=l.dst where o.name like '%testify%' group by o.name,l.kind;"
sqlite3 "$T/echo/graph.db" "select o.name,l.kind,count(*) from link l join outside o on o.id=l.dst where o.name like '%validator%' group by o.name,l.kind;"
sqlite3 "$T/gin/graph.db" "select o.name,l.kind,count(*) from link l join outside o on o.id=l.dst where o.name like '%validator%' group by o.name,l.kind;"
python3 -c "import json; r=json.load(open('rules/calls/aws.json')); print(len(r['operations']), r['gates'])"
python3 - <<'PY'  # 33 example files importing v2, 73 *Input sites, 15 operations, all in rules/calls/aws.json
import pathlib,re,collections
ops=collections.Counter(); files=set()
for p in pathlib.Path('examples').rglob('*.go'):
    t=p.read_text(errors='ignore')
    if 'github.com/aws/aws-sdk-go-v2' not in t: continue
    files.add(str(p))
    for m in re.findall(r'&(?:dynamodb|sqs|sns|s3|eventbridge)\.(\w+Input)',t): ops[m[:-5]]+=1
print(len(files), sum(ops.values()), len(ops), dict(ops))
PY
```

## Counts

### Validation (`go-playground/validator` v9 and v10)

| Form | Count | Where | Current coverage |
|---|---:|---|---|
| `validate:"..."` struct tags (v9) | 10 fields, 12 rules, 3 expressions, 1 file | echo repo (`handler/request.go`) | no support folder; tags not read |
| `binding:"..."` struct tags (v10 via Gin) | 27 fields, 68 rules, 17 expressions, 4 files | gin repo (`articles/validators.go`, `users/validators.go`, tests) | no support folder; tags not read |
| `validator.New()` + `Validate.Struct(i)` | 1 constructor, 1 call | echo `router/validator.go` | none; only outside `ext:...validator.v9` names |
| `err.(validator.ValidationErrors)` + `Field()/Tag()` | 1 type assertion + 1 field/tag use | echo `utils/errors.go` | none |
| `RegisterCustomTypeFunc` + `RegisterValidation("notnull", ...)` | 1 + 1 registration | gin `common/nullable.go` | none |
| `validator.FieldError` `Tag()/Param()/Field()` and `validator.ValidationErrors` | 1 field-error handler, 1 validation-errors variable | gin `common/utils.go` | none |
| package versions | v9: `gopkg.in/go-playground/validator.v9` (2 files); v10: `github.com/go-playground/validator/v10` (3 files) | echo / gin | no folder |

Rules by name: echo `required` 9, `email` 3; gin `required` 19, `max` 14, `omitnil` 13,
`min` 11, `email` 4, `notnull` 3 (custom), `omitempty` 2, `alphanum` 1, `url` 1.
Total: 37 tagged fields, 80 rule occurrences. Current support folder: **none** under
`support/go/` (no validation library folder); the graph only has generic outside names
(echo: 2 rows to `validator.v9`; gin: no `validator` call/import links in `link`).

### Testify (`stretchr/testify/assert`)

| Form | Count | Where | Current coverage |
|---|---:|---|---|
| direct `assert.<Method>(t, ...)` calls | 116 calls, 7 methods, 2 files | echo (only `github.com/stretchr/testify/assert`, no `require/mock/suite`) | no support folder; 7 outside call rows, not attached to test functions |
| `assert.New(t)` constructors | 84 | gin, 4 test files | no support folder; only 2 `assert.New` call rows |
| receiver methods on `asserts := assert.New(t)` | 365 calls, 20 methods | gin, 4 test files | no support folder; receiver method calls are not followed |
| local `assert := assert.New(t)` shadowing package `assert` | 2 method calls (`IsType`, `Contains`) | gin `common/unit_test.go:258` | none |
| `require`, `mock`, `suite` | 0 imports, 0 calls | both repos | none |
| import rows | `assert` in 2 echo files, 4 gin files | both repos | only outside `ext:github.com/stretchr/testify/assert` |

Echo methods: `Equal` 71, `NoError` 34, `NotEmpty` 5, `Nil` 2, `Contains` 2, `True` 1,
`False` 1. Gin methods (top): `Equal` 155, `NoError` 68, `Contains` 63, `True` 14,
`Error` 13, `False` 11, `GreaterOrEqual` 10, `NotEqual` 6, `NotNil` 4, `Regexp` 3,
`Len` 3, `Empty` 3, `EqualValues` 3, `IsType` 2, `LessOrEqual` 2, plus one each of
`NotEmpty`, `NotContains`, `Less`, `Greater`, `Nil`. Total: 481 assertion calls and 84
constructors. Current support folder: **none** under `support/go/` or elsewhere for Go.

### AWS SDK v2

Real repositories read: **0 files, 0 call sites** (frequency not known). Repository
fixtures (33 Go files importing `github.com/aws/aws-sdk-go-v2`): 73 `*Input` construction
sites over 15 operations, all present in the shared table:

| Form (fixture count) | Current coverage |
|---|---|
| DynamoDB `GetItem` 28, `PutItem` 6, `BatchWriteItem` 6, `Query` 4, `UpdateItem` 3, `Scan` 3, `DeleteItem` 2, `BatchGetItem` 2, `TransactWriteItems` 1 | `rules/calls/aws.json` (10 DynamoDB operations) + `src/systems/values/aws/aws_calls.blood`; examples resolve to `READS`/`WRITES` on DynamoDB table nodes |
| SQS `SendMessage` 9 | same shared table (5 SQS operations); examples resolve to `SENDS_TO` queue nodes |
| S3 `PutObject` 3, `HeadObject` 2, `CopyObject` 2 | same shared table (8 S3 operations); examples resolve to `READS`/`WRITES` bucket nodes |
| SNS `Publish` 1; EventBridge `PutEvents` 1 | same shared table (2 SNS, 1 events operation); examples resolve to `SENDS_TO` topic/bus nodes |
| client construction `NewFromConfig(cfg)`, `LoadDefaultConfig`, `aws.String`, `*Input` structs | only outside `ext:` calls; client type is recognized for the call's receiver |

Current coverage folder: no `support/go/cloud/aws-sdk-v2/` folder exists. The shared
hand-written rules are `rules/calls/aws.json` (gates include `github.com/aws/aws-sdk-go`,
whose prefix matches v2; 52 operations across sqs 5, sns 2, dynamodb 10, kinesis 4, events
1, s3 8, states 2, lambda 2, cognito 18) applied by `src/systems/values/aws/`. Cloud
resource descriptions live in `support/cloud/aws/<service>/` (CDK/CloudFormation/Terraform),
not SDK call rules. **Not covered:** paginator constructors (`New*Paginator`), waiter
forms, and services absent from the 52-operation table; no real Go repository was present
to count them.

### Wire and FX

| Form | Count | Where | Current coverage |
|---|---:|---|---|
| `google/wire` imports (`wire.NewSet`, `wire.Build`, `wire.Struct`, `wire.Bind`, `wire.Value`, `wire.FieldsOf`, injector `//go:build wireinject`, generated `wire_gen.go`) | **not known** (0 observed in 136 `.go` files) | none present | no support folder; generic imports/calls only if present |
| `uber-go/fx` imports (`fx.Provide`, `fx.Invoke`, `fx.Module`, `fx.Supply`, `fx.Annotate`, `fx.In`/`fx.Out`, `fx.Lifecycle`) | **not known** (0 observed in 136 `.go` files) | none present | no support folder; generic imports/calls only if present |

Current support folder for both: **none** under `support/go/`.

## Ranked gaps

Ranked by observed real-repo frequency, then by breadth of the missing form. AWS SDK v2 is
below the two measured gaps because its observed fixture forms are already covered, though
its real-repo frequency is unknown; Wire and FX are last because they were not observed at
all in this corpus.

1. **Validation struct tags and custom validators** — 37 tagged fields / 80 rule occurrences
   in 2 public repos, 0 covered. Folders: new `support/go/validation/go-playground-validator/`
   (`rules.yaml`, `library.yaml`, `example/`); if tagged fields need a stored fact, use the
   existing field fact already written by Go extraction, no new word unless two technologies
   need it. Goal: tagged fields show validator engine (`validate` v9, `binding` v10) and rule
   names; custom tag `notnull` registered by `RegisterValidation` is recognized.
   Proof sketch: support example with ``Email string `json:"email" binding:"required,email"` ``
   and ``Username string `validate:"required"` `` shows `required`/`email` on both fields;
   edge cases: `json:"required"` alone gives nothing, a non-struct string tag gives nothing,
   unregistered custom tag gives only its literal name. Run example before/after (0 -> 2
   fields in fixture); on echo/gin expect 10 + 27 tagged fields; fresh index equals edit;
   `$BLOOD check`, limits clean.
2. **Testify `assert` calls and `assert.New(t)` receivers** — 481 assertion calls and 84
   constructors in 2 public repos, 0 covered. Folders: new `support/go/test/testify/`
   (`rules.yaml`, `library.yaml`, `example/`). Goal: direct `assert.<Method>` calls and
   methods on `assert.New(t)` receivers (including a local variable named `assert` shadowing
   the package) link to the enclosing `Test*` function in the graph. Proof sketch: support
   example `func TestX(t *testing.T) { a := assert.New(t); a.Equal(1, 1) }` yields one
   test -> assertion link; edge cases: `assert.NoError(t, handler(c))` does not make
   `handler` the caller, `require`/`mock`/`suite` stay uncovered until counted, and a
   non-testifier `assert` variable gives nothing. Run before/after on the example (0 -> links
   for test methods); gin has 84 constructors + 365 receiver calls, echo 116 direct calls;
   fresh equals edit; limits clean.
3. **AWS SDK v2 paginator and unmeasured service forms** — fixtures cover 73 call sites/15
   operations; 52 operations are configured, but `New*Paginator`, waiters and services
   outside the 52-operation table are not handled and real-repo frequency is unknown.
   Folder: `support/cloud/aws/<service>/` for the service's rule additions where its layout
   allows, with shared `rules/calls/aws.json` and `src/systems/values/aws/aws_calls.blood`
   for the shared call form. Goal: first bounded task = one paginator form, for example
   `db.NewQueryPaginator(ctx, &dynamodb.QueryInput{TableName: aws.String("orders")})`,
   gives `READS -> orders` once on its `Pages`/`Next` loop. Proof sketch: add an example
   using `NewQueryPaginator` (and a `TableName` helper); before change only `CALLS` outside
   ext, after change `READS -> orders`; edge cases: unknown table gives no link, a string
   `"NewQueryPaginator"` gives nothing, existing 33 fixture files/73 sites stay identical.
   Confirm counts on a public Go AWS SDK v2 repository before opening a real task.
4. **Wire provider sets and injectors** — **not known** (0 observed). Folder: new
   `support/go/di/google-wire/` (`rules.yaml`, `library.yaml`, `example/`). Goal:
   `wire.NewSet`/`wire.Build`/`wire.Struct` lists link the injector function to the
   provider functions actually in its sets (`wire.Bind`/`wire.Value` do not invent calls).
   Proof sketch: example with `var Set = wire.NewSet(NewDB, NewStore)`,
   `func Init() *Server { wire.Build(Set, NewServer); return nil }` shows `Init` -> `NewDB`,
   `NewStore`, `NewServer`; edge cases: provider declared but not in the set gives nothing,
   a string `"NewDB"` or comment gives nothing, `//go:build wireinject` and generated
   `wire_gen.go` do not duplicate links. Before/after example check; fresh equals edit;
   limits clean.
5. **FX provide/invoke/module wiring** — **not known** (0 observed). Folder: new
   `support/go/di/uber-fx/` (`rules.yaml`, `library.yaml`, `example/`). Goal:
   `fx.Provide`, `fx.Invoke`, `fx.Module`, `fx.Supply` calls link the wiring function to the
   functions they name, including options passed through a module. Proof sketch: example
   `fx.New(fx.Provide(NewDB, NewStore), fx.Invoke(StartServer))` shows links to `NewDB`,
   `NewStore`, `StartServer`; edge cases: `fx.Annotate` keeps the wrapped function without a
   false link to the annotation, `fx.In`/`fx.Out` struct tags add no call, strings/comments
   give nothing. Before/after example check; fresh equals edit; limits clean.
