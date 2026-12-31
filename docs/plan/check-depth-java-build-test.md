# Check: Java build and test tools

Checked 2026-12-31. Counted in two public snapshots: `spring-petclinic` (`3be767b`, 50 tracked Java files) and `quarkus-quickstarts` (`89a14d4`, 649 tracked Java files). Together: 699 Java files, 125 `pom.xml` files and one Gradle project (`build.gradle`, `settings.gradle`, `gradle.properties`). No private repository names or paths are used.

Counting rule: an occurrence is one written annotation, build declaration or call in tracked source or build files; Files is the number of distinct files with at least one occurrence. Graph facts were read after indexing both snapshots with the current binary. Calls such as `given()` and `when()` are counted as Mockito only where imported from `org.mockito`; Quarkus REST Assured uses the same names and is listed separately.

## Counts

### Maven and Gradle modules

| Form | Occurrences | Files / projects | Current coverage | Current support folder |
|---|---:|---:|---|---|
| Maven POM files | 125 | 125 POMs | Treated as Java input manifests; nearest build file selects module-marker rules. POM files are not graph file rows. | None (`support/jvm/build/maven/` is the intended folder) |
| Maven aggregator `<modules>` | 123 `<module>` entries | 7 POMs: 1 root with 107 entries, 6 nested aggregators with 16 entries (2 each except one with 6) | Not read as module edges or facts; only the nearest manifest text and parent chain seed marker matching. | None (partial core in `src/languages/java/sql/table_context.blood`) |
| Maven internal `<parent>` | 4 child POMs | 4 POMs: 2 with the default `../pom.xml`, 2 with explicit `<relativePath>../</relativePath>` | Parent POM text is followed for module-marker seeding; no parent edge or module fact is emitted. | None (partial core in `src/languages/java/sql/table_context.blood`) |
| Maven external `<parent>` | 1 POM | 1 POM (`spring-boot-starter-parent`) | Parent lookup stops when no project POM matches; no external parent fact. | None |
| Gradle single-project build | 1 `build.gradle`, 1 `settings.gradle`, 1 `gradle.properties` | 1 project (`rootProject.name` 1, `useJUnitPlatform()` 1) | `build.gradle` is a manifest marker for Java rules; `settings.gradle` is not an input and no Gradle project facts or links are emitted. | None (`support/jvm/build/gradle/` is the intended folder) |
| Gradle multi-project `include` / `includeBuild` | 0 | 0 | Not implemented; not observed in these snapshots. | None |

Build files in the graph: 0 POM or Gradle files become graph rows; the current graph has no build-module node, fact or link for these projects.

### JUnit and test framework forms

| Form | Occurrences | Files | Current coverage | Current support folder |
|---|---:|---:|---|---|
| Java test source files | 283 files | 283 of 699 Java files (20 + 263) | Ordinary Java extraction covers them: 293 type nodes and 476 function nodes. No test-specific node kind or `test-entry` fact for Java. | `support/java/language/` (generic Java only; no JUnit folder) |
| JUnit Jupiter imports | 154 source files | 154 files | Imports are read as ordinary Java imports; no JUnit semantics. JUnit 4 imports: 0 files. | `support/java/language/` (generic Java only) |
| JUnit `@Test` | 344 | 142 | Method nodes exist as ordinary functions; annotation is not stored as a test fact. | None (`support/jvm/test/junit/` intended) |
| JUnit `@ParameterizedTest` / `@ValueSource` | 9 / 9 | 8 / 8 | Same as `@Test`; no parameterized-test facts. | None (`support/jvm/test/junit/` intended) |
| JUnit lifecycle: `@BeforeEach` / `@AfterEach` / `@BeforeAll` / `@AfterAll` | 14 / 6 / 3 / 1 (24 total) | 14 / 6 / 3 / 1 (17 distinct files) | Ordinary method nodes only; no lifecycle facts. | None |
| JUnit structure and conditions: `@Nested`, `@ExtendWith`, `@TestMethodOrder`, `@Order`, `@Timeout`, `@Disabled`, `@DisabledOnOs`, `@DisabledInNativeImage`, `@DisabledInAotMode`, `@DisabledOnIntegrationTest`, `@Tag` | 3, 2, 4, 22, 2, 2, 2, 9, 6, 1, 1 (54 total) | 2, 2, 4, 4, 2, 2, 2, 9, 6, 1, 1 | Ordinary annotations are not kept as facts without matching rules; no condition or ordering facts. | None |
| JUnit `Assertions` calls (`assertEquals`, `assertTrue`, `assertFalse`, `assertNull`, `assertNotNull`, `assertNotEquals`, `assertDoesNotThrow`, `assertThrows`, `fail`) | 126 | 38 | Calls inside test methods are ordinary Java calls; no assertion facts or links. `Assumptions.assumeTrue`: 1 / 1. | None |
| Quarkus test selectors: `@QuarkusTest` / `@QuarkusIntegrationTest` / `@QuarkusComponentTest` | 128 / 115 / 1 (244 total) | 128 / 115 / 1 (244 files) | Generic class/method extraction only; no selector facts. | None (`support/jvm/quarkus/test/` intended) |
| Quarkus test resources and configuration: `@WithTestResource`, `@TestHTTPResource`, `@TestConfigProperty`, `@QuarkusTestResource`, `@WithKubernetesTestServer`, `@KubernetesTestServer` | 14, 9, 1, 1, 1, 1 | 14, 9, 1, 1, 1, 1 (26 distinct files) | Same; annotations not stored as facts. Quarkus `@Mock` (not Mockito): 2 / 2. | None (`support/jvm/quarkus/test/` intended) |
| Spring test slices: `@SpringBootTest` / `@WebMvcTest` / `@DataJpaTest` | 5 / 5 / 1 (11 total) | 5 / 5 / 1 (11 files) | Generic class extraction only; no slice facts. | None (`support/jvm/spring/test/` intended) |
| Spring test support: `@MockitoBean`, `@Testcontainers`, `@TestPropertySource`, `@AutoConfigureTestDatabase`, `@AutoConfigureRestTestClient` | 5, 1, 1, 1, 1 | 4, 1, 1, 1, 1 | Generic extraction only; no test-double or configuration facts. | None (`support/jvm/spring/test/` intended) |

### Mockito

| Form | Occurrences | Files | Current coverage | Current support folder |
|---|---:|---:|---|---|
| Mockito imports / source files | 56 API calls in 6 files | 6 files (all in `spring-petclinic`; 0 in `quarkus-quickstarts`) | Java imports and calls are read generically; no Mockito library or rule support. | None (`support/jvm/test/mockito/` intended) |
| Mockito `@Mock` | 1 | 1 | Annotation is not stored; field remains an ordinary field. Quarkus `io.quarkus.test.Mock`: 2 / 2, not Mockito. | None |
| Spring `@MockitoBean` | 5 | 4 | Annotation is not stored; field remains an ordinary field. | None (`support/jvm/spring/test/` intended) |
| `@ExtendWith(MockitoExtension.class)` | 2 | 2 | Generic `@ExtendWith` annotation only; no Mockito extension fact. | None |
| Mockito stubbing: `given` / `when` / `willReturn` / `thenReturn` | 12 / 6 / 10 / 6 (34 total) | 5 / 1 / 5 / 1 | No stubbing facts. Stubbed production calls inside `given`/`when` still receive ordinary `CALLS` links to the production method. | None |
| Mockito verification and matchers: `verify` / `times` / `any` / `anyString` / `eq` | 2 / 1 / 11 / 1 / 7 (22 total) | 1 / 1 / 3 / 1 / 1 | No verification or matcher facts; static calls link only as external calls, not to mock methods. | None |

Not Mockito: Quarkus REST Assured DSL calls `given()` 382 times in 106 files and `.when()` 362 times in 99 files. They are not counted as Mockito and have no current test-DSL support.

### Lombok

| Form | Occurrences | Files | Current coverage | Current support folder |
|---|---:|---:|---|---|
| `lombok` imports | 0 | 0 | None needed for these snapshots. | None |
| Lombok annotations (`@Data`, `@Getter`, `@Setter`, `@Builder`, `@Slf4j`, `@Value`, constructors, etc.) | 0 | 0 | No Lombok support; no generated accessor or builder handling. | None |
| Lombok dependencies in POM/Gradle files | 0 | 0 | No Lombok recognition in build metadata. | None |

The three observed `@Value` annotations are Spring's `@Value`, not Lombok; the three `@Mock` annotations include the two Quarkus `@Mock` forms above. No Lombok form was observed in 699 Java files or in the build files.

## Ranked gaps

| Rank | Gap and real form | Frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | JUnit test entries: `@Test` and `@ParameterizedTest` methods become existing `test-entry` facts, so `impact` can list Java test entry points as it does for PHP. | 353 entries in 150 files (344 `@Test`, 9 `@ParameterizedTest`) | None; target `support/jvm/test/junit/` | Add `rules.yaml` + example in `support/jvm/test/junit/` emitting `test-entry=junit` on methods with imported Jupiter `@Test` or `@ParameterizedTest`; no lifecycle or assertion rules yet. | Example under `support/jvm/test/junit/example/` with one `@Test`, one `@ParameterizedTest` + `@ValueSource`, one helper, and lookalike `@Test` from another package: expect exactly two `test-entry` facts; real snapshots give 353 entries in 150 files; `python3 tools/examples.py jvm/test/junit` and `$BLOOD check` pass. |
| 2 | Maven module structure: literal `<modules>`, internal `<parent>` and `<relativePath>` become module facts/edges; POMs stop being invisible inputs. | 125 POMs; 7 aggregators; 123 `<module>` entries; 4 internal parent edges (2 default, 2 explicit `../`) | None; target `support/jvm/build/maven/` plus a small POM reader in `src/languages/java/` | Parse literal POM module, artifact and parent fields from the run file list and emit module inventory facts/edges; no dependency, property or plugin resolution. | Fixture root POM lists `app`, `lib` and `nested` (3 module entries), `nested` lists two children (2 entries), one child uses the default parent and one uses explicit `<relativePath>../</relativePath>`: expect five module edges and two internal parent edges; comment text and dependency artifact IDs add none; external/missing/ambiguous parents add none; real snapshots give 123 module entries and 4 internal parent edges. |
| 3 | Quarkus test selectors and resources: `@QuarkusTest`, `@QuarkusIntegrationTest`, `@QuarkusComponentTest`, resource annotations and Quarkus `@Mock` become test facts. | 244 selector occurrences in 244 files; 27 resource occurrences in 26 files; 2 Quarkus `@Mock` | None; target `support/jvm/quarkus/test/` | Add annotation rules and example for the three selectors and six resource annotations, emitting literal `test-selector` / `test-resource` facts; distinguish Quarkus `@Mock` from Mockito by import; no new link kind. | Fixture under `support/jvm/quarkus/test/example/` with all three selectors, all six resources and two lookalike short names imported from a non-Quarkus package: expect only the nine facts; real snapshots give 244 selectors and 27 resources; no fact from `io.quarkus.test.Mock` on the Mockito form. |
| 4 | Mockito test doubles and calls: `@Mock`, `@ExtendWith(MockitoExtension.class)`, and import-confirmed `given`/`when`/`verify` calls get test-double facts. | 3 Mockito marker occurrences in 2 files; 56 Mockito API calls in 6 files (1 `@Mock`, 2 extension, 20 stub/verify starters) | None; target `support/jvm/test/mockito/` | First bounded task: emit `test-double=mockito` for imported `@Mock` and `MockitoExtension`, and method facts for imported `given`/`when`/`verify`; require import-confirmed calls so REST Assured `given()`/`.when()` and Quarkus `@Mock` match nothing. | Example under `support/jvm/test/mockito/example/` with imported Mockito `@Mock`, `@ExtendWith(MockitoExtension.class)`, `given`, `when`, `verify`, plus REST Assured lookalike calls and Quarkus `@Mock`: expect only the Mockito facts; real snapshots give 56 Mockito calls in 6 files and 0 facts from 744 REST Assured DSL calls. |
| 5 | Spring test slices: `@SpringBootTest`, `@WebMvcTest`, `@DataJpaTest` become slice facts; `@MockitoBean` becomes a Spring test-double fact. | 16 occurrences in 11 files (11 slices, 5 `@MockitoBean`; 4 supporting annotations separate) | None; target `support/jvm/spring/test/` | Add `support/jvm/spring/test/` rules + example for the three slice annotations and `@MockitoBean`, with Spring import gating; leave the four remaining test annotations for a follow-up. | Fixture under `support/jvm/spring/test/example/` with the three slices and `@MockitoBean`, plus a lookalike same-name annotation from another package: expect four facts and no lookalike; real snapshots give 11 slice occurrences and 5 `@MockitoBean` in 11 files. |
| 6 | Gradle single-project metadata: `settings.gradle` `rootProject.name` and `build.gradle` `useJUnitPlatform()` are read as project/test facts; no multi-project support yet. | 1 Gradle project; 1 root project name; 1 `useJUnitPlatform()`; 0 `include` / `includeBuild` | None; target `support/jvm/build/gradle/` | Read literal `rootProject.name` and `useJUnitPlatform()` from the run file list and emit project/test-platform facts; do not add `include` parsing until a real snapshot shows it. | Fixture with `settings.gradle` (`rootProject.name`) and `build.gradle` (`useJUnitPlatform()`), plus commented or dynamic lookalikes: expect two facts and no fact from lookalikes; real snapshots give one matching project (the only Gradle project also has a POM); confirm no `include` edge is emitted. |

Lombok is not ranked: 0 real forms were observed in 699 Java files and the build files, so there is no evidence for its annotations, generated accessors, builders or annotation-processor setup. Add a Lombok candidate only after a representative repository shows a form and a count.
