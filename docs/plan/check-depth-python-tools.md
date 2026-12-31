# Check on real projects: Python messaging clients, boto3 and pytest fixtures/groups

Checked 2026-12-31. Three read-only Python projects were checked: a private monorepo
(276 Python files; its name and path are deliberately not written here), `flask-realworld-example-app`
at 4b95fb2 (30 Python files) and `full-stack-fastapi-template` at 7578e89 (43 Python files).
The private tree was copied as Python files only and indexed with `./grafel index`; the public
projects were indexed in full. "True" is read from source with `git grep` and a Python AST
pass, never from the graph. Call-site counts from AST are lower bounds where a file did not
parse (4 files failed the AST pass; the indexer reported 1 syntax-error file).

## Commands (every number)

```sh
. tools/env.sh
# P is the private monorepo root (read only; not named here), F and S are the public projects.
P=<private monorepo root>; F=~/Developer/grafel-work/corpora/flask-realworld-example-app
S=~/Developer/grafel-work/corpora/full-stack-fastapi-template
git -C "$P" ls-files '*.py' | wc -l                       # 276
git -C "$P" grep -lE '^(import boto3|from boto3)' -- '*.py' | wc -l   # 121 files (137 import lines)
git -C "$P" grep -hE 'boto3\.client\(' -- '*.py' | wc -l  # 99 lines / 99 AST calls
git -C "$P" grep -hE 'boto3\.resource\(' -- '*.py' | wc -l # 8 lines / 8 AST calls
git -C "$P" grep -hE 'boto3\.Session\(' -- '*.py' | wc -l # 48 lines / 47 AST calls
git -C "$P" grep -hE '\.get_paginator\(' -- '*.py' | wc -l # 23
git -C "$P" grep -hE '\.paginate\(' -- '*.py' | wc -l     # 23
git -C "$P" grep -lE '^(from|import)[[:space:]]+(celery|kafka|confluent_kafka|pika|aio_pika|kombu|aiokafka|nats|stomp|redis)' -- '*.py' | wc -l # 0
git -C "$P" grep -hE '@pytest\.fixture|@pytest\.yield_fixture' -- '*.py' | wc -l # 30 (private)
git -C "$P" grep -hE '^[[:space:]]*(async[[:space:]]+)?def[[:space:]]+test_' -- '*.py' | wc -l # 309 private
git -C "$P" grep -hE '^[[:space:]]*class[[:space:]]+Test' -- '*.py' | wc -l # 39 private
git -C "$P" grep -hE '@pytest\.mark\.parametrize' -- '*.py' | wc -l # 10 private
git -C "$P" grep -hE '@pytest\.mark\.usefixtures' -- '*.py' | wc -l # 0 private
git -C "$P" grep -lE '@pytest\.fixture|@pytest\.yield_fixture' -- '*.py' | wc -l # 14 fixture files
git -C "$P" grep -hE '@mock_aws|with mock_aws' -- '*.py' | wc -l # 53 private
# Public projects: F has 4 fixtures (2 yield_fixture), 32 tests, 8 Test classes, 4 usefixtures;
# S has 4 fixtures (1 session+autouse, 3 module), 60 tests, 0 Test classes, 0 marks.
# AST counts: fixture injection edges 234 test->fixture + 7 fixture->fixture across all three;
# fixture definitions 38; generator (yield) fixtures 6; tests 401; Test classes 47; conftest files 5.
# AWS operations: 280 client/resource operation calls; 42 match one of the 52 operations in
# rules/calls/aws.json (9 services); 238 are outside the table (28 services). Graph: 30 AWS links
# (13 SENDS_TO, 6 READS, 11 WRITES), 0 RECEIVES_FROM/PUBLISHES_TO/SUBSCRIBES_TO.
```

## Counts

### Python messaging clients

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| Celery `@shared_task`/`@task`, `.delay`/`.apply_async`/`.s`/`.si`, `.send_task`, beat config | 0 imports, 0 calls | `support/python/messaging/celery/` (`rules.yaml`, example) | table + example present; no real use in the three projects |
| kafka-python `.send(topic=...)`, `.subscribe(topics=...)` | 0 imports, 0 calls | `support/python/messaging/kafka/` (`queues.yaml`) | table present, no example, no real use |
| confluent-kafka `.produce(...)`, `.subscribe(...)` | 0 imports, 0 calls | `support/python/messaging/confluent-kafka/` (`queues.yaml`) | table present, no example, no real use |
| pika `basic_publish`, `basic_consume` | 0 imports, 0 calls | `support/python/messaging/pika/` (`queues.yaml`) | table present, no example, no real use |
| SQS via boto3: `send_message` 3, `send_message_batch` 1, `receive_message` 1, `delete_message` 1 | 6 calls (2 in a `_test.py` file) | `support/python/cloud/lines/`, `rules/calls/aws.json` (`sqs` 5 ops) | 2 `send_message` links found; `send_message_batch` 0 (client passed as a constructor parameter); 2 test calls 0 links |
| SNS via boto3: `publish` | 5 calls: 2 `TopicArn`, 3 `TargetArn` | `support/python/cloud/lines/`, `rules/calls/aws.json` (`sns` 2 ops, key `TopicArn` only) | 0 links; `TargetArn` is not a known key and the 2 `TopicArn` values are config expressions |
| Kinesis via boto3: `put_record` | 3 calls | `support/python/cloud/lines/`, `rules/calls/aws.json` (`kinesis` 4 ops) | 2 links found (stream names); 1 missing stream |
| Step Functions via boto3: `start_execution` | 4 calls, all `stateMachineArn` from env | `support/python/cloud/lines/`, `rules/calls/aws.json` (`states` 2 ops) | 0 links; `states` is not in `aws_setting_service` |
| Lambda `invoke` (AWS send form) | 13 calls | `support/python/cloud/lines/`, `rules/calls/aws.json` (`lambda` 2 ops) | 9 links found to CDK/known function names; 4 missing |
| EventBridge `put_events` | 0 calls | `rules/calls/aws.json` (`events` 1 op) | table present; no real use |

The four third-party client tables exist, but none is exercised by a real Python file in these
projects. The real messaging forms are boto3 SQS/SNS/Kinesis/Step Functions calls. The graph has
4 shared message nodes (two literal names from private code and two `sqs:${...}` setting nodes),
no SNS topic, and no `PUBLISHES_TO`/`SUBSCRIBES_TO` Python links.

### boto3

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `import boto3` / `from boto3 import ...` | 121 files (137 import lines); `botocore` 16 files; `moto` 9 files | `support/python/cloud/lines/` (`about.yaml` packages `boto3`), `rules/calls/aws.json` | import gate and value follower reached; 30 services seen |
| `boto3.client("svc", ...)` | 99 calls, 30 services | `support/python/cloud/lines/`, `rules/calls/aws.json` | covered; service follows the literal argument, client receiver followed |
| `boto3.Session(...)` then `session.client("svc")` | 47 `Session` calls (37 `profile_name`, 13 `region_name`); 39 `session.client` calls | same | covered; probe gives `WRITES` from a session S3 client |
| `boto3.resource(...)` / `session.resource(...)` | 8 `boto3.resource` + 3 `session.resource` calls (dynamodb 8, s3 2, sqs 1) | same; `handles`/`handle_ops` in `rules/calls/aws.json` | resource identity covered; `Table`/`Bucket` handles followed for table ops |
| `from boto3 import client; client("svc")` | 12 calls in 4 files | same | covered; probe gives `SENDS_TO` from `client("sqs")` |
| Client/resource operations | 280 calls on 30 services | `rules/calls/aws.json`: 52 operations on 9 services (`cognito`, `dynamodb`, `events`, `kinesis`, `lambda`, `s3`, `sns`, `sqs`, `states`) | 42/280 (15%) match the table; 238/280 (85%) use operations absent from the table, across 28 service names (top: ssm 39, quicksight 32, codedeploy 22, sqs 20, s3 17, codepipeline 15, redshift-data 14, ec2 12, dynamodb 11, ecs 10, sts 9, stepfunctions 4, sns 4, rds 4) |
| Resource handles (`dynamodb.Table`, `s3.Bucket`) | 7 `Table` + 3 `Bucket` factories; 14 table handle ops (`scan` 5, `delete_item` 3, `put_item` 2, `batch_writer` 2, `update_item` 1, `query` 1) | `handles`, `handle_ops` in `rules/calls/aws.json` | covered; probe `Table.scan` gives `READS`, `batch_writer` gives `WRITES`; graph has 10 datastore/write links from handles |
| `client.get_paginator("op")` and `.paginate(...)` | 23 `get_paginator` calls, 23 `.paginate` calls | none in `rules/calls/aws.json`; no paginator handling in `src/systems/values/aws/` | missing; probe S3 `get_paginator("list_objects_v2").paginate(Bucket=...)` gives 0 links |
| SNS `publish(TargetArn=...)` | 3 of 5 SNS `publish` calls | `rules/calls/aws.json` `Publish` has only `key: TopicArn` | missing; probe `TopicArn` links, `TargetArn` does not (the parser already supports `other`) |
| AWS setting-only resources for `states`/`kinesis`/`events`/`lambda` | 4 Step Functions env `stateMachineArn` calls; 2 `sqs:${...}` links show the existing setting-node form | `src/systems/values/aws/aws_setting.blood`: `aws_setting_service` limited to `s3`, `sqs`, `sns`, `dynamodb`, `cognito` | missing; `aws_kind` already maps `states`, `kinesis`, `events`, `s3`, etc. |
| Boto3 clients passed through a constructor/helper parameter | 1 `send_message_batch` call on `self.sqs_client` assigned from `__init__(sqs_client)`; other wrappers exist | `src/systems/values/aws/aws_calls.blood` receiver check + call-site data | missing when the caller's client type is not followed into the helper (lower frequency; not ranked first) |

The 30 AWS links found were checked against their source calls: 13 `SENDS_TO` (Kinesis/SQS and
Lambda/Step Functions function targets), 6 `READS` (S3/DynamoDB/Redshift paths), 11 `WRITES`
(S3/DynamoDB). No wrong target was found; the missing forms above account for the main links
not emitted. One `WRITES` link came from a test file named `*_test.py`, because the value
follower's test-path check does not recognise that pytest naming (see pytest gaps).

### pytest fixtures/groups

| Form | Frequency | Current support folder | Coverage |
|---|---:|---|---|
| `def test_*` test functions | 401 (private 309, flask 32, fastapi 60) | none for Python test metadata; only adjacent `support/python/testing/factory-boy/` | functions exist as ordinary function nodes (309/33/60 found), but 0 `test-entry` facts and 0 `tests:` impact entries |
| `class Test*` test classes | 47 (private 39, flask 8, fastapi 0) | none | class/type nodes exist, but no test-group or test-entry link/fact |
| `@pytest.fixture` / `@pytest.yield_fixture` definitions | 38 (private 30, flask 4, fastapi 4): bare 8, `fixture()` 14, `fixture(args)` 14, `yield_fixture` 2 | none (`support/python/testing/pytest/` does not exist) | 0 fixture facts/nodes; 0/38 recognised |
| Fixture options | `autouse=True` 5, `scope="session"` 5, `scope="module"` 3, `scope="function"` 1, `params=` + `ids=` 1, generator/`yield` fixtures 6 | none | missing |
| Test -> fixture injection | 234 edges (private 84, flask 27, fastapi 123); 28 distinct fixture names used | none | missing; no links from test functions to fixture functions |
| Fixture -> fixture dependencies | 7 edges (private 1, flask 3, fastapi 3) | none | missing |
| `conftest.py` fixtures | 14 fixtures in 5 files (private 6 in 2 of 3, flask 4, fastapi 4) | none | missing; no folder/session scope inheritance or shadowing |
| `@pytest.mark.parametrize` | 10 (private 10 in 5 files; public 0) | none | missing; classes are ordinary classes, marks are not recorded |
| `@pytest.mark.usefixtures` | 4 (flask 4; private/public others 0) | none | missing |
| `moto` `@mock_aws`/`with mock_aws` test isolation | 53 uses in 9 private files | none (not a rule; calls still parse as ordinary code) | not represented as a fixture/test form; test path gate issue noted above |
| factory-boy factories | 2 calls in flask tests (covered path) | `support/python/testing/factory-boy/` (`rules.yaml`, example) | covered for SQLAlchemy model factory writes; not a pytest form |

## Ranked gaps

Ranked by real call/edge frequency and resulting graph value. Each candidate is one bounded
10-20 minute task; proof sketches use the input/output forms of `tools/examples.py`.

### pytest fixtures/groups

1. **Pytest fixture definitions and injection graph (38 fixtures, 241 fixture edges, 5 conftest files).**
   Goal: in Python test files and `conftest.py`, a function decorated with `@pytest.fixture` or
   `@pytest.fixture(...)` or `@pytest.yield_fixture(...)` gets a fixture record (`fixture = pytest`,
   name, scope, autouse, yield/return, file/line); a test function whose parameter name matches a
   fixture in the same file or nearest `conftest.py` gets a link to that fixture, and a fixture
   whose parameter matches another fixture gets a fixture-to-fixture link. Record the module/
   folder scope of each conftest fixture and the default function scope. Folders: new
   `support/python/testing/pytest/` (`about.yaml`, `rules.yaml`, `library.yaml` if needed),
   `src/languages/python/nodes.blood` or `link_nodes.blood`; example under
   `support/python/testing/pytest/example/`.
   Proof sketch: input `tests/conftest.py` with `@pytest.fixture\ndef db():\n    yield 1\n` and
   `tests/test_user.py` with `def test_create(db): ...` and `def helper(db): ...`; output
   `fact db fixture = pytest`, `fact test_create test-entry = pytest`, link/edge from
   `test_create` to `db`; `helper` gets no `test-entry` or test link. Edge cases: bare
   `@pytest.fixture` vs `fixture()`, `scope="session"`/`"module"`, `autouse=True` attaches to
   tests in scope without a parameter, two same-named fixtures in nested `conftest.py` shadow by
   nearest folder, `yield` fixture is still a fixture, `requests_mock`/plugin fixtures with no
   project definition give no fixture link, fixture in a non-test helper file is not counted.

2. **Pytest test entries and groups/marks (401 test functions, 47 `Test*` classes, 10 parametrize, 4 usefixtures).**
   Goal: a `def test_*` / `async def test_*` in a pytest test file (`test_*.py`, `*_test.py`,
   or under `tests/`) and a `def test_*` method inside `class Test*` get the fact
   `test-entry = pytest`; a `class Test*` gets a group/group-name fact and methods inherit it;
   `@pytest.mark.parametrize` and `@pytest.mark.usefixtures` are recorded as facts (marker
   and fixture names), not as new nodes. Folders: new `support/python/testing/pytest/` with
   example, plus Python node/fact emission in `src/languages/python/nodes.blood`/`link_nodes.blood`
   (mirror the existing PHP `test-entry = phpunit` path), optional `group(...)` handling in
   `src/questions/show`/`show` if shown.
   Proof sketch: input `tests/test_models.py` with `@pytest.mark.parametrize("x", [1, 2])\ndef test_x(x): ...`
   and `@pytest.mark.usefixtures("db")\nclass TestUser:\n    def test_create(self): ...`;
   output `fact test_x test-entry = pytest`, `fact TestUser.test_create test-entry = pytest`,
   group fact for `TestUser`, parametrize/usefixtures facts; `grafel impact` lists `test_x` and
   `TestUser.test_create` as tests. Edge cases: `def test_*` outside a test file gives no entry;
   private/`xy`/helper methods not `test*` give none; commented/decorated lookalikes and string
   text ignored; inherited `class ChildTest(BaseTest)` inherits only the base test methods that
   exist in source; class-level `usefixtures` applies to its test methods; unspecified marks
   are recorded as names only, never guessed.

3. **Pytest test-path gate in the value follower (`*_test.py`, `test_*.py` outside `tests/`).**
   Goal: `needs_is_test` treats Python files named `test_*.py` and `*_test.py` as test code,
   the same naming pytest discovers, so test fixtures/setup must not emit AWS or HTTP links;
   the language `is_test` already recognises `_test.` and `/test_`. Folders:
   `src/systems/values/needs/needs.blood` (`needs_is_test`), maybe one shared helper with
   `src/core/files/files_ending.blood`; no new support rule; test via value-follower example.
   Proof sketch: input `app_test.py` with a `@pytest.fixture` creating `boto3.client("s3")` and
   calling `put_object(Bucket="b")`, beside production `app.py` doing the same; output `app.py`
   still gets `WRITES b`, `app_test.py` gets no AWS link; edge cases: `test_foo.py` at repo
   root, `foo_test.py` under `src/`, `tests/` path already covered, non-test `contest.py` and
   `app.py` unchanged, one Python file with only a test helper still excluded from AWS links.
   Frequency: 32 private test-named files, 10 public; 1 current false AWS `WRITES` link.

### Python messaging clients

4. **Step Functions, Kinesis, EventBridge and Lambda setting-only AWS resources (4+ real calls).**
   Goal: a messaging call whose only resource name is an env setting gives a shared setting
   resource node for `states` (`states:${STEP_FUNCTION_ARN}`, state-machine form), `kinesis`
   (`kinesis:${STREAM}`, stream form), `events` (`events:${BUS}`, event-bus form) and `lambda`
   (`lambda:${FUNCTION}`, function form), using the existing `<service>:<path>` normal form;
   extend `aws_setting_service` in `src/systems/values/aws/aws_setting.blood` (service-to-sub
   mapping in `kind_of_service`, node kind in `aws_kind`, both in `aws.blood`), no new service name in shared code. Folders:
   `src/systems/values/aws/aws_setting.blood`, `aws.blood`, `rules/calls/aws.json` only if an
   operation key is missing; example under `support/python/cloud/lines/example/` or
   `examples/aws-settings/`.
   Proof sketch: input `sf = boto3.client("stepfunctions"); sf.start_execution(stateMachineArn=os.environ["STEP_FUNCTION_ARN"], ...)`
   and `k = boto3.client("kinesis"); k.put_record(StreamName=os.environ["STREAM"], ...)`; output
   `SENDS_TO states:${STEP_FUNCTION_ARN}` and `SENDS_TO kinesis:${STREAM}`. Edge cases: a
   CDK/CloudFormation/Terraform-known ARN/name wins and emits no setting node; a literal name
   still uses the literal resource; unknown setting expression with concatenation gives a
   setting node only when no unknown `{}` part remains (existing rule); `s3`/`sqs`/`sns`/
   `dynamodb`/`cognito` output unchanged; non-messaging service calls unchanged.

5. **SNS `Publish` alternate `TargetArn` key (3 real calls, 1 literal ARN).**
   Goal: SNS `publish`/`publish_batch` accept either `TopicArn` or `TargetArn` as the address,
   using the existing `other` field in `rules/calls/aws.json` (`lib_anycase` fallback already
   tries `op.other` when `op.key` is undefined). Folders: `rules/calls/aws.json` (`Publish`,
   `PublishBatch` entries; hand-written table), `support/python/cloud/lines/example/` added
   case; no engine change expected.
   Proof sketch: input `sns = boto3.client("sns"); sns.publish(TargetArn="arn:aws:sns:us-east-1:1:t", Message="x")`
   and `sns.publish(TopicArn="arn:aws:sns:us-east-1:1:t2", Message="x")`; output
   `SENDS_TO t` and `SENDS_TO t2`, one link each. Edge cases: `TargetArn` only with no
   `TopicArn` links; `TopicArn` still wins when both are present (or both links if both values
   are known); dynamic/unresolved `TargetArn` gives no link or setting node as today;
   non-SNS `publish` with the same method name does not link; `PublishBatch` entries without
   their own address keep no link.

### boto3

6. **Boto3 paginator form: follow `client.get_paginator("op")` to `.paginate(...)` (23 + 23 calls).**
   Goal: a `client.get_paginator("Operation")` call names the underlying client operation, and
   a later `paginator.paginate(...)` (assigned local or chained) emits the same AWS link as a
   direct operation call using the paginate call's keyword/positional arguments and line, only
   when `Operation` is in `rules/calls/aws.json`; follow local variable assignment and direct
   chain, no new operation names. Folders: `src/systems/values/aws/aws_calls.blood` (or a small
   helper file in `src/systems/values/aws/`), example under `support/python/cloud/lines/example/`.
   Proof sketch: input `s3 = boto3.client("s3"); p = s3.get_paginator("list_objects_v2"); p.paginate(Bucket="b")`
   and `s3.get_paginator("list_objects_v2").paginate(Bucket="b2")`; output `READS b` and
   `READS b2` at the paginate calls. Edge cases: dynamic operation string gives no link;
   paginator created but never paginated gives no link; `paginate` on an unknown/foreign object
   gives no link; operations not in the table stay open (including all current private
   `list_*`/`describe_*` paginators until those services are added); line is the `paginate`
   call line; `NextToken`/`ContinuationToken` loops do not duplicate the same link.

7. **Boto3 operation-table breadth (238/280 calls on 28 services; small slices first).**
   Goal: add one bounded slice of real operations with a clear resource identifier, not a bulk
   import of management calls. First slice: Redshift Data API (14 calls: `execute_statement` 7,
   `describe_statement` 4, `get_statement_result` 2, `batch_execute_statement` 1), mapping
   execute/batch to the database datastore writes and describe/get-result to reads using the
   new `Database`/`ClusterIdentifier` keys in those operation entries; second slice: SSM Parameter Store (39 calls) or
   EC2/ECS/CodePipeline management calls only where a named resource fits an existing normal
   form. Folders: `rules/calls/aws.json` (hand-written table; no framework name in code),
   `support/python/cloud/lines/example/`; no per-service code unless a key form is missing.
   Proof sketch: input `rd = boto3.client("redshift-data"); rd.execute_statement(Database="app_db", Sql="...")`
   and `rd.describe_statement(Id="...")`; output `WRITES app_db` and `READS`
   linkage according to the chosen datastore normal form; edge cases: unknown `Database` value
   gives no link; `describe_statement` without a database key gives no guessed datastore;
   management-only operations (`create_queue`, `describe_db_instances`, `list_*`) give no
   resource link; existing 52 operations and their current 30 links unchanged; new slice must
   not change any example graph except the support example.

Open:
- Only one project had real boto3/pytest use; the two public projects add only pytest
  fixtures/tests and no boto3 or third-party messaging clients. Three third-party messaging
  client tables (`kafka`, `confluent-kafka`, `pika`) still have no example folder and were not
  exercised on a real repository; their forms remain covered only by `support/` tables.
- Boto3 management calls (`create_queue`, `describe_*`, `list_*`, etc.) were counted as call
  sites but are not required to produce resource links; only calls carrying a resource name
  were judged as missing links. Only 280 client/resource operation calls and 42 table matches
  are AST lower bounds (4 files did not parse).
- No private repository names, paths, file paths or line numbers are recorded here.
