# One folder for each technology (owner, 2026-12-26)

Not built yet. Decided with the owner; it replaces rules/ and the flat examples/, and splits code that has grown too large.

## Why
- rules/cdk/aws.json has 1,264 lines, rules/python/library.json 313. One service, SQS, stands in four files: the CDK, the SDK, CloudFormation and queues.
- src/languages/python/link_nodes.blood has 2,841 lines: Django, SQLAlchemy, Flask and FastAPI came together there. Five other files are over 1,500.
- Most conflicts between agents were in such shared files.
- JSON came in with the proof of concept, which had no reader for YAML. Nobody decided it; the draft said strict YAML.

## Form
```
support/
  java/language/                    endings, names, imports, library calls
  java/web/spring-mvc/              rules.yaml, example/ (a small project, expected/)
  java/data/jpa/  java/messaging/spring-kafka/  java/build/gradle/
  python/web/flask/  python/data/sqlalchemy/
  shared/cloud/aws/sqs/             cdk.yaml, sdk.yaml, cloudformation.yaml, example/
  shared/cloud/aws/lambda/  .../dynamodb/  .../common/
  shared/messaging/kafka/
```
Language first, then the type (web, data, messaging, build, test, cloud), then the technology. What several languages use stands in shared/.

## Rules
1. A folder is found by reading the folders; there is no list to edit. Two of the same name stop the build, with both places.
2. Strict YAML: comments, no anchors or tags, each value is text unless the schema says otherwise; an unknown key or a missing field stops the build with file and line. No small languages inside of values (`register target=0:blueprint prefix=:url_prefix`): named fields.
3. A folder without an example does not load. Its example holds each of its rules (tools/examples.py --rules).
4. Size: a rules file at most 200 lines, a source file at most 800. The check of the branch fails above it; files that are larger today may not grow, and their limit goes down with each split.
5. No name of a framework, library or service in src/. The check looks for the names of the folders there.
6. The tables are put together once when grafel is built, so that many small files cost nothing at run time.
7. The list of what is supported is made from the folders.

## Examples
Today examples/ has 50 folders and 61 more in issues/, by number only, all beside each other.
1. An example of ONE technology goes into its folder: `support/python/web/flask/example/`, `support/shared/cloud/aws/sqs/example/`.
2. What belongs to no single technology stays in examples/, by subject:
```
examples/
  graph/        nodes and links in general, circles, unknown calls
  search/       the order of the results, exact names
  changes/      an edit gives what a new index gives, settings files
  values/       names followed through variables and wrappers
  together/     several languages or services in one project
```
3. The cases from old issues go to where they belong by subject, with a name that says what they show, `flask-factory-routes`; the number of the issue stands in a file `about.md` beside it, with one sentence what the example is for.
4. Before moving: `python3 tools/examples.py --cost` lists what an example shows that no other does. Two that show the same become one. Moving is the moment to have fewer.
5. `tools/examples.py python/web` runs one branch of the tree only, so that a small change needs seconds.

## Order
After the open framework tasks. Python as a trial, completely, with the split of link_nodes.blood by mechanism (tables, addresses, tasks); then AWS by service; then the others. After each step the graph of all examples and of the big repository is the same.
