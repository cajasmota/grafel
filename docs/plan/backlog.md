# The backlog: how the rewrite is planned and built

Agreed on 2026-12-26. It holds for Go and for Blood.

## Why
About 1,000 pieces of work, done by cheap agents, over months. Markdown lists do not stop two agents from taking the same piece, do not say what is ready, and believe "done". So: one database, one tool that hands out work and takes it back, and proof instead of claims.

## Goals that hold in every milestone
- **Usable every day, light on the machine.** At the end of each milestone the program is something the owner can use, and it leaves the computer free: a quarter of the cores (1 to 3), low priority, no background service, memory of its largest step and not of the sum.
- Answers that are right, or say what is not known.
- Few tests that find much (below).

## Ways considered
| | For | Against |
|---|---|---|
| **SQLite, a command, a small MCP** (chosen by the owner) | one agent for each ticket, incomplete tickets refused, questions about the state, private notes possible | a small tool to build |
| GitHub issues | nothing to build | public; slow with many agents; no proof |
| Markdown | exists | collisions; no order at 1,000 pieces |

## Parts
- **Database:** `~/.grafel-dev/backlog.db` on the owner's main Mac, outside of every code folder. A text copy (one file for each epic) goes into the branch at each merge, checked for private data first. No other machine opens the file.
- **`work`, a command:** `add`, `split`, `ready`, `next`, `show`, `run`, `check`, `finish`, `give-back`, `status`, `measure`, `export`. One Python file, nothing to install. The MCP offers the same with at most six tools; it holds no logic of its own.
- **Levels:** milestone, epic, story, task. An agent takes tasks only. A story is something a user can see; an epic shares one set of rules.

## The life of a task
`idea` → `ready` → `taken` → `review` → `done`; also `blocked` and `dropped`.
- **To `ready` only with all fields filled;** the tool refuses it otherwise.
- **Taken for a limited time.** The runner renews it while the agent is alive. When the agent ends without a result, dies or passes its limit, the task is `ready` again, with a note of what happened. Its unfinished change is kept as a patch, the worktree is removed.
- **Two failures:** back to the coordinator, who splits it, corrects it or gives it to a stronger model. No third try of the same.

## How use of the backlog is enforced
Not by asking agents to. They cannot go around it:
1. The runner takes the task, makes the worktree from `rewrite`, writes the prompt and starts the agent. The agent never picks, claims or closes anything.
2. The tool runs the proof command itself, in the worktree. It must fail before the change and pass after it.
3. It refuses a change outside of the named files, in another worktree, or with private data.
4. Only `work finish` merges, one at a time: `rewrite` into the worktree, check, merge, remove worktree, branch and agent session. Each merge names its task; a commit in `rewrite` without a task is reported by `work status` and stops the next merge.

## Template of a task
| Field | Rule |
|---|---|
| Goal | one sentence: what is possible afterwards |
| Why | one sentence |
| Epic | its key; `work add` refuses a task without one |
| Change | files or folders, at most 6; new ones named |
| Leave alone | what is near and not part of it |
| Example | this input, this output; real text, no description |
| Edge cases | at most 5, each with its answer. An open question means: not ready |
| Proof | one command, under a minute |
| Test | the example it adds or extends; "none" with a reason |
| Limits | minutes: three times what such a task took so far (see Sizes) |
| Depends on | other tasks |
| Model | DeepSeek; other with a reason |

### Sizes
From the first 104 runs (2026-12-26). Looked at again at the end of each milestone, with `work status`.

| | DeepSeek | Haiku |
|---|---|---|
| A run that passed | 9.6 minutes on average, 28 at most | 3.1 minutes on average, 5 at most |
| Runs for a finished task | 1.5 | 1.0 |
| Runs that failed, without wrong tickets | 27 of 89 | 5 of 11 |

- **Aim at 10 minutes.** What looks like more than 20 is split before it goes out, along files, so that the parts can run at the same time.
- **Haiku gets** what is one table, one example, one document or one small function, with the form settled in the ticket. Of the first 11 runs that worked in 6.
- **A task owns its files.** Two tasks that change the same file wait for each other; a new framework gets its own table and its own example.
- **The coordinator tries the proof before the ticket goes out:** it must fail now, for the right reason. Four runs were lost to wrong tickets.
- **The proof says what must be gone,** not only what must be there: twice old code was moved and not removed, and the proof passed.
- **At least as many tasks are ready as can run at the same time,** and that from different parts of the program.

All epics hold the same shared text (rules, words, where to look), and one line of their own, `about`, which goes into the ticket. A bug has in addition: what came, what should come. A **measuring** task has: commit, machine, repositories, the table to fill.

## Prompts and the cache
docs/plan/prompt-cache.md has the numbers. The order is always: project rules, map of the code, epic, task. The first three are the same for all tasks and are read once by a warmed-up session for each model and machine; every task is a branch of it and names its folder. The runner records how much of the first step came from the cache, and makes a new warmed-up session when it is little. On the second Mac about half was not from the cache, reason unknown. After a task its branch is deleted from opencode; tested on both Macs. The warmed-up session goes when its epic ends.

## Who does the work
| | For |
|---|---|
| DeepSeek (`deepseek-v4.1-flash`, by opencode) | tasks; may see private code, and gets it only where a check needs it, a few lines |
| Haiku | the same tasks, when DeepSeek's limit is reached |
| DeepSeek, as a reviewer | every finished task, with a fixed brief: damage, goal, wrong answers, speed on large repositories, size, tests. It costs 3 to 5 cents and found as much as Sonnet on the same two tasks, partly other things |
| Haiku, as a reviewer | small changes |
| Sonnet | after two failures, or open design |
| The coordinator | splitting, review, merging, measuring, the big repositories |

The owner's port of Doom to Blood (December 2026, 172 commits in two days) worked in this way with the same DeepSeek model: one task for each session, files owned by the task, 10 to 15 minutes, stop and report after 20, commits by the coordinator only, real output of the proof in the report. We take these rules. Most of the original C code there was turned into Blood by a translator; agents wrote the translator, the runtime, platform, sound and tests. If Blood is chosen, its study of the language's behaviour goes into the shared rules.

The tool records model, minutes, tokens, tries and result of every task. After 30 tasks we look which model is worth it, by numbers.

**Machines.** Tasks run on the second Mac (M5 Pro, 18 cores, 64 GB) over SSH, so the owner's Mac stays free. Code goes there and back by git. About 70% of the tasks go there, 30% to Haiku on the main Mac. 12 at a time there since 2026-12-26 (6 used a tenth of its processors and memory), 2 here, where the owner works. Next limit: the price allowance, 20% of a month in 5 hours. Blood is installed there (0.0.20 and 0.0.21; the POC uses 0.0.23, which can stand beside them); Go is not. Measurements always run on the main Mac, alone, to stay comparable; the private repositories stay there.

## Branch
`rewrite` on GitHub, from `main`, its first commit removes the old code; `main` keeps it and stays the released version. Private data is checked before each push. Tests on Linux, macOS and Windows run on pushes of the coordinator, not of every task.

## Tests
- One example for each feature: these files in, these answers out. A bug adds lines to an example that exists.
- No tests of wording, comments, other tests, or of a helper that an example already reaches.
- An agent runs its proof and the tests of the part it changed. The complete run happens once, before a merge.
- The complete run has a budget: 60 seconds on the main Mac. Who passes it removes or merges tests in the same change.
- Every test belongs to a task. At the end of a milestone the slow and the double ones go.
- Accuracy is measured on real repositories against compilers and checked answers, not by thousands of small tests.

## Milestones, epics, tasks
- A **milestone** is a goal the owner can use (a repository that is covered, a new language, the dashboard). It ends with the measuring and optimization task.
- An **epic** is one technology or family (Spring, NestJS, Terraform), or one lasting concern of the program (edits, search, the value follower). A technology is done when it works on a real repository, not only on its example. A new technology starts with its epic: docs/plan/technologies.md says where it goes, the steps, and when it is done.
- A **task** names its epic; `work add` refuses it without one. A repair or a speedup of a technology belongs to the epic of this technology.
- `work epics` shows how far each is; `work epics U04` shows what is open there. All epics hold the same shared text, so that the prompt prefix is the same for every task.

## Milestones
Only the next one is split into tasks. The others are a list of epics.

| | Result | Main epics |
|---|---|---|
| **0 Prepare** | work can start | this tool; rules and map; the 20 questions; choice of the language |
| **1 Solid core** | the POC, built cleanly | reading and linking for Java, TypeScript, Python, Go; the database; edits; questions by command and MCP; the known mistakes (tsconfig imports, calls at the top of a file, file endings in capitals) |
| **2 Connections** | "what happens when" from the button to the table | values through functions and files, wrappers, routes made by calls, frontend to backend, queues |
| **3 Replaces grafel for the owner** | installed and used | setup by prompt, groups of repositories, worktrees, `check`, Linux and Windows |
| **4 The monorepo** | its 142 open entries | by area: C#, CloudFormation, SQL, Angular, the rest |
| **5 The second control** | the second control: did we build too narrowly? | what its old and new backend, web and mobile use and the monorepo does not; Android; the known answers |
| **6 Same languages, wider** | 350 entries of the inventory | chosen by use |
| **7 Other languages** | 308 entries, those of the owner's other repositories first | |
| **8 Dashboard** | | |

5 to 8 are rough on purpose. Each is planned when the one before it ends.

## The end of a milestone
0. **Every milestone has optimization tasks,** made from what its measures show: the slowest and the largest steps first. The proof is `tools/measure/step.py STEP`: the same results, and less time or memory than before. No number is set as a target. When nothing better is found, that is the result, and it is written down.
0. **Every epic, language and framework ends with a test task,** before the next one of its kind starts: which rules does no example reach, which examples say the same twice, what is slow; tests are merged or removed, forms from a real project are added, and docs/plan/lessons.md gets what the next one must do differently. The complete check may not get slower by it.
0. **After every epic and milestone docs/plan/libraries.md is looked at again:** which part has become free of grafel, which one no longer is, what is new.
0. **Linux and Windows are tested by the coordinator** on a larger machine of the owner, in one folder that can be deleted: Linux after a group of merges and at the end of each milestone, Windows as soon as the program links there. Always at the lowest priority and on a part of its processors.
1. **Its last story is always measuring;** without it a milestone cannot be closed. The measures of docs/27-baseline.md (first index, memory at its peak and over time, edits, questions, accuracy, the 20 questions), and of the work itself: size of the code, time of build and tests, number of tests, tokens for each task, share of failed tasks.
2. They go into the backlog's table `measure` (commit, machine, repository, value), so growth can be seen over all milestones, next to today's grafel.
3. What got worse gets a reason or a task.
4. Old tests, dead code, branches and worktrees are removed.
5. If the language is Blood: a new version is tried in a copy; it is taken when all examples and the big repositories give the same result.
6. **Each optimization and each surprise gets an entry in docs/plan/lessons.md:** what was seen, why, what it brought, what follows from it.
7. The next milestone is planned with what was learned. The owner says go.
