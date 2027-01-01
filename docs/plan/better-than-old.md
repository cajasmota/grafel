# Better than the released grafel

The owner, 2026-12-31: the new grafel has to be better than the old one. Better means: answers that are right, less noise, less memory and time, and no useful ability lost without a decision.

The yardstick is `docs/coverage/registry.json` on `main`: 829 records with 150 abilities, each `full`, `partial` or `missing`. These are claims of the old program. A claim is tried on a real public project before it counts.

## How a technology is finished
1. `old.py NAME` (coordinator) lists what the old one claimed for it.
2. Each claimed ability gets one word in the check document of the technology: **better**, **same**, **missing** (with a ticket) or **left out** (with a reason from below).
3. Both programs index the same public project. Twenty answers chosen at random are compared with the source, not with each other.
4. A technology is done when nothing stands on **missing**, and no answer is worse than the old one.

## First sorting of the abilities
To be proven for each technology; this is where the work is, not what is reached.

| Group | Abilities of the old one | State |
|---|---|---|
| Structure | types, interfaces, enums, aliases, imports, call lines, cycles | there |
| Entry points | routes, endpoints, handlers, schedules, consumers, producers, topics | there; gaps in PHP (T1262 to T1265) |
| Data | tables read and written, models, queries, procedures | there; relations between models, foreign keys and migrations to be checked |
| Tests | which test reaches what | there |
| Settings | config and environment keys, defaults | there; Terraform to come (T1272) |
| Infrastructure | resources, event wiring, stacks | there for CDK, CloudFormation and partly Terraform (terraform.md) |
| Shapes | fields of request and response, DTOs, validation rules | missing or partial: check first, useful each day |
| Access | auth, middleware, guards, rate limits of an endpoint | partial: check first |
| Wiring | dependency injection: bindings, injection points, scopes | partial: check for each framework |
| Failures | which errors a function throws and who catches them, retries, transactions | partial (transactions) |
| Front end | components, props, navigation, data fetching, stores, server components | there for Angular, React, Vue; props and server components to be checked |
| Views | which handler renders which template | missing for server templates |
| Switches | feature flags | missing |
| Dependencies | manifests and lock files | partial (module dependencies) |
| Operations | logs, metrics, traces | not planned: exact text is the work of grep |
| Judgements | dead code, pure functions, taint, vulnerabilities, confidence | not planned: guesses, which the old one never had better than partial; a wrong answer is worse than none |

The last two groups, and the tools of the old one that belong to no technology, are candidates to be left out: [left-out.md](left-out.md). The owner decides later.

## Order
First the groups "check first" on the technologies that the owner uses, each with one public project; then the rest. No ability comes back only because the old one had it: a question of an agent must need it.
