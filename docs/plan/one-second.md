# From 3.4 s to 1 s after an edit (2026-12-27)

A question may wait 5 s at most after an edit; 1 s is the goal. Measured on a repository of 20,300 sources, a comment at the end of a Java file: 3.4 s. Targets are estimates.

| Part | Today | Target | How | Task |
|---|---|---|---|---|
| linking | 0.91 (C# 1.39, TypeScript 0.70) | 0.05 | small world | T780 |
| steps that are not concerned | 0.66 | 0.05 | one look decides | T769 |
| search | 0.38 | 0.05 | only the changed files | T777 |
| links between systems | 0.29 | 0 | kept when nothing about them changed | T778 |
| graph.db | 0.29 | 0.10 | plan only the changed files | open |
| list, stamps, records, locks | 0.61 | 0.20 | one look at each file | T779 |
| reading the file | 0.19 | 0.15 | append instead of rewriting 90 MB | open |
| following values, when concerned | 4.0 | when asked | on demand | T764, T770 |

## The rule
Nothing compares everything with everything. The first stage knows what changed (`files.changed`) and each later one starts from that. A stage that compares 20,300 rows to find one is a fault, also when it is fast.

## The small world
The linker is not changed. It gets the changed file and the files whose names it mentions, as a compiler reads only what is imported. Experiment, links of a file compared with those of a whole run:

| | same | files, middle | time |
|---|---|---|---|
| Java | 24 of 25 | 8 of 7,708 | |
| TypeScript | 24 of 25 | 96 of 4,354 | |
| Python | 23 of 25 | 2 of 276 | |
| C# | 37 of 40 | 5 of 3,101 | 0.04 s |
| Go | 20 of 25 | 1,206 of 4,357 | |

(No time where the experiment itself added a fixed second.)

**It proves itself.** The links of the file before the edit are known. The linker first links the old version in the small world; only when that gives exactly the known links is the new version linked there. Otherwise the whole language is linked. So no list of special cases has to be complete.

**It stays inside of linking.** When a file has the same functions, types and signatures as before, all node numbers stay; its part of lean.facts is replaced, and every later stage works as before. A change that is visible from outside links the whole language for now; next: the files that mention the changed names, found by a small filter of the names each file mentions.

## Where the ideas come from
- Rete and PHREAK (Drools): from the change to those concerned; work put off until it is needed.
- Compilers: separate compilation, and stopping early when the interface is the same.
- Databases: keeping a view up to date from the difference; log-structured storage, where a change is appended and merged later.
- Spreadsheets: a cell that is out of date is marked and calculated when it is looked at.

## Also measured
- Starting a process takes 4 ms: the stages stay processes.
- A virus scanner reads along. The same whole index took 24 s and 136 s on one day. So we also count processor time and the megabytes an edit writes (today about 90 for a Java file, and graph.db).
