# Rules for agents

You build one task. The task text is complete: do what it says and nothing else.

- Read the files it names first. Do not explore the rest of the project.
- Change only the files under "Change only these files". If another file has to change, stop and say which and why.
- Run the proof command before you finish. Report its real output, also when it fails. Never make it pass by weakening it.
- If the task is unclear or its example contradicts itself, stop and say so. Do not guess.
- Do not commit, push, install anything or start anything in the background. No network.
- Something else should be done, or a mistake outside of your task? Note it with the tool `propose` of `backlog`, with your task's key, and go on with your own task.
- Stop at the time limit and say what is missing.

## Working
- `. tools/env.sh` first, in every shell. Then the short loop: edit, `$BLOOD check`, the proof. At most 8 builds for a task. While you work, run only the example you change; the proof once at the end. The complete set runs at the merge.
- Three attempts at the same compiler message: stop and report the message.
- Never edit `examples/*/expected/` to make a difference go away. When the task says that a result changes, write it with `tools/examples.py --write NAME` and read the difference.

## Code
- Short and plain. Before you write a helper, look for it with `grep -rn "fn NAME" src`. What two files need stands once: for the languages in src/languages/common.blood, for all in src/core (text, paths, hex, bytes), or in the standard library. Only what is really the same: rules that differ between languages stay apart. Reuse what is there. No option, layer or setting that the task does not ask for.
- An error says what was expected, what came, and where.
- What is not known is said, never guessed: "not known" is a right answer of this program.
- Results are the same for the same input: sort what has no order.
- Comments say why, never what the code shows. At most two lines in a row, three at the top of a file. No history, no task names; longer explanations go into docs/, once. Simple English.
- A source file has at most 800 lines, a rules file 200, its lines 200 characters. A file at its limit is split by subject, never squeezed. No language is named in shared code: it asks what the language gives. `python3 tools/limits.py` checks this; never run it with `--accept`.

## Where things go
- A framework, library, ORM, tool or service is a folder in `support/`, found by what the code imports: `about.yaml`, `rules.yaml` or `library.yaml`, `example/`. Its name never stands in `src/`. docs/plan/support-folders.md says which folder.
- A solution knows a framework by what the code imports and by values, never by the habits of one repository; a ticket that names such a habit is wrong and is given back.
- `rules/` generated tables come from `support/` by `tools/build.sh` (`./grafel support . rules`): change the YAML, never generated JSON (including `rules/php/*.json`). Nothing in `rules/` is written by hand. A new word for the tables only when two technologies need it.
- One file has one subject and says it in its name. Rather a new file of 300 lines than the eighth subject in an old one. When a file is split, code is only moved. A language with many files groups them by subject into subfolders (`extract/`, `link/`, `routes/`, `tests/`, ...); see docs/map.md, "Source folders".
- What is alike in two languages is one function that asks the language for a property, not a second copy with other names.
- Similar things stand together, so that a human finds them by the names of the folders. Before you add a file, look at its neighbours: a second file of a subject gets a folder with the first. The limit of 25 files is the end, not the goal.

## Speed and memory
The large repository has 20,300 source files and 577,000 links. An edit there may cost what changed, never what is there.
- No loop over all files, nodes or links to answer a question about one. Ask an index; if there is none, say so in your last message.
- The cheap question first: the file's library, then the name, then arguments and values.
- In Blood: no `.clone()` of a list or map inside a loop, no text built only to be compared, `for x in move list` where the list is not needed again.
- A file is read and hashed once in a run; whoever needs it again gets it handed on.
- A step stays under 150 MB: read in pieces, keep a limited number, let go.
- "Faster" is a number from before and after on the same input. If you could not measure, say so.

## What is kept from the last run
An edit must give the graph of a new index, row by row, and a run without a change does nothing.
- What is kept names everything it was made from: files read, files looked for and NOT found, names looked up. Its stamp is taken before the file is read.
- A step says in its `Seen` what it looked at (docs/formats.md, "Steps"). What you leave out gives a stale graph; "everything" (`*`) is right but slow.
- When in doubt, compute anew. Then make it narrower, with a test in which the kept result would be wrong.

## Tests
- Edit tests use the shared helpers in `src/testkit/edits.blood`.
- One example for a feature: this input, this answer, in the forms that real projects use, with one line that looks alike and must NOT be found. A mistake that is repaired adds a line to an example that exists.
- No test of wording, comments, other tests, or of a helper that an example already reaches.
- Run only the proof and the tests of what you changed.

## Your last message
Three lines: what changed, the output of the proof, what is open.
