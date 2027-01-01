# Check on real forms: Java AWS SDK v2 clients (AWS calls and services)

Checked 2026-12-31 against `quarkus-quickstarts` at `89a14d4` for the AWS calls and services epic. This is a bounded
inventory of Java AWS SDK v2 client forms, their frequency and current graph
coverage, with ranked gaps. No program, support table or example was changed.

## Sample and counting rule

- Public corpus: `quarkus-quickstarts` is the only available Java repository
  with AWS SDK v2 imports. Its seven `amazon-*` modules have 23 main Java files
  importing `software.amazon.awssdk`: S3, DynamoDB, SQS, SNS, KMS, SES and SSM.
  The other twelve available public repositories have 0 Java files importing
  `software.amazon.awssdk`. `amazon-sqs-connector-quickstart` uses the Quarkus
  SQS connector, not the AWS SDK v2 client, and is not counted.
- First-party Java fixtures: `examples/calls`, `examples/calls-shapes`,
  `examples/calls-values` and `examples/aws-lambda-files`, plus the DynamoDB
  probe shapes in temporary checks below. `support/jvm/aws-dynamodb-mapper/`
  covers SDK v1 `com.amazonaws.services.dynamodbv2.datamodeling.DynamoDBMapper`;
  it is not AWS SDK v2 coverage even though one example imports the v2
  `DynamoDbBean` annotation.
- Counting rule: one row per written client call form. Frequency is main-code
  call sites in `quarkus-quickstarts`; first-party fixture hits are shown
  separately and are not added to public frequency. Request-builder sites are
  counted separately from client calls. One link per caller, resource and kind
  is expected; helper methods and callers are not double-counted. Tests, imports
  and comments are not counted. A resource address is the literal, configuration
  value or project-helper result used by the request.
- Lambda, Step Functions and Cognito have 0 public or fixture hits. Their forms
  below come from the SDK v2 API shape, `rules/calls/aws.json`, and a temporary
  probe; zero frequency is a sample limit, not universal absence.

## Commands

```sh
. tools/env.sh
Q=<quarkus-quickstarts checkout>
T=$(mktemp -d)
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"

# Java files importing SDK v2: 23 (all in the seven amazon-* quickstarts)
git -C "$Q" grep -lE 'software\.amazon\.awssdk' -- '*.java' | wc -l

# Client call counts, main Java only
git -C "$Q" grep -oE '\.(putObject|getObject|getObjectAsBytes|listObjects)\(' \
  -- 'amazon-s3-quickstart/src/main/java/*.java' | wc -l          # 6
git -C "$Q" grep -oE '\.(scan|scanPaginator|putItem|getItem)\(' \
  -- 'amazon-dynamodb-quickstart/src/main/java/*.java' | wc -l    # 6
git -C "$Q" grep -oE '\.(sendMessage|receiveMessage)\(' \
  -- 'amazon-sqs-quickstart/src/main/java/*.java' | wc -l         # 4
git -C "$Q" grep -oE '\.(publish|subscribe|confirmSubscription|unsubscribe)\(' \
  -- 'amazon-sns-quickstart/src/main/java/*.java' | wc -l         # 8
git -C "$Q" grep -oE '\.(encrypt|decrypt)\(' \
  -- 'amazon-kms-quickstart/src/main/java/*.java' | wc -l         # 4
git -C "$Q" grep -oE '\.sendEmail\(' \
  -- 'amazon-ses-quickstart/src/main/java/*.java' | wc -l         # 2
git -C "$Q" grep -oE '\.(getParametersByPath|putParameter|getParameter)\(' \
  -- 'amazon-ssm-quickstart/src/main/java/*.java' | wc -l         # 6
git -C "$Q" grep -oE '(Scan|PutItem|GetItem|PutObject|GetObject|ListObjects)Request\.builder\(\)|AttributeValue\.builder\(\)' \
  -- 'amazon-*/src/main/java/*.java' | wc -l                      # 10

# SDK operation links in the quickstarts (none from an SDK call; the three
# rows are the unrelated java-sql-reads rule on the GetTableName literal)
sqlite3 "$T/quarkus/graph.db" "
  select l.kind, n.name, coalesce(d.name, o.name), f.path, l.line
  from link l join node n on n.id=l.src join file f on f.node=n.file
  left join node d on d.id=l.dst left join outside o on o.id=-l.dst
  where f.path like 'amazon-%' and l.kind in (12,13,14,15)
  order by f.path, l.line;"
```

Observed from the commands: S3 6 client calls, DynamoDB 6, SQS 4, SNS 8, KMS 4,
SES 2, SSM 6; 10 request-builder sites (S3 4, DynamoDB 6). The indexed
quickstarts graph has 0 `SENDS_TO`/`RECEIVES_FROM`/`READS`/`WRITES` links at an
AWS SDK call site. It has three `java-sql-reads` READS links to `QuarkusFruits`,
coming from the generic Java literal-SQL rule, not from `DynamoDbClient`.

A temporary Java probe (not checked in) with literal request fields established
the shared-rule baseline: `s3.getObject` -> `READS media`; one-arg
`s3.putObject` lambda or a two-arg builder object -> `WRITES media`;
`s3.putObject(lambda, body)` -> only `CALLS`; `s3.getObjectAsBytes`,
`s3.listObjects` and `dynamodb.scanPaginator` -> only `CALLS`;
`dynamodb.putItem` -> `WRITES orders`; `dynamodb.getItem`/`scan` ->
`READS orders`; `sqs.sendMessage` -> `SENDS_TO q`; `sqs.receiveMessage` ->
`RECEIVES_FROM q`; `lambda.invoke` -> `SENDS_TO fn`; `sfn.startExecution` ->
`SENDS_TO flow`; `cognito.adminGetUser` -> `READS pool`.

## Counts

### Coverage summary

| Form | True (public) | Found by SDK rules | Missing | Wrong |
|---|---:|---:|---:|---:|
| S3 client calls (`putObject`, `getObject`, `getObjectAsBytes`, `listObjects`) | 6 | 0 | 6 | 0 |
| DynamoDB client calls (`scan`, `scanPaginator`, `putItem`, `getItem`) | 6 | 0 | 6 | 0 |
| SQS client calls (`sendMessage`, `receiveMessage`) | 4 | 0 | 4 | 0 |
| Lambda client calls (`invoke`, `invokeAsync`) | 0 | 0 | 0 | 0 |
| Step Functions client calls (`startExecution`, `startSyncExecution`) | 0 | 0 | 0 | 0 |
| Cognito client calls (`adminGetUser`, admin user-pool methods) | 0 | 0 | 0 | 0 |
| Other observed SDK v2 calls (SNS 8, KMS 4, SES 2, SSM 6) | 20 | 0 | 20 | 0 |

All Java SDK v2 forms that are covered anywhere use the shared tables in
`rules/calls/aws.json` with `src/systems/values/aws/aws_calls.blood`; the service
folders under `support/cloud/aws/<service>/` hold only CDK, CloudFormation and
Terraform descriptions, not Java SDK rules. There is no Java-specific SDK v2
support folder.

### S3 (support folder `support/cloud/aws/s3/`; operations in `rules/calls/aws.json`)

| Form | Public calls | First-party fixture | Current coverage | Support folder |
|---|---:|---|---|---|
| `S3Client.putObject(request, RequestBody.fromFile(...))` and `S3AsyncClient.putObject(request, AsyncRequestBody.fromFile(...))` | 2 | 0 for this form; `Exporter` is the gap-4 two-arg lambda negative | Missing in quickstarts: request is helper-returned and bucket is `@ConfigProperty`; probe two-arg lambda with literal bucket gives only `CALLS`, while one-arg lambda and two-arg builder object give `WRITES` | `support/cloud/aws/s3/` |
| `S3Client.getObjectAsBytes(request)` | 1 | 0 | Missing: `getObjectAsBytes` is not an operation name (only `GetObject`), and request is helper-returned | `support/cloud/aws/s3/` |
| `S3AsyncClient.getObject(request, AsyncResponseTransformer.toPublisher())` | 1 | 0 for this form; sync `S3Client.getObject(lambda)` in `examples/calls` gives `READS s3:${BUCKET}` | Missing for async two-arg lambda (probe gives only `CALLS`); async builder object gives `READS media` | `support/cloud/aws/s3/` |
| `S3Client.listObjects(request)` and `S3AsyncClient.listObjects(request)` | 2 | 0 | Missing: operation table has `ListObjectsV2`, not `ListObjects`; request built with config bucket | `support/cloud/aws/s3/` |
| `PutObjectRequest.builder` 1, `GetObjectRequest.builder` 1, `ListObjectsRequest.builder` 2 | 4 | 0 | Builder calls are outside `CALLS`; helper return values are not evaluated into the client call | `support/cloud/aws/s3/` |
| `bucketName` field from `@ConfigProperty(name = "bucket.name")`, properties `quarkus.s3.quickstart` | 4 builder sites | 0 | Not resolved: `@ConfigProperty` is not handled like `@Value`/`@ConfigurationProperties` | `support/cloud/aws/s3/` |

### DynamoDB (support folder `support/cloud/aws/dynamodb/`; operations in `rules/calls/aws.json`)

| Form | Public calls | First-party fixture | Current coverage | Support folder |
|---|---:|---|---|---|
| `DynamoDbAsyncClient.scan(scanRequest())` | 1 | 0 | `Scan` operation is covered directly (`scan(lambda)` probe gives `READS orders`); quickstart misses helper-returned `ScanRequest` | `support/cloud/aws/dynamodb/` |
| `DynamoDbClient.scanPaginator(scanRequest())` | 1 | 0 | Missing: `scanPaginator` is not in the operation table and request is helper-returned; probe gives only `CALLS` | `support/cloud/aws/dynamodb/` |
| `DynamoDbClient/AsyncClient.putItem(putRequest(...))` | 2 | 1 covered enhanced table (`examples/calls`: `WRITES orders-archive`) | `PutItem` covered for direct builder/lambda (`WRITES orders`); quickstart misses helper-returned request | `support/cloud/aws/dynamodb/` |
| `DynamoDbClient/AsyncClient.getItem(getRequest(...))` | 2 | 0 | `GetItem` covered for direct lambda (`READS orders`); quickstart misses helper-returned request | `support/cloud/aws/dynamodb/` |
| `ScanRequest.builder` 1, `PutItemRequest.builder` 1, `GetItemRequest.builder` 1, `AttributeValue.builder().s` 3 | 6 | 0 | Builder calls are outside `CALLS`; table name comes from `getTableName()` returning literal `QuarkusFruits` through helper methods | `support/cloud/aws/dynamodb/` |
| Enhanced client `DynamoDbEnhancedClient.table(...)` + `DynamoDbTable.putItem(...)` | 0 | 1 covered (`examples/calls`) | Covered by shared values handling; no Java folder | `support/cloud/aws/dynamodb/`; SDK v1 mapper is `support/jvm/aws-dynamodb-mapper/` |

### SQS (support folder `support/cloud/aws/sqs/`; operations in `rules/calls/aws.json`)

| Form | Public calls | First-party fixture | Current coverage | Support folder |
|---|---:|---|---|---|
| `SqsClient.sendMessage(lambda)` | 1 | 4 lambda hits covered in `examples/calls-values` (`SENDS_TO audit-queue`, `Claim-Locks`, `Default-Locks`); builder objects in `examples/aws-lambda-files` and `examples/calls` also link | Covered when address is literal/constant/getter; quickstart misses because `queueUrl` is `@ConfigProperty(name = "queue.url")` with `queue.url=Quarkus` | `support/cloud/aws/sqs/` |
| `SqsAsyncClient.sendMessage(lambda)` | 1 | 0 | Same as sync: covered form, missing config-property field value | `support/cloud/aws/sqs/` |
| `SqsClient/AsyncClient.receiveMessage(lambda)` | 2 | 0 | Access covered by probe (`RECEIVES_FROM q`); quickstart misses config-property `queueUrl`, expected `RECEIVES_FROM Quarkus` | `support/cloud/aws/sqs/` |
| Inline lambda `r -> r.queueUrl(queueUrl)` | 4 | 0 | Lambda builder is read; `queueUrl` field annotation is not resolved | `support/cloud/aws/sqs/` |
| `@SqsListener` annotation (Spring Cloud AWS, not SDK v2 client call) | 0 | 3 in `examples/calls-values` | Not counted as an SDK v2 client form | not an AWS SDK v2 folder |

### Lambda, Step Functions and Cognito (0 public, 0 fixtures)

| Form | Public calls | Current coverage | Support folder |
|---|---:|---|---|
| `LambdaClient.invoke` / `invokeAsync` with `functionName` | 0 | Shared rule covers inline builder; probe `lambda.invoke(r -> r.functionName("fn").payload(null))` gives `SENDS_TO fn`; no checked-in Java fixture | `support/cloud/aws/lambda/` |
| `SfnClient.startExecution` / `startSyncExecution` with `stateMachineArn` | 0 | Shared rule covers inline builder; probe `startExecution(r -> r.stateMachineArn("arn:aws:states:us-east-1:1:stateMachine:flow").input("{}"))` gives `SENDS_TO flow`; no checked-in Java fixture | `support/cloud/aws/stepfunctions/` |
| `CognitoIdentityProviderClient.adminGetUser` and other admin user-pool methods | 0 | Shared rule covers inline builder; probe `adminGetUser(r -> r.userPoolId("pool").username("u"))` gives `READS pool`; no checked-in Java fixture | `support/cloud/aws/cognito/` |

### Other observed SDK v2 services (out of the first five epic services)

| Form | Public calls | Current coverage | Support folder |
|---|---:|---|---|
| SNS `publish` 2, `subscribe` 2, `confirmSubscription` 2, `unsubscribe` 2 | 8 | `Publish` is in the operation table but `topicArn` is `@ConfigProperty` unresolved; subscribe/confirm/unsubscribe are not in the operation table | `support/cloud/aws/sns/` |
| KMS `encrypt` 2, `decrypt` 2 | 4 | No operation entries; calls are outside `CALLS` only | `support/cloud/aws/kms/` |
| SES `sendEmail` 2 | 2 | No operation entries; calls are outside `CALLS` only | no `support/cloud/aws/ses/` folder |
| SSM `getParametersByPath` 2, `putParameter` 2, `getParameter` 2 | 6 | No operation entries; request objects come from helper methods | `support/cloud/aws/ssm/` |

## Ranked gaps

Ranking favours observed public frequency and bounded work: rule-only mappings
first, then the shared value/helper gap that hides all S3/DynamoDB/SSM request
objects, then configuration values, then form-specific and zero-frequency
work.

1. **Rule-only operation aliases for observed S3/DynamoDB calls (4 public calls).**
   Goal: `S3Client.getObjectAsBytes` (1), `S3Client/AsyncClient.listObjects` (2)
   and `DynamoDbClient.scanPaginator` (1) map to the same resource operation as
   `GetObject`, `ListObjectsV2` and `Scan`. Support:
   `support/cloud/aws/s3/` and `support/cloud/aws/dynamodb/` (existing service
   folders) plus `rules/calls/aws.json` (operation entries; no new
   code). Input: `s3.getObjectAsBytes(r -> r.bucket("media").key("k"))`,
   `s3.listObjects(r -> r.bucket("media"))`,
   `db.scanPaginator(r -> r.tableName("orders"))`. Output: `READS media` twice
   and `READS orders`. Edge cases: a project-local `listObjects`/`scanPaginator`
   method gives no link; existing `getObject`/`listObjectsV2`/`scan` links stay
   byte-identical; unknown bucket/table gives no link. Proof sketch: add one
   Java fixture with these three forms and their lookalikes, write expected
   once, read the new lines, and run the edit reindex check; `$BLOOD check`.

2. **Request object returned by a project helper (16 public calls; S3 4,
   DynamoDB 6, SSM 6).** Goal: a client call whose request argument is a project
   helper (`buildPutRequest(formData)`, `buildGetRequest(objectKey)`,
   `scanRequest()`, `putRequest(fruit)`, `getRequest(name)`,
   `generateGetParameterRequest(name)`) uses the request object built in that
   helper so its bucket/table/name address resolves. Support:
   `support/cloud/aws/s3/`, `support/cloud/aws/dynamodb/`, through shared
   `src/systems/values/aws/aws_calls.blood` / value evaluation; no Java-only
   folder. Input: helper returning
   `PutObjectRequest.builder().bucket("media").key("k").build()` called as
   `s3.putObject(buildPutRequest(formData), RequestBody.fromFile(file))`; helper
   returning `ScanRequest.builder().tableName("orders").build()` called as
   `dynamoDB.scan(scanRequest())`. Output: `WRITES media`, `READS orders`.
   Edge cases: helper returning a non-request object or unknown table/bucket
   gives no link; a helper with two conflicting literal addresses stays
   unresolved rather than guessing; fixture `Exporter` with a request
   parameter stays no-link; edit test. Proof sketch: add helper-shaped Java
   forms with one positive and one ambiguous/unknown helper to an example, write
   graph once, confirm the positive links and no lookalike, then reindex the
   quickstarts and read every new S3/DynamoDB link.

3. **`@ConfigProperty` field values from `application.properties` (26 public
   call sites; SQS 4, S3 6, SNS 6, KMS 4, SSM 6).** Goal:
   `@ConfigProperty(name = "queue.url") String queueUrl` resolves to
   `queue.url=Quarkus`, so the four SQS calls give `SENDS_TO Quarkus` twice and
   `RECEIVES_FROM Quarkus` twice; S3 `bucket.name=quarkus.s3.quickstart` gives
   the S3 bucket address. Support: new
   `support/jvm/microprofile/config/` for
   `org.eclipse.microprofile.config.inject.ConfigProperty`, wired into the
   existing settings path in `src/systems/values/eval/fields.blood` and
   `conf.blood`; AWS service folders stay `support/cloud/aws/sqs/` and
   `support/cloud/aws/s3/`. Input: the quickstart shape with the annotation and
   properties file. Output: `SENDS_TO Quarkus` / `RECEIVES_FROM Quarkus`.
   Edge cases: a missing property or an unresolved `${...}` keeps the setting
   path or gives no guessed value; a field without the annotation or without
   `name` gives no guess; edit the properties value and the link changes; edit
   test. Proof sketch: fixture with one annotated queue field and one
   application.properties entry; assert the SQS links and an unchanged
   lookalike field named `queueUrl` with no annotation.

4. **S3 two-argument lambda forms: `putObject(lambda, body)` and async
   `getObject(lambda, transformer)` (2 public calls; 1 no-link fixture).**
   Goal: `s3.putObject(r -> r.bucket("media").key("k"), RequestBody.fromFile(file))`
   and its async body overload give `WRITES media`;
   `s3Async.getObject(r -> r.bucket("media").key("k"), AsyncResponseTransformer.toPublisher())`
   gives `READS media`. Support:
   `support/cloud/aws/s3/` and shared `src/systems/values/aws/aws_calls.blood`
   argument selection. Input: literal bucket with a builder lambda followed by
   a body argument (probe gives only `CALLS`; builder object gives `WRITES`;
   async getObject builder object gives `READS`). Output: `WRITES media`,
   `READS media`. Edge cases: `Exporter` parameter stays no-link; `getObject`
   builder object stays `READS`; unknown bucket gives no link; edit test. Proof
   sketch: extend the existing S3 fixture with this positive form and the
   `Exporter` negative, run expected graph once and confirm the negative is
   unchanged.

5. **Zero-observed Lambda/Step Functions/Cognito have shared-rule coverage but
   no Java fixture (0 public, 0 fixtures).** Goal: lock the existing forms with
   one checked-in Java fixture: `LambdaClient.invoke` with `functionName`
   gives `SENDS_TO fn`; `SfnClient.startExecution` with `stateMachineArn` gives
   `SENDS_TO flow`; `CognitoIdentityProviderClient.adminGetUser` with
   `userPoolId` gives `READS pool`. Support: `support/cloud/aws/lambda/`,
   `support/cloud/aws/stepfunctions/`, `support/cloud/aws/cognito/` and
   `rules/calls/aws.json`; no new operation rule is needed for these probe
   forms. Input: the three inline builder calls above. Output: the three links
   listed. Edge cases: unknown or parameterised function/state-machine/pool
   names give no link; a local class's same-named methods give no link;
   existing cloud-table examples stay byte-identical. Proof sketch: add one
   fixture or existing example extension with the three calls and one local
   lookalike, write expected once, then run the edit test. Because frequency is
   zero here, confirm on one real Java repository using Lambda/Step
   Functions/Cognito before opening further work.

6. **Other observed SDK v2 services (20 public calls; lower, outside the first
   five epic services).** First bounded slice: SNS `subscribe`,
   `confirmSubscription` and `unsubscribe` (6 calls) have no entries in
   `rules/calls/aws.json` but can reuse the existing topic kind from
   `topicArn`; support `support/cloud/aws/sns/`, input
   `sns.subscribe(s -> s.topicArn("arn:aws:sns:us-east-1:1:quarkus")...)` and
   lookalike non-SNS call, output a link to topic `quarkus`, proof sketch:
   fixture expected graph plus edit test. KMS `encrypt`/`decrypt` (4), SSM
   `getParameter`/`getParametersByPath`/`putParameter` (6) and SES `sendEmail`
   (2) have no operation entries and need a target-kind decision first: current
   `kind_of_service` has no key/parameter/email resource mapping and SES has no
   `support/cloud/aws/ses/` folder. Bounded candidate for each after that
   decision: add the operations to `rules/calls/aws.json` plus the matching
   support folder/example, with proof sketch using literal `keyId("alias/k")`,
   `name("/p")` or `source("a@b")` yielding one link to that literal or setting
   path, an unknown builder giving no link, and an edit test; rank only after a
   real repository outside the quickstarts confirms the form.

## Open

- Only one public Java AWS SDK v2 repository is available, so frequencies are
  from one corpus (23 main Java files), not a broad Java survey; no other
  available public repository imports `software.amazon.awssdk`.
- Lambda, Step Functions and Cognito have 0 observed calls in the sample; the
  empty frequency rows are sample limits and their probe links are synthetic.
- The three `java-sql-reads` links to `QuarkusFruits` in the quickstarts graph
  are not produced by an AWS SDK v2 call and are excluded from coverage.
- There is no Java-specific AWS SDK v2 support folder; all covered forms use
  `rules/calls/aws.json` and `src/systems/values/aws/`, while
  `support/jvm/aws-dynamodb-mapper/` covers only the SDK v1 mapper.
- The quickstarts use request helpers and `@ConfigProperty` values; no
  checked-in Java fixture currently exercises `LambdaClient`, `SfnClient` or
  `CognitoIdentityProviderClient`.
