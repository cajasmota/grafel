# Check on Celery tasks, chains/groups, brokers and beat schedules

Checked 2026-12-31. No public Celery-using repository is present in the local
corpora and this run used no network. The counted Celery sources are therefore the
two maintained fixtures: `support/python/messaging/celery/example/src` (9 Python
files) and `examples/python/celery-delay-calls` (2 Python files), 11 files in total.
The frequency column is the number of written occurrences in those fixtures. It is
not a real-repository frequency; real-project frequency is not known and is marked
`not measured` wherever a form is absent from the fixtures.

Current support folder: `support/python/messaging/celery/` (`about.yaml`,
`rules.yaml`, `example/`), generated into `rules/python/messaging-celery.json`.
Its `about.yaml` has `packages: [celery]` and `uses: []`. The one behaviour example
is `examples/python/celery-delay-calls/`.

## Commands used
```sh
FILES="support/python/messaging/celery/example/src/*/*.py examples/python/celery-delay-calls/*.py"
grep -nE '^\s*@(.*\.)?(shared_task|task)\b' $FILES | wc -l                   # 7 task decorators
grep -nE '\.(delay|apply_async|s|si)\(' $FILES | wc -l                        # 6 call sites
grep -nE '\.send_task\(' $FILES | wc -l                                       # 4 call sites
grep -nE '(\.beat_schedule|CELERY_BEAT_SCHEDULE)\s*=' $FILES | wc -l           # 2 schedule maps
grep -c '"schedule"' support/python/messaging/celery/example/src/shop/settings.py  # 4 entries
grep -c '"schedule"' support/python/messaging/celery/example/src/shop/celery.py    # 1 entry
grep -nE '\b(chain|group|chord)\(' $FILES | wc -l                             # 0
grep -nE 'broker_url|BROKER_URL|broker_transport|result_backend|task_queues|routing_key' $FILES | wc -l  # 0
grep -nE 'periodic_task|timedelta' $FILES | wc -l                            # 0
```
Form counts were also checked by a short Python walk over the same 11 files, with
one pattern per form; the per-form totals are in the tables below.

## Counts

### Celery tasks
| Form | Frequency | Current support | Result |
|---|---:|---|---|
| `@shared_task` (bare) | 2 | `support/python/messaging/celery/rules.yaml` (`celery-task`) | covered: `function -SUBSCRIBES_TO-> topic task <module>.<fn>` |
| `@app.task` (bare) | 1 | same | covered |
| `@app.task(name="literal")` | 1 | same | covered with the literal name |
| `@app.task(bind=True)` | 1 | same | covered using the module path and function name |
| `@app.task(name=<imported constant>)` | 1 | same | partial: imported external constant is unknown, so no topic or link is guessed |
| `@app.task(name=<unknown name>)` | 1 | same | correct: unknown name makes no topic |
| `.delay(...)` | 2 | `celery-task-call` | covered: caller `PUBLISHES_TO` the task topic |
| `.apply_async(args=...)` | 2 | `celery-task-call` | covered for the task topic; `args`, `kwargs`, `queue`, `countdown`, `link` and `chain` options are not read |
| `.s(...)` and `.si(...)` | 2 | `celery-task-call` | covered only as publishing to the task topic |
| `app.send_task("name")` and `app.send_task(name="name")` | 4 | `celery-send-task` | covered: positional and keyword name both resolve |
| direct call `send_mail(order_id)` | 1 | none | correct: not treated as a task publish |
| task definitions with a known task name | 7 sources | `celery-task` | 5 topic nodes / 5 `SUBSCRIBES_TO` links; 2 unknown names produce none |
| task publish call sites | 10 | `celery-task-call`, `celery-send-task` | 10 call sites resolve; graph deduplicates to 6 `PUBLISHES_TO` links by caller and topic |

### Chains and groups
| Form | Frequency | Current support | Result |
|---|---:|---|---|
| `.s(...)` signature as an argument | 1 | `support/python/messaging/celery/rules.yaml` (`celery-task-call`) | partial: the call publishes to the task topic, but the signature itself is not modelled |
| `.si(...)` immutable signature | 1 | same | partial: same as `.s` |
| `chain(a.s(), b.s())` | 0 (not measured) | none | missing: no task-to-task edge or chain node |
| `group(a.s(), b.s())` | 0 (not measured) | none | missing: no group membership |
| `chord(header, callback)` | 0 (not measured) | none | missing: no chord header or callback link |
| `.apply_async(link=[...], chain=[...])` canvas options | 0 (not measured) | none | missing: options are ignored |

### Brokers
| Form | Frequency | Current support | Result |
|---|---:|---|---|
| `Celery("app")` constructor | 1 | none | only `file -CALLS-> outside ext:celery.Celery.Celery`; no broker or app node |
| `broker_url` / `CELERY_BROKER_URL` / `app.conf.broker_url` | 0 (not measured) | none | missing: no broker setting is read |
| `broker_transport`, `result_backend`, `task_queues`, `routing_key` | 0 (not measured) | none | missing: no queue, exchange or routing fact |
| Celery `about.yaml` `uses` link to a broker client | 0 | `support/python/messaging/celery/about.yaml` (`uses: []`) | missing: no relation to `support/python/messaging/pika` or another broker client |
| `kombu` connection / producer / consumer | 0 (not measured) | none | missing: no support folder and no rule |

### Beat schedules
| Form | Frequency | Current support | Result |
|---|---:|---|---|
| `celery.py` `app.conf.beat_schedule = {...}` entry | 1 | `support/python/messaging/celery/rules.yaml` (`celery-beat`) | covered: schedule `every 60.0 s -TRIGGERS-> charge` |
| `settings.py` `CELERY_BEAT_SCHEDULE = {...}` entry | 4 | `celery-beat` | covered: four entries become four schedules and four `TRIGGERS` links |
| numeric interval | 2 | `celery-beat` | covered as `every <number> s` |
| `crontab(hour=2)` | 1 | `celery-beat` | covered as schedule name `crontab(hour=2)`, not parsed into cron fields |
| expression schedule `1+2` | 1 | `celery-beat` | covered by keeping written text `1+2` |
| signed interval `-5` | 1 | `celery-beat` | covered by written text `every -5 s` |
| `timedelta(seconds=30)` | 0 (not measured) | none | missing: would stay opaque text, not `every 30 s` |
| `@periodic_task(run_every=...)` | 0 (not measured) | none | missing: no schedule or trigger |

## Ranked gaps
Ranking uses fixture coverage first and blast radius second. Real-repository
frequency was not measured, so a later real-project run may reorder these rows.

| Rank | Area | Missing or partial form | Frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---|---:|---|---|---|
| 1 | Chains/groups | `chain`, `group`, `chord` composition and canvas options | 2 partial signature calls; 0 composition in fixtures; real use not measured | `support/python/messaging/celery/` | Emit task-to-task edges for literal `chain(a.s(), b.s())`, `group(...)` and `chord(header, callback)`; keep `.s`/`.si` publishing as it is | Add one literal chain, one group and one chord to `support/python/messaging/celery/example/`. Before: only caller `PUBLISHES_TO` each task topic; no task-to-task edges. After: `a -TRIGGERS-> b` for a chain, one link from the caller to each group member, and header tasks plus callback linked; unresolved member names produce no edge |
| 2 | Brokers | broker URL and broker-client settings | 1 constructor; 0 broker settings in fixtures; real use not measured | `support/python/messaging/celery/` (`about.yaml`, `rules.yaml`) | Read literal `broker_url`, `CELERY_BROKER_URL`, `broker` keyword and `app.conf.broker_url`; record one shared broker fact by scheme (`redis`, `amqp`, `memory`, ...) with credentials omitted, and leave unknown values unresolved | Add a literal `Celery("shop", broker="redis://user:secret@host:6379/0")` and an env-driven `CELERY_BROKER_URL = os.environ[...]` to the support example. Before: no broker fact. After: the literal gives broker scheme `redis` without user, password or host in the graph; the env setting gives no guessed broker; a second app using the same scheme shares one broker key |
| 3 | Beat schedules | `timedelta` intervals and `@periodic_task` | 0 in fixtures; real use not measured | `support/python/messaging/celery/` | Normalize literal `timedelta(seconds=...)`/`timedelta(minutes=...)` to an `every ... s` schedule and support `@periodic_task(run_every=...)` on a task function | Add `timedelta(seconds=30)`, `timedelta(minutes=2)` and a `@periodic_task(run_every=crontab(minute=0))` task to the support example. Before: `timedelta` stays opaque text and `periodic_task` gives no schedule. After: schedules `every 30 s` and `every 120 s` trigger their named tasks; `periodic_task` gives one schedule and `TRIGGERS` link to its function; dynamic intervals give no schedule |
| 4 | Tasks | project-constant task names and `apply_async` routing options | 1 unresolved imported constant; 0 option calls in fixtures; real use not measured | `support/python/messaging/celery/` | Resolve `@app.task(name=CONST)` from a project constant like the beat config rule does, and record literal `queue=`/`routing_key=` options as facts on the publish link without guessing unknown values | Add `TASK_NAME = "orders.reminders"` in a project module and import it into `@app.task(name=TASK_NAME)`; also call `charge.apply_async(queue="billing", routing_key="charge")`. Before: no topic for the decorated function and no queue/routing fact. After: `topic task orders.reminders` with the function subscribed; the publish link keeps `queue=billing` and `routing_key=charge`; an unknown constant or variable option adds nothing |

### Bounded task detail
Each item is a 10-20 minute task with one support example and one proof command.
The support folder is `support/python/messaging/celery/` unless a new broker client
folder is named.

1. **Canvas composition (`chain`, `group`, `chord`).** Folders:
   `support/python/messaging/celery/rules.yaml`, its `example/`, and
   `src/languages/python/` only if a call rule cannot express the task-to-task
   edge. Input: `chain(send_mail.s(1), notify.s(2)).apply_async()` and
   `chord([a.s(), b.s()], done.s())`. Output: `send_mail -TRIGGERS-> notify`; for
   the chord, header members trigger `done` through the callback topic; for
   `group(a.s(), b.s())`, caller publishes to `a` and `b`. Edge cases: an unknown
   member gives no edge; `group` with one member gives one link; a signature held
   in a variable stays unresolved rather than guessed.
2. **Broker settings.** Folders: `support/python/messaging/celery/rules.yaml`,
   `support/python/messaging/celery/about.yaml` (set `uses` only when a broker
   client folder exists and matches the scheme), `support/python/messaging/celery/example/`.
   Input: `app = Celery("shop", broker="redis://...")` and
   `app.conf.broker_url = "amqp://..."`. Output: one broker key per scheme,
   never credentials. Edge cases: `broker_url` from a variable or environment
   gives nothing; two URLs with the same scheme share one key; `memory://` is a
   scheme, not a guess of a server.
3. **Beat `timedelta` and `@periodic_task`.** Folder:
   `support/python/messaging/celery/rules.yaml`, its `example/`. Input:
   `"slow": {"task": "orders.tasks.sync", "schedule": timedelta(minutes=2)}` and
   `@periodic_task(run_every=60)`. Output: `every 120 s -TRIGGERS-> sync` and
   `every 60 s -TRIGGERS-> <function>`. Edge cases: `timedelta(days=1)` keeps a
   known `every 86400 s`; non-literal `timedelta(seconds=x)` gives no schedule;
   `@periodic_task` without `run_every` gives no schedule.
4. **Task constant names and publish options.** Folders:
   `support/python/messaging/celery/rules.yaml`, its `example/`, and the Python
   config/constant resolver that the beat rule already uses. Input:
   `NAME = "orders.reminders"; @app.task(name=NAME) def remind(): ...` and
   `charge.apply_async(queue="billing", routing_key="charge")`. Output: topic
   `task orders.reminders` subscribed by `remind`; publish link facts `queue` and
   `routing_key`. Edge cases: an unknown name constant resolves to nothing;
   `queue=` a variable or a queue name from another file adds no fact; external
   `TASK_NAME` keeps the existing unresolved result.

## Open
- No Celery-using public repository was available in the local corpora, so all
  frequencies are fixture occurrences only. Real-repository counts and a second
  project comparison are not known.
- Broker support has no shared broker node kind; candidate 2 therefore stays at a
  broker-scheme fact until a real project shows which broker client link is needed.
- Instrumentation that is not part of these four areas (Django signals, Celery
  result backends, task retries, `acks_late`, worker startup) was not counted.
