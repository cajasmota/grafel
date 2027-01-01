# Go: SQL in a constant of another package of the module

A query whose text is a constant (or a `var` that no `init` assigns) of another package of the module READS and WRITES its tables.
Cases: the plain import, an alias `q "alerts/lib/queries"`, a constant that is assigned in `init`, a field of a value (not a package: no link),
a standard package with the same last name as a project package (`text/template` and `alerts/lib/template`), and a package in a nested folder.
