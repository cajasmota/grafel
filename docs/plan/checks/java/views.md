# Check on real projects: Java GraphQL, Thymeleaf and JSP views

Checked 2026-12-31 against the two Java public projects available locally:
`spring-petclinic` (Spring Boot MVC, Data JPA and Thymeleaf) and
`quarkus-quickstarts` (its `microprofile-graphql-quickstart` and
`microprofile-graphql-client-quickstart` modules use MicroProfile/SmallRye GraphQL).
Petclinic supplies the Thymeleaf and controller-view sample; the two Quarkus modules supply
the GraphQL sample. Neither project uses JSP: no `.jsp`, `.jspx`, `.tag` or `.tld` file, no
JSP/JSTL import and no JSP dependency occurs in either project or in the checked-in fixtures.
No schema-first GraphQL file (`.graphql`, `.gql`, `.graphqls`), Spring GraphQL
(`org.springframework.graphql`), graphql-java or Kickstart appears either. JSP and
schema-first GraphQL are therefore observed frequency 0 ("not sampled"), not rare. No
support folder, rule or fixture in this repository currently mentions Thymeleaf, JSP or
GraphQL.

Counts are main-source occurrences unless stated. Thymeleaf counts include all 12 files under
`src/main/resources/templates` (pages, `error.html` and fragments). GraphQL annotation counts
are limited to the two MicroProfile GraphQL modules' `src/main/java`, so the JPA `@Query` in
`hibernate-orm-jakarta-data-quickstart` and `@RestQuery` in `amazon-ssm-quickstart` are not
counted. "Found" means an explicit graph node, fact or link for the form, not merely a
generic Java class or method node.

## Commands (every number)

```sh
. tools/env.sh
P=<public spring-petclinic checkout>
Q=<public quarkus-quickstarts checkout>
T="${TMPDIR:-/tmp}/t1221"
GRAFEL_METRICS=0 ./grafel index "$P" "$T/petclinic"
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"

TPL="$P/src/main/resources/templates"
find "$TPL" -name '*.html' | wc -l                                      # 12
grep -rl 'xmlns:th=' "$TPL" --include='*.html' | wc -l                  # 12
grep -rhoE '[[:space:]]th:[a-z-]+=' "$TPL" --include='*.html' | wc -l   # 238
grep -rhoE '[[:space:]]th:[a-z-]+=' "$TPL" --include='*.html' \
  | sed -E 's/[[:space:]]//g; s/=$//' | sort -u | wc -l                 # 22 attribute names
grep -rhoE '<th:block' "$TPL" --include='*.html' | wc -l              # 7 element occurrences
grep -rhoE '[[:space:]]th:[a-z-]+=' "$TPL" --include='*.html' \
  | sed -E 's/[[:space:]]//g; s/=$//' | sort | uniq -c | sort -nr       # per-form frequencies below
grep -rhoE '[[:space:]]th:fragment=' "$TPL" --include='*.html' | wc -l  # 4 fragments (3 files)
grep -rhoE '[[:space:]]th:(replace|insert)=' "$TPL" --include='*.html' | wc -l  # 24 references
grep -rho '<form ' "$TPL" --include='*.html' | wc -l                    # 4 forms
for x in '@{' '#{' '${' '*{' '~{' '[[${'; do printf '%s ' "$x"; grep -rhoF -- "$x" "$TPL" --include='*.html' | wc -l; done
# @{ 26, #{ 91, ${ 125, *{ 11, ~{ 32, [[${ 4

grep -Rl '^@Controller' "$P/src/main/java" --include='*.java' | wc -l   # 6 controllers
grep -RhoE 'return "[^"]+"' "$P/src/main/java" --include='*.java' | wc -l              # 16
grep -RhoE 'return "[^"]+"' "$P/src/main/java" --include='*.java' | grep -v 'return "redirect:' | wc -l  # 7 render returns
grep -RhoE 'return "redirect:[^"]*"' "$P/src/main/java" --include='*.java' | wc -l     # 9 redirects
grep -Rho 'return VIEWS_[A-Z_]*;' "$P/src/main/java" --include='*.java' | wc -l       # 10 constant returns
grep -Rho 'new ModelAndView("' "$P/src/main/java" --include='*.java' | wc -l          # 1
git -C "$P" grep -l 'spring-boot-starter-thymeleaf' -- pom.xml build.gradle | wc -l   # 2 build files

# GraphQL, main Java of the two modules only
git -C "$Q" grep -l 'quarkus-smallrye-graphql' -- '*pom.xml' '*/pom.xml' | wc -l      # 2 modules
git -C "$Q" grep -hEo '@(GraphQLApi|Query|Mutation|Subscription|Source|Name|DefaultValue|Description|GraphQLClientApi|GraphQLClient)([^A-Za-z]|$)' \
  -- 'microprofile-graphql-quickstart/src/main/java' 'microprofile-graphql-client-quickstart/src/main/java' \
  | sed -E 's/[^A-Za-z@]//g' | sort | uniq -c | sort -nr
# 3 @Query, 2 @Mutation, 2 @Description, 1 each @Subscription @Source @Name @DefaultValue @GraphQLApi @GraphQLClientApi @GraphQLClient
git -C "$Q" grep -hEo '(document|operation|field)\(' -- 'microprofile-graphql-client-quickstart/src/main/java' | sort | uniq -c
# 1 document, 1 operation, 6 field
git -C "$Q" ls-files | grep -Ei '\.(graphql|gql|graphqls)$' | wc -l    # 0 schema files

# JSP and repository fixtures
git -C "$P" ls-files | grep -Ei '\.(jsp|jspx|tag|tld)$' | wc -l          # 0
git -C "$Q" ls-files | grep -Ei '\.(jsp|jspx|tag|tld)$' | wc -l          # 0
git -C "$P" grep -lEi 'jakarta\.servlet\.jsp|javax\.servlet\.jsp|jstl' -- '*.java' '*.xml' '*.gradle' '*.properties' | wc -l  # 0
git -C "$Q" grep -lEi 'jakarta\.servlet\.jsp|javax\.servlet\.jsp|jstl' -- '*.java' '*.xml' 'pom.xml' '*.properties' | wc -l  # 0
find support/jvm -maxdepth 3 -type d | grep -Ei '/(graphql|thymeleaf|jsp|view)$' | wc -l  # 0 folders

# Current graph coverage
sqlite3 "$T/petclinic/graph.db" "select count(*) from file where path like '%.html';"       # 0
sqlite3 "$T/petclinic/graph.db" "select count(*) from fact where key in ('template','view','fragment');"  # 0
sqlite3 "$T/petclinic/graph.db" "select count(*) from node where kind=7;"                  # 17 MVC endpoints
sqlite3 "$T/quarkus/graph.db" "select count(*) from fact where key like '%graphql%' or key like '%resolver%' or key like '%schema%';"  # 0
sqlite3 "$T/quarkus/graph.db" "select count(*) from node n join file f on f.node=n.file where f.path like 'microprofile-graphql-%' and n.name like 'graphql:%';"  # 0
```

Counted by reading, without a command: petclinic's 18 render selections are 7 literal
`String` returns, 10 returns of two local `VIEWS_*` constants and 1
`new ModelAndView("owners/ownerDetails")`; they name 8 distinct templates explicitly, while
`error.html` is Spring Boot's implicit error view and the other 3 files hold 4 fragments.
The 26 `@{...}` URL expressions are 19 local route references (including 10 paged links and
one dynamic menu link) and 7 static resource or WebJar URLs. The two GraphQL modules expose
3 schema types by reading: `Film` (4 fields), `Hero` (8 fields) and `LightSaber` (enum), with
one typesafe client interface method and one dynamic client query construction.

## Counts

### Graph evidence and current support

| Input | Files / graph rows | View or GraphQL gap | Current support folder and result |
|---|---:|---|---|
| `spring-petclinic` | 58 file rows, 0 HTML rows, 17 MVC endpoint nodes | 12 Thymeleaf templates, 238 `th:*` attribute occurrences, 27 controller view selections | `support/jvm/spring/mvc/` finds the 6 controllers' 17 endpoints; 0 view links, 0 template files, 0 template/view/fragment facts |
| `quarkus-quickstarts` GraphQL modules | 2 modules, 0 graphql facts | 14 GraphQL annotations, 8 client builder calls | none for GraphQL; `support/jvm/jakarta/rest/` finds the 2 ordinary REST demo endpoints (`http:GET:/typesafe`, `http:GET:/dynamic`) but no GraphQL operation |
| JSP in both projects | 0 files | 0 observed | none; no folder, rule or fixture |
| Repository fixtures | 0 files | 0 schema files, 0 JSP files | none; `support/jvm` has no graphql/thymeleaf/jsp/view folder |

### Controller and Thymeleaf view forms

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `@Controller` class | 6 | 0 | none; generic Java `type` nodes only, no controller rule |
| Mapped MVC endpoint on a view controller | 17 | 17 | `support/jvm/spring/mvc/` (`http_endpoint_definition` + `IMPLEMENTS`) |
| Thymeleaf starter/build declaration | 2 build files | 0 | none; no dependency fact or rule |
| Literal `return "view/name"` | 7 | 0 | none; return value is not a fact or link |
| Constant `return VIEWS_*` (2 constants) | 10 | 0 | none; constant target is not followed |
| `new ModelAndView("...")` | 1 | 0 | none; constructor target is not followed |
| `redirect:` return | 9 | 0 | none; redirect target is not recorded |
| `forward:` return | 0 observed | 0 | none |
| Distinct explicit templates selected | 8 | 0 | none; no handler-to-template link |
| Thymeleaf template file (`*.html`, `xmlns:th`) | 12 | 0 | none; HTML is read only for frontend templates, Java views are not read |
| `th:fragment` definition | 4 (3 files) | 0 | none; no template families/selectors for Thymeleaf |
| `th:replace` + `th:insert` fragment reference | 24 (23 + 1) | 0 | none; no fragment link |
| `th:object` form/model object | 5 (5 files) | 0 | none |
| `th:field` form field | 4 (3 files, including fragments) | 0 | none |
| HTML `<form>` | 4 | 0 | none |
| Local `@{...}` route URL | 19 | 0 | none; no template-to-endpoint link |
| Static `@{...}` resource/WebJar URL | 7 | 0 | none; not a route |
| `<th:block>` element | 7 (5 files) | 0 | none |
| Message expression `#{...}` | 91 | 0 | none; message keys are not linked |
| Variable expression `${...}` | 125 | 0 | none |
| Selection expression `*{...}` | 11 | 0 | none |
| Fragment expression `~{...}` | 32 | 0 | none |
| Inline expression `[[${...}]]` | 4 | 0 | none |

### Thymeleaf directive frequencies (238 `th:*` attributes, 22 names)

| Form | Occurrences | Files | Found | Current support folder / coverage |
|---|---:|---:|---:|---|
| `th:text` | 90 | 12 | 0 | none |
| `th:replace` | 23 | 10 | 0 | none |
| `th:if` | 23 | 8 | 0 | none |
| `th:href` | 21 | 5 | 0 | none |
| `th:title` | 17 | 3 | 0 | none |
| `th:each` | 10 | 6 | 0 | none |
| `th:unless` | 10 | 2 | 0 | none |
| `th:case` | 5 | 2 | 0 | none |
| `th:class` | 5 | 3 | 0 | none |
| `th:object` | 5 | 5 | 0 | none |
| `th:src` | 4 | 3 | 0 | none |
| `th:fragment` | 4 | 3 | 0 | none |
| `th:with` | 4 | 4 | 0 | none |
| `th:field` | 4 | 3 | 0 | none |
| `th:value` | 3 | 3 | 0 | none |
| `th:switch` | 2 | 2 | 0 | none |
| `th:for` | 2 | 2 | 0 | none |
| `th:errors` | 2 | 2 | 0 | none |
| `th:remove` | 1 | 1 | 0 | none |
| `th:min` | 1 | 1 | 0 | none |
| `th:insert` | 1 | 1 | 0 | none |
| `th:action` | 1 | 1 | 0 | none |

### GraphQL forms and current support

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `@GraphQLApi` resolver class | 1 | 0 | none; new folder `support/jvm/microprofile/graphql/` needed (`org.eclipse.microprofile.graphql`, `io.smallrye.graphql`) |
| `@Query` method | 3 (1 named `allFilms`, 2 bare) | 0 | none; method is only a generic Java function node |
| `@Mutation` method | 2 | 0 | none |
| `@Subscription` method | 1 | 0 | none |
| `@Source` field resolver | 1 (`heroes(@Source Film)`) | 0 | none |
| `@Name` argument override | 1 (`filmId`) | 0 | none |
| `@DefaultValue` argument | 1 (`Skywalker`) | 0 | none |
| `@Description` documentation | 2 | 0 | none |
| Exposed schema type from POJO/enum | 3 (`Film`, `Hero`, `LightSaber`) | 0 | none; name/type derivation is not captured |
| `@GraphQLClientApi` interface | 1 | 0 | none; same candidate folder `support/jvm/microprofile/graphql/` |
| Typesafe client operation method | 1 (`allFilms()`) | 0 | none |
| `@GraphQLClient` injected dynamic client field | 1 (`star-wars-dynamic`) | 0 | none |
| Dynamic query builder document/operation | 1 document + 1 operation | 0 | none; 8 calls are generic external calls |
| Dynamic query builder `field(...)` selection | 6 nested fields | 0 | none |
| GraphQL SDL file (`.graphql`, `.gql`, `.graphqls`) | 0 observed | 0 | none; candidate shared folder `support/api/graphql/` |
| Spring GraphQL / graphql-java / Kickstart | 0 observed | 0 | none; future `support/jvm/spring/graphql/` or library folders |

### JSP forms and current support

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `.jsp` / `.jspx` page file | 0 observed | 0 | none; candidate `support/jvm/jakarta/jsp/` plus `src/documents/jsp/` reader |
| `<jsp:...>` action / tag file `.tag` / `.tld` | 0 observed | 0 | none |
| JSP/JSTL import or JSP dependency | 0 observed | 0 | none |
| Controller JSP view selection (`InternalResourceView`, `JspView`) | 0 observed | 0 | none; same missing view-selection gap as Thymeleaf |

## Ranked gaps

Ranking rule: observed occurrence of the primary form first; a form that depends on an
earlier reader ranks below it, and forms with 0 observed occurrences come last. Each row is a
bounded first task, not a complete view or GraphQL model. No implementation is proposed from
the 0-observed rows until a public project uses them.

**GraphQL node-shape reconciliation.** For Java MicroProfile GraphQL forms this
document uses `graphql` operation facts tied to resolver methods and clients
(ranks 4-7). This supersedes the `http:GRAPHQL:/graphql/<Root>/<field>` endpoint
shape proposed in `docs/plan/checks/other/graphql.md` for those Java forms; T1015
must choose one shape before either candidate is implemented.

| Rank | Missing form | Frequency observed | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | Thymeleaf template files and directives | 238 `th:*` attributes in 12 files (22 names), 7 `<th:block>`, 4 fragments | none; new `support/jvm/spring/thymeleaf/` (`about.yaml`, `rules.yaml`, `example/`) and HTML reader hook in `src/documents/html/` | Index files with `xmlns:th` as template nodes, reuse `read_html` to emit one fact per directive (for example `th:text`, `th:each`, `th:fragment`) with line; no Java or endpoint links in this task. Keep plain HTML without `xmlns:th` out. | Add a support example with one Thymeleaf page containing `xmlns:th`, `th:fragment`, `th:text`, `th:each` and a lookalike plain HTML page with `th:text` but no namespace. Expected graph: one template file node and directive facts for the Thymeleaf page, none for the lookalike; petclinic gains 12 template file nodes, 238 attribute facts, 7 block facts and 4 fragment facts, all existing Java nodes/links unchanged; run `python3 tools/examples.py jvm/spring/thymeleaf`. Edges: multiple directives on one element; attribute values with nested `${}`, `@{}`, `~{}`; `th:block` element versus attribute; comments and quoted `th:` text ignored; malformed HTML line reported. |
| 2 | Thymeleaf form binding and URL links | 9 form fields/objects (`th:object` 5, `th:field` 4), 19 local `@{...}` URLs | `support/jvm/spring/thymeleaf/` (depends on rank 1) | Emit form facts on the template node (`form = owner`, `field = lastName`, dynamic `__${name}__` as unresolved) and resolve literal local `@{/path}` URLs to existing endpoint nodes by normalized path; leave paged/dynamic URLs as facts, not guessed links. Add fragment reference links in the same reader only if small: 23 static `th:replace` and 1 dynamic `th:insert`. | Extend the Thymeleaf example with `<form th:object="${order}"><input th:field="*{id}">` and `th:href="@{/orders}"` beside an MVC endpoint `GET /orders`; expected graph adds `form = order`, `field = id` and template-to-endpoint `IMPORTS`/link, while `@{__${id}__/edit}` and dynamic `th:insert="${fragment}"` give facts but no guessed target. Petclinic gives 5 object facts, 4 field facts and literal route matches including `/`, `/owners`, `/owners/new`, `/vets.html`; all 17 endpoints stay unchanged. Edges: template parameter fragments, URL query parameters, `th:field` inside a fragment, lookalike plain HTML. |
| 3 | Controller view selection to template | 27 selections (18 render: 7 literal + 10 constant + 1 `ModelAndView`; 9 `redirect:`), 8 distinct explicit templates | `support/jvm/spring/mvc/` (only endpoint node + `IMPLEMENTS`; return values ignored) | Read literal `String` returns from mapped handler methods, resolve local `static final String` constants in the same class, and read literal `new ModelAndView("...")`; emit a view fact and link the handler to the resolved template file from rank 1 when it exists. Record `redirect:`/`forward:` as redirect facts (no endpoint join yet). Dynamic/concatenated returns give no guessed view. | Extend the MVC example with a handler returning literal `"orders/list"`, one returning a class constant, one returning `new ModelAndView("orders/detail")`, and `return "redirect:/orders"`; add matching template files. Expected graph links three handlers to their templates and records one redirect fact; the existing `UserController` endpoint and all petclinic 17 endpoints stay unchanged, while petclinic gains 8 template links and 9 redirect facts. Edges: inherited/imported constant unresolved; `String.format`/concatenation unresolved; fragment names are not views; `redirect:` with `{placeholders}` kept as literal redirect target. |
| 4 | MicroProfile GraphQL server schema and resolver methods | 8 resolver annotations (`@GraphQLApi` 1, `@Query` 3, `@Mutation` 2, `@Subscription` 1, `@Source` 1), 3 exposed types | none; new `support/jvm/microprofile/graphql/` (`about.yaml`, `rules.yaml`, `example/`) | Add class rule for `@GraphQLApi` and method rules for `@Query`/`@Mutation`/`@Subscription` emitting `graphql` operation facts (literal argument else method name), plus `@Source` fact tied to the annotated method's first source type; do not derive full field schema yet. | Add a support example `FilmResource` with `@GraphQLApi`, `@Query("allFilms")`, two bare `@Query`, two `@Mutation`, `@Subscription` and `heroes(@Source Film film)`, plus a lookalike local annotation class and a JPA `@Query` method. Expected graph: 1 API class, 6 operation facts (`allFilms`, two method-named queries, `createHero`, `deleteHero`, `heroCreated`) and 1 source resolver on `Film`; lookalike/JPA get none. Quarkus gains the same 6 operations plus `heroes` source resolver on `Film`; its 2 REST demo endpoints and existing Java links are unchanged; run `python3 tools/examples.py jvm/microprofile/graphql`. Edges: explicit empty/dynamic annotation value; overloaded query names; source resolver on `@Source List<Film>`; non-API class with same-named method. |
| 5 | GraphQL argument metadata and descriptions | 4 (`@Name` 1, `@DefaultValue` 1, `@Description` 2) | `support/jvm/microprofile/graphql/` | Emit argument facts (`argument = filmId`, `default = Skywalker`) on the resolver method from literal annotation arguments and a description fact from `@Description`; keep dynamic defaults/names unresolved and never infer a name from parameter when `@Name` is absent. | Extend the GraphQL support example with `@Query Film getFilm(@Name("filmId") int id)` and `@Query List<Hero> search(@DefaultValue("Skywalker") String surname)`. Expected graph adds `argument = filmId`, `default = Skywalker` and description facts; a bare `int id` adds no argument-name fact and a constant expression default gives no guessed value. Quarkus gains `filmId`, `Skywalker` and two description facts on `FilmResource`; 6 operation facts remain. Edges: multiple parameters, `@Name` without value, annotation on source parameter, descriptions on class/field not counted here. |
| 6 | MicroProfile GraphQL typesafe client | 2 (`@GraphQLClientApi` interface 1, operation method 1) | `support/jvm/microprofile/graphql/` | Add an interface rule for `@GraphQLClientApi(configKey = "literal")` and emit one client operation fact per no-argument abstract method, named by method; no return-type schema derivation yet. | Extend the GraphQL example with `@GraphQLClientApi(configKey = "star-wars-typesafe") interface StarWarsClientApi { FilmConnection allFilms(); }` and lookalike plain interface with `allFilms()`. Expected graph: client interface fact with config key and one operation fact `allFilms`, none for plain interface. Quarkus `microprofile-graphql-client-quickstart` gains 1 client interface and 1 operation (`allFilms`); the 2 REST demo endpoints stay. Edges: method with parameters/void, local lookalike annotation, missing configKey, inherited method. |
| 7 | MicroProfile GraphQL dynamic client query construction | 1 dynamic client field, 1 document/1 operation, 6 `field("...")` calls | `support/jvm/microprofile/graphql/` | Recognize `@GraphQLClient("literal") DynamicGraphQLClient` field as a client binding; separately read literal nested `document(operation(field("a", field("b"))))` builder trees into one operation fact with ordered field path facts, leaving dynamic names unresolved. Do not inline the query comment. | Extend the GraphQL example with an injected `@GraphQLClient("star-wars-dynamic") DynamicGraphQLClient client` and `document(operation(field("allFilms", field("films", field("title")))))`; expected graph: 1 client fact with key `star-wars-dynamic`, one operation fact and path facts `allFilms.films.title`. The commented equivalent query gives none; lookalike local `@GraphQLClient` and non-literal `field(name)` give none. Quarkus gains 1 dynamic client fact, 1 operation and 6 field/path facts; the typesafe client and 2 REST endpoints stay unchanged. Edges: multiple root fields, aliases/arguments in builder calls, nested lists, dynamic variable values omitted. |
| 8 | JSP views (`.jsp`, JSTL, controller JSP view) | 0 observed, 0 fixtures | none; candidate `support/jvm/jakarta/jsp/` plus `src/documents/jsp/` reader | Wait for a public JSP project first. When available, add a bounded JSP reader for page files and `<jsp:include>`/tag directives, then link literal controller `InternalResourceView`/`JspView` selections; do not add rules or an empty example now. | No implementation now. Acceptance when a public project exists: fixture with one `.jsp` page using a taglib directive, `<jsp:include page="...">`, EL `${bean.field}` and a lookalike plain HTML file; expected graph has one JSP file node, include link and directive facts; controller returning `"orders/list"` resolves to `orders/list.jsp` and plain HTML is untouched; run the new support example and index the public JSP project to count found vs missing. |
| 9 | Schema-first GraphQL SDL and other Java GraphQL stacks | 0 observed (`.graphql/.gql/.graphqls` 0, Spring GraphQL/graphql-java/Kickstart 0) | none; candidate shared `support/api/graphql/` for SDL files and `support/jvm/spring/graphql/` only if a Spring project appears | Hold until a public project uses SDL or another Java GraphQL library. First bounded task if SDL appears: parse `.graphql` type/query/mutation definitions and link field names to resolver methods by same type/name in the owning support folder; never guess schema from class names. | No implementation now. When a public project exists, add a support example with `schema.graphql` declaring `type Query { film(id: ID!): Film }` and a matching Java resolver method; expected graph: schema type/field nodes plus `IMPLEMENTS`/resolver link to `film`; a lookalike `.graphql` comment or unrelated method gives none; run the example plus the public project before opening a broader schema task. |
