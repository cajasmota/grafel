# Lessons learned

One entry for each optimization or surprise, newest first: what was seen, why, what follows from it. What only trips people up in Blood stands in docs/blood.md. Numbers are from the big repository (20,300 files) unless something else is said.

## Before a new language or framework
Read this first; every line comes from a mistake below or in the work before.
1. Take the forms from a real project, not from the manual, and put exactly these into **one** example.
2. Run it on the real project before it is called done, and read about 20 of the new nodes and links, not only their number.
3. Say in the example what must NOT be found too: a constant that looks like a function, a type that looks like a name.
4. Addresses, tables and queues get the normal form that exists already, so that they join with other languages.
5. The framework goes into a table under rules/. A new word for the tables is allowed only when it serves two of them.
6. A new language must be entered in the one list of languages, `langs()` and `place_of` in src/link/part.blood: C# was missing in one of two places, and the cross step called its file damaged.
7. One example that joins two languages is worth more than three of one language.
8. Afterwards: which rules does no example reach, which example is double, how many seconds were added.

## Entries
| Date | Seen | Why | What follows |
|---|---|---|---|
| 2026-12-26 | An answer round with 20 questions showed nothing about the new search | the old program was still in the folder; only index and rules were renewed | a measurement first proves which program it runs |
| 2026-12-26 | T211: following addresses 17.5 to 2.7 s | a small function gave a `view` of a large struct and was called 34 million times | written out where it is used; look at the number of calls before the algorithm |
| 2026-12-26 | T211: following addresses 269 to 96 MB | file models were all kept | keep a limited number, drop the one not used for longest |
| 2026-12-26 | T505: `AWS`, `CACHE_FILE` became functions, 140 in all; 26 after the correction, nearly all right | the rule looked at capital letters only | after a rule is widened, read a sample of what is NEW, not only the number |
| 2026-12-26 | T501: documented addresses joined to code 26 to 308 of 444 | a slash at the end | one normal form for every kind of address, made in one place |
| 2026-12-26 | T501 passed its proof and found nothing in a real project | the example was written as books show it | examples copy the forms of a real project |
| 2026-12-26 | T209, T133 passed their proofs and went back | the ticket did not say what must be gone, or asked for more than needed | say what must disappear; the simplest form that serves the goal |
| 2026-12-26 | A first index takes 22 s, once more than 60 s | files that the system does not hold in memory yet | say which case a time belongs to; measure twice |
