# Which model points to which

Why: a change of a model touches the models that point to it. Two public Django projects have 290 such relations, three Laravel projects 563, and none is in the graph (`check-old-t1282.md`, `check-old-t1283.md`).

## In the graph
Link `REFERENCES` (25) from the model type that declares the relation to the model type it names, at the line of the declaration. The rule of the link says what it is: to one, to many, many to many. No new node, no fact for each field: the line leads to the field and its options.

- The target is a class of the project: by import, by the text form of the framework (`'dcim.Rack'`, `'self'`, `Profile::class`), never by a similar name.
- A target in a setting (`settings.AUTH_USER_MODEL`) is followed to its literal value.
- A polymorphic relation names no class: no link, counted as open.
- The reverse side is not written a second time when both models declare it: each declaration is one link, in its own direction.

## In the answer
`show` of a model: `refers to Profile (to one) :18`, `referred to by Comment (to one) articles/models.py:41`, ten at most, then the number. `impact` of a model goes through the links against their direction.

## Order
Django, Eloquent, then a check of JPA, EF Core, Prisma, SQLAlchemy, GORM and Active Record forms on a real project each. Foreign keys in SQL scripts and migrations come after this, between tables.

# What migrations do
Later, after the relations: `CREATES` and `WRITES`-like changes of a migration to its table, so that `show` of a table names the migrations that changed it. The operations themselves are text in the file and stay there.
