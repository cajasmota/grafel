# What an endpoint takes, gives and asks for

Why: an agent that changes an endpoint needs its fields, their checks and who may call it. The released grafel claimed this; the check on real projects (`docs/plan/checks/java/old-t1281.md`, Django and Laravel follow) finds nothing of it in the new graph. One design for all languages; the frameworks only bring tables in `support/`.

## In the graph
No new node kind. Types and their fields are there already.

| What | How | Example |
|---|---|---|
| Takes | link `TAKES` (23) from the endpoint to the project type that the handler binds, at the line of the parameter | `http:POST:/owners/new -TAKES-> Owner` |
| Gives | link `GIVES` (24) from the endpoint to the project type of the answer, wrappers taken off | `http:GET:/vets -GIVES-> Vets` |
| Checks of a field | fact `check` on the type, one for each field that has any, in the words of the source | `firstName: @NotBlank @Size(max = 30)` |
| Who may call | fact `guard` on the endpoint, in the words of the rule | `permitAll`, `hasRole('ADMIN')` |

- From where a value comes stands in the rule of the link: body, form, query.
- A list, page or future of a type gives the type (`List<Pet>`, `ResponseEntity<Owner>`, `Mono<Vet>`); the wrappers stand in `support/`.
- A map, a string or an entity of a library gives no link. Nothing is guessed from names.
- A handler without a guard has no fact: the answer says `guard: none found`, never `public`. Only a rule that says so gives `permitAll`.
- A rule with a value that is not literal gives `guard = not known`.

## In the answer
`grafel show` of an endpoint, before the source:

    takes Owner (form)  owner/Owner.java:47
      firstName String  @NotBlank @Size(max = 30)
      telephone String  @NotBlank @Pattern(regexp = "\\d{10}")
    gives Vets  vet/Vets.java:31
    guard permitAll  security/WebSecurityConfig.java:57

At most 20 fields, then `.. and 7 more`. Inherited fields count, from the base types of the project. A change of a type shows its endpoints: they stand in `impact` through the new links.

## Order
1. The two links and the answer, with Spring. 2. Checks of the fields, with Jakarta Validation. 3. Guards from the central rules of Spring Security. 4. The same tables for FastAPI, Django and DRF, Laravel, ASP.NET, NestJS and Express, each after its check on a real project.

Not planned: a link for each injected parameter (noise; the class behind an interface is known from `IMPLEMENTS`). Thrown errors come later, if a question needs them.
