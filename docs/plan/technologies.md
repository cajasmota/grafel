# A new technology: from the wish to "done"

Decided with the owner, 2026-12-28. Read this before work on a framework, library, service or language begins.

## Where it goes
| What is asked | Epic | Milestone |
|---|---|---|
| A framework or library (Quarkus, Vue Router) | its own, or the one of its family when it is small (a Redux library: "React and its ecosystem") | the goal that needs it: a repository of the owner, else 6 (languages that are there) or 7 (new languages) |
| A cloud service | the family that is there ("AWS calls and services", "Terraform"); a new cloud gets its own | as above |
| A standard that several frameworks share (JAX-RS, JPA, OpenAPI) | the epic of the standard's family, not of the framework that brought it up | as above |
| A language | its own for the language itself; each of its frameworks another one | 7 |
| A gap in the language itself (a call, a type, an import) | "<Language>, the language" in milestone 1 | 1 |
| A repair or a speedup of a technology | the epic of this technology | |
| How values, requests or messages are followed, for no single technology | "The value follower", "HTTP: who asks whom", "Messages" in milestone 2 | 2 |
| A repository that brings several technologies | an epic for each of them | its own milestone |

Never an epic of the language for a framework: "how far is Quarkus" must have an answer of its own.

## Steps
Before Step 1 read `docs/plan/evaluation-lessons.md`: the gaps an evaluation found in a real repository (honest static-only answers, `show` omissions, tool scope, registration tables, manifests, literal callables and non-goals). Use its checklist for every new language or technology.

1. **Epic.** `work add` with `{"key": "W03", "level": "epic", "parent": "M6", "title": "Quarkus", "shared": <as in every other epic>, "about": "one line: what belongs here"}`. The shared text is the same in all epics, letter by letter: the prompt cache rests on it.
2. **Count its use** in a real repository: which parts, how often, in which forms of writing. No repository of the owner has it: take a public one. Rare parts wait.
   **Look into the released grafel too** (branch `main`: internal/engine/rules/, internal/custom/, internal/extractors/, docs/coverage/): it is a list of forms and test files that somebody already collected, and its issues say where it was wrong. Take over the list, not the patterns: a form becomes a task when a real project uses it and its result was checked against the source.
3. **Try what works already.** Index the repository and look: standards and general rules often cover half. Only the gaps become tasks.
4. **Folder.** `support/<language>/<family>/<technology>/` with about.yaml, rules.yaml and example/ (docs/plan/support-folders.md). What several languages share goes to `jvm/`, `data/` or `cloud/`.
5. **Tasks,** by the template of docs/plan/backlog.md: a table first, code only when no word of the table can say it.
6. **Test on the real repository** before each merge: read all links that are new and all that are gone; the other repositories stay as they are.
7. **Close the epic:** its test task (docs/plan/backlog.md, "The end of a milestone") and an entry in docs/plan/lessons.md.

## When it is done
- The parts that are really used are found in a real repository, and what is not found is listed with a number.
- Its example holds each form of writing that was seen, and the edge cases of the tickets.
- An edit gives the same graph as a fresh index.
- `work epics` says "done" as soon as no task is open. That is a count of tasks, not a proof: the three points above are the proof.

## What makes a ticket good here
Each line was paid for with a failed or repeated run.
- **Copy the forms of writing from real code** (names changed), do not make them up. A client that belongs to the class, a key that begins with a spread, a setting with an empty default: each was missing in a ticket, and the first version found nothing or far too much.
- **Many new links at once are a warning.** The same number of targets for every source means that something unknown was taken as "fits all".
- **An unknown part never fits everything.** What is not known gives no link.
- **Name all folders the change needs** before the task goes out: the table, the list of known keys (src/support/keys.blood and its test), written tables (.gitignore), the example.
- **Check the claim "it does not need X"** in the code before it stands in a ticket.
- **A test that passes is not enough when the code guesses.** Ask: which change would it miss?

## Example: Quarkus
Milestone 6 (or the milestone of a repository that uses it), epic "Quarkus". JAX-RS, JPA and MicroProfile are there and have their own epics; tested first. Expected gaps: Panache, scheduled jobs, its own messaging annotations. Folder: `support/jvm/quarkus/`.

## Next wave (owner, 2027-01-02)
It starts when the audit is done and the order of the folders is repaired (T1393 to T1395).

1. Java: Spring, Quarkus, Kafka, and all of Jakarta EE / Java EE.
2. React Native and Expo.
3. Terraform.
4. **Kotlin and Rust side by side**, as a test of how well the work on the other languages carries over. Kotlin has a close relative here (Java, the tables in `support/jvm/`); Rust has none.
5. Smaller ones: Hono, Koa, Symfony, Fiber, Knex, Sequelize, Drizzle.

Kotlin and Rust are compared with the same numbers:

| Number | Kotlin | Rust |
|---|---|---|
| Tasks and runs until the language itself is done | | |
| Agent hours | | |
| Share of runs that pass the first time | | |
| Wrong links found on real projects | | |
| Tables of `support/` used again without a change | | |
| Lessons of docs/plan/lessons.md that had to be learned again | | |

- The same steps for both: the language itself first, then two public projects of middle size, then one web framework and one database library.
- The first task of Kotlin makes one Spring rule serve Java and Kotlin. Copied rules are no result.
- What both need and the code does not offer is built once, in the shared part.
- For comparison, Java: at least 67 tasks, 118 runs and 23 agent hours with all its frameworks.

