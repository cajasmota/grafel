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
- `. tools/env.sh` first, in every shell. Then the short loop: edit, `$BLOOD check`, the proof. At most 8 builds for a task.
- Three attempts at the same compiler message: stop and report the message.
- Never edit `examples/*/expected/` to make a difference go away. When the task says that a result changes, write it with `tools/examples.py --write NAME` and read the difference.

## Code
- Short and plain. Before you write a helper, look for it with `grep -rn "fn NAME" src`. What two files need stands once: for the languages in src/languages/common.blood, for all in src/core. Only what is really the same: rules that differ between languages stay apart. Reuse what is there. No option, layer or setting that the task does not ask for.
- An error says what was expected, what came, and where.
- What is not known is said, never guessed: "not known" is a right answer of this program.
- Results are the same for the same input: sort what has no order.
- Comments say why, never what the code shows. At most two lines in a row, three at the top of a file. No history, no task names; longer explanations go into docs/, once. Simple English.
- A source file has at most 800 lines, a rules file 200. No language is named in shared code: it asks what the language gives. `python3 tools/limits.py` checks this; never run it with `--accept`.

## Tests
- One example for a feature: this input, this answer. A mistake that is repaired adds a line to an example that exists.
- No test of wording, comments, other tests, or of a helper that an example already reaches.
- Run only the proof and the tests of what you changed.

## Your last message
Three lines: what changed, the output of the proof, what is open.
