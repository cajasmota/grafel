# Lessons learned

One entry for each optimization or surprise, newest first: what was seen, why, what follows from it. What only trips people up in Blood stands in docs/blood.md. Numbers are from the big repository (20,300 files) unless something else is said.

## Before a new language or framework
Read this first; every line comes from a mistake below or in the work before.
1. Take the forms from a real project, not from the manual, and put exactly these into **one** example.
2. Run it on the real project before it is called done, and read about 20 of the new nodes and links, not only their number.
3. Say in the example what must NOT be found too: a constant that looks like a function, a type that looks like a name.
4. Addresses, tables and queues get the normal form that exists already, so that they join with other languages.
5. The framework goes into a folder under support/. A new word for the tables is allowed only when it serves two of them.
6. A new language must be entered in the one list of languages, `langs()` and `place_of` in src/link/lean/part.blood: C# was missing in one of two places, and the cross step called its file damaged.
7. One example that joins two languages is worth more than three of one language.
8. Afterwards: which rules does no example reach, which example is double, how many seconds were added.

## Entries
| Date | Seen | Why | What follows |
|---|---|---|---|
| 2026-12-31 | T1015 measurement at 297111dbf: fresh 89/53/43 s, edits 1.9–11.6 s; `resolve csharp` 14.66 s, `facts typescript` 14.32 s, `facts java` 13.96 s, `resolve java` 6.29 s fresh and 1.7–1.9 s per edit; `needs` peaked at 153 MB, over 150 MB | the benchmark was rerun after the restart on a copy with 20,654 code files; cold disk inflates the first fresh run; a single-step proof misses another step over the memory limit | opened T1138–T1142; run the measurement before closing the milestone and keep any step over 150 MB first |
| 2026-12-28 | Edited examples: each small example started 59 git processes (48 by grafel), and the first index of a small repository ran four of them just to store git fingerprints; 15 examples took 21.6 to 37.0 s with 28.4 to 35.5 s of system time before and 14.8 to 16.1 s with 19.8 to 25.5 s after | every first index asked git for `ls-files --format`, `ls-files -v`, `check-attr` and `diff-files`; when a repository has fewer than `MOVED_FROM` (50) sources, a later run cannot ask git at all, so those fingerprints are never used; each git call costs about 9 ms of CPU (5 user, 4 sys) and 48 calls per example were 0.4 s of its 1.5 s; `sync_path` was only about 5%, a process per stage 5 to 10%, and the first commit less than 1% | a first index asks git for the fingerprints only when the repository has at least `MOVED_FROM` sources; a fresh index of `examples/ts-next` fell from 0.220 to 0.172 s CPU (0.133 to 0.112 user, 0.087 to 0.061 sys) and 0.34 to 0.23 s wall |
| 2026-12-27 | T822: a kept result was never used, and it would have been stale when an included file changed | 15 files that a change log names do not exist; "a file that cannot be read" kept nothing; included files were not in the key | keep with everything that was read or looked for, also what is missing; after the merge, look whether it is USED |
| 2026-12-27 | T784: 400 lines for renames in a small world, 0 of 5 renames used them | nobody had counted how many files mention a usual name | count how often a case occurs before it is built |
| 2026-12-27 | T803: small repositories twice as slow (0.24 to 0.54 s) | measured on the large one only | measure a small and the large repository before a merge |
| 2026-12-27 | T810: the second edit of a file ran everything, 4 s | tests took each edit back; people do not | a test edits the same file several times in a row (tools: thrice) |
| 2026-12-27 | 20 more steps would have cost 2 s for each edit; now 0.03 to 0.08 s | every step had a process and a list of all files of its own | a step names only what it read; one look judges all (T823, T824); tools/idle.py measures it |
| 2026-12-27 | T825: a new step ran at every edit and nobody would have seen it | it had to be entered in four places | one place, and an unknown name is an error (T830) |
| 2026-12-27 | the merge raised the limits by itself for weeks | `--accept` in the script | a guard never changes what it guards |
| 2026-12-27 | a run after an edit thought it always had work (found in the review of T828) | a mark for later work counted as a change | measure the run without a change too |
| 2026-12-26 | T506: 1,046 requests of frontends that nobody had seen, first at 305 s, then 3.9 s | the type of a field was looked up by its name in the file, not in its class | what is known about a name belongs to its scope; one agent for changes of the same files, not four |
| 2026-12-26 | 177 places in 30 shared files name a language, 37 files are over 800 lines | nobody counted | docs/plan/support-folders.md; the check counts from now on |
| 2026-12-26 | a change of package.json or application.yml went unseen, three times | each linker read files on its own | rules/inputs.json names every file that a step reads |
| 2026-12-26 | T146: an edited index lost the handler of a mounted route, the fresh one had it | a unit of `cross` renamed and removed nodes of graph.db, which the edit and a kept unit do not see | a change of rows that needs the whole run is applied where graph.db is written, from a file; test every such change with `--edit` |
| 2026-12-26 | a run ended without a word, a review had no steps | the provider serves 20 requests at a time for one account; tasks, reviews, research and libraries together were more | 9 tasks here, 4 for the libraries, the rest for reviews and research; a cut-off session goes on after a pause |
| 2026-12-26 | T146 took 14.8 instead of 6.1 s on the big repository, the agent had called it repaired | the value of every called function was worked out before its name was compared | ask the cheap questions first: the library of the file, then the name, then the value |
| 2026-12-26 | our own SQLite wrapper was published before anybody had compared it with the one that Blood ships | nobody looked into the list of the packages | before a library is planned: does Blood have it already |
| 2026-12-26 | T506: following values 305 s instead of 6; 5.5 after | a field whose value asks for the field again was followed to depth 30, every branch; a model was built only to ask whether a file exports; a module name was joined to "." and "/" for every import | a follower cuts a circle where it closes; ask the index before a model is built; no new text in a test that runs per import |
| 2026-12-26 | four comparisons with agents said "no better than plain search", an hour each | `search` named 17% of the files that hold the answer; nobody had measured it | measure what is found first (seconds), then what agents make of it; try an order in a model before the ticket |
| 2026-12-26 | T146 found 24 addresses and made 313 nodes without a name | a new kind of node for all, needed by a few | a new node only where a link needs it; count the nodes by kind before the merge |
| 2026-12-26 | T506 came back three times | six forms and four libraries in one ticket | wrong links first, further forms in a task of their own |
| 2026-12-26 | T209 ended in endless recursion on the big repository, with 104 examples as expected | `items = append(items, x)`: the value of a name holds the name | whoever follows a name to its value keeps what was visited; a mere limit of the depth makes it explode instead |
| 2026-12-26 | T342: an agent cut words into pieces so that a search for "windows" found nothing | the proof counted words that had been there before | a proof compares with the branch; the ticket says: a wrong proof is reported, not pleased |
| 2026-12-26 | T503 with the reviewer's correction lost 12 known calls | the type went away with the value | read what is GONE on the big repository before the merge, for every change of a language |
| 2026-12-26 | T209: all 33 new links of one kind were wrong, although all examples passed and three reviews had been made | any text in an annotation counted as the queue; a method of the project had the name of a library call | after a change of links, read ALL new ones of a kind when they are few, else a sample from each kind |
| 2026-12-26 | T334: requirements that were not met stood in the table as "not offered" | the proof looked only for the word "no" | a proof lists the words that are allowed, not the one that is forbidden |
| 2026-12-26 | T321 was merged without the reviewer's correction | the patch did not fit and the script went on | every step of a merge stops when it fails (merge.sh) |
| 2026-12-26 | grafel ran on Linux x86-64 without a change, on Windows after about 270 lines, on Intel Macs after changes to the build scripts | paths, processes and the loading of libraries stand in few places | keep it so: what differs between systems belongs into src/core or src/c |
| 2026-12-26 | The proof of an optimization passed without a change (T154) | 3% is less than what other agents on the same machine move | a gain counts from 10%; the coordinator confirms it on the big repository |
| 2026-12-26 | Two reviewers of the same change found different faults (T323) | one tried forms of names, the other Java annotations | for risky changes two reviews; the brief names what to try |
| 2026-12-26 | T151: linking C# about 4 times as fast (400 copies of the examples: 3.96 to 1.07 s) | whole lists of fields, types and imports were copied for every look into them | in Blood look first for `.clone()` of a list inside of a loop |
| 2026-12-26 | A script merged nothing and said that all was well (T144) | `git apply` drops the whole change when one file is missing | a script checks that something arrived |
| 2026-12-26 | T133 would have deleted everything in the index folder when the program changed | "remove all except five names" | code that removes names what is OURS, never what is to be spared |
| 2026-12-26 | T209: following values 2 to 90 s on the big repository, all examples quick | for each value all files of the repository were walked | no loop over all files inside of a question for one value; a proof on examples does not see it, the big repository does |
| 2026-12-26 | T145, T331, T151 failed because of their tickets | a file that was needed was not in the list | before a ticket goes out: which files does the goal touch, also outside of src |
| 2026-12-26 | Round 3 of the 20 questions: 70% of the main facts, plain search 68%; no difference in accuracy, 13% less time | agents get places from grafel and then read files as before; what they miss are conditions inside of functions | a question that gives the code itself (T323), and answers that never end a script (T324) |
| 2026-12-26 | An answer round with 20 questions showed nothing about the new search | the old program was still in the folder; only index and rules were renewed | a measurement first proves which program it runs |
| 2026-12-26 | T211: following addresses 17.5 to 2.7 s | a small function gave a `view` of a large struct and was called 34 million times | written out where it is used; look at the number of calls before the algorithm |
| 2026-12-26 | T211: following addresses 269 to 96 MB | file models were all kept | keep a limited number, drop the one not used for longest |
| 2026-12-26 | T505: `AWS`, `CACHE_FILE` became functions, 140 in all; 26 after the correction, nearly all right | the rule looked at capital letters only | after a rule is widened, read a sample of what is NEW, not only the number |
| 2026-12-26 | T501: documented addresses joined to code 26 to 308 of 444 | a slash at the end | one normal form for every kind of address, made in one place |
| 2026-12-26 | T501 passed its proof and found nothing in a real project | the example was written as books show it | examples copy the forms of a real project |
| 2026-12-26 | T209, T133 passed their proofs and went back | the ticket did not say what must be gone, or asked for more than needed | say what must disappear; the simplest form that serves the goal |
| 2026-12-26 | A first index takes 22 s, once more than 60 s | files that the system does not hold in memory yet | say which case a time belongs to; measure twice |
