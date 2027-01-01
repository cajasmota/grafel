# Check: PHP HTTP clients, PSR-18, PSR-4 autoload and PHPUnit fixtures

Checked 2026-12-31. No public PHP checkout is available in this offline workspace, so no external repository was indexed. Counts are measured over the 150 tracked PHP files in `examples/` and `support/php/` (`.php`, `.inc`, `.module`, `.install`, `.theme`). There are no `composer.json`, `phpunit.xml` or `phpunit.xml.dist` files in those folders. Forms with count 0 are absent from the fixtures; their real-project frequency is **not known** and must be measured before implementation tasks are opened.

Coverage checked: `src/languages/php/` (`imports.blood`, `link_nodes.blood`, `annotations.blood`, `member_expr.blood`), `src/systems/values/needs/`, `rules/needs/http.json`, `rules/inputs.json`, `examples/php-test-groups/`, and `support/php/{laravel,drupal,codeigniter}/`. There is no `support/php/guzzle/`, `support/php/psr-18/`, `support/php/composer/` or `support/php/phpunit/` folder. The existing PHP support folders cover routes, models, services and Drupal metadata, not HTTP clients, Composer autoload or PHPUnit fixtures.

## Commands used

```sh
. tools/env.sh
if [ -n "$ZSH_VERSION" ]; then setopt shwordsplit; fi
FILES=$(find examples support/php -type f \( -name '*.php' -o -name '*.inc' -o -name '*.module' -o -name '*.install' -o -name '*.theme' \))
printf '%s\n' "$FILES" | wc -l                                      # 150
find examples support/php -type f \( -name 'composer.json' -o -name 'phpunit.xml' -o -name 'phpunit.xml.dist' \) | wc -l  # 0
grep -lE '^[[:space:]]*namespace[[:space:]]' $FILES | wc -l         # 98 files
grep -hE '^[[:space:]]*namespace[[:space:]]' $FILES | wc -l         # 98 declarations
grep -lE '^[[:space:]]*use[[:space:]][A-Za-z_\\]' $FILES | wc -l    # 46 files
grep -hE '^[[:space:]]*use[[:space:]][A-Za-z_\\]' $FILES | wc -l    # 133 imports
grep -rniE 'guzzlehttp|guzzle|psr[\\/]http|psr-18|ClientInterface|sendRequest|RequestFactory|StreamFactory' $FILES  # 0
grep -rniE 'setUp|tearDown|DataProvider|dataProvider|@depends|#\[Group|#\[Test' $FILES  # 0
```

## Counts

### Guzzle HTTP clients

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| `use GuzzleHttp\Client` / `GuzzleHttp\ClientInterface` | 0 | none; no support folder |
| `new GuzzleHttp\Client(...)` or `new Client(...)` on Guzzle | 0 | none; parsed only as an ordinary PHP name/new expression |
| `$client->request('GET', $url, ...)` | 0 | none; no request address or `REQUESTS` link |
| Verb calls `$client->get/post/put/patch/delete/head/options(...)` | 0 | none; no request address or `REQUESTS` link |
| `$client->send($request)`, `sendAsync`, `requestAsync` | 0 | none; no request address or `REQUESTS` link |
| Constructor `base_uri` option joined to a relative path | 0 | none; options are not read |

`rules/needs/http.json` has no Guzzle gate, kind, module or client entry, and the value follower follows HTTP needs in Go, Java, TypeScript, Python and Blood, not PHP. `support/php/laravel`, `support/php/codeigniter` and `support/php/drupal` have route, model, hook and service rules only; they do not match outbound client calls.

### PSR-18 and shared PSR HTTP clients

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| `Psr\Http\Client\ClientInterface` import or type hint | 0 | none; a generic import would stay `outside ext:...`; no support folder |
| `ClientInterface::sendRequest($request)` call | 0 | none; no request address or `REQUESTS` link |
| `Psr\Http\Message\RequestInterface` / `ResponseInterface` type or import | 0 | none; generic PHP type/import extraction only |
| PSR-17 `RequestFactoryInterface::createRequest(...)` | 0 | none; no factory tracking or request address |
| PSR-17 `StreamFactoryInterface::createStream(...)` | 0 | none; no body/stream fact |

PSR-18 has no support folder and no entry in `rules/needs/http.json`. Namespaced PSR types do not become project types and produce no request link.

### Composer autoload / PSR-4

Counts for these forms are also recorded in `docs/plan/check-depth-composer-phpunit.md` (§ Composer autoload / PSR-4); keep both in step when updating.

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| `composer.json` files | 0 | none; not an input in `rules/inputs.json` |
| `autoload.psr-4` map | 0 | none; no support folder |
| `autoload-dev.psr-4` map | 0 | none; no support folder |
| `classmap`, `files`, `psr-0` autoload entries | 0 | none; no support folder |
| `require 'vendor/autoload.php'` | 0 | none; counted under include/require |
| Namespace declarations | 98 in 98 files | covered by core PHP, `src/languages/php/link/imports.blood`; no support folder |
| `use` imports resolved by namespace/alias | 133 imports in 46 files | covered by core PHP, `src/languages/php/link/imports.blood`; no support folder |

The covered namespace/use form links project classes without consulting a Composer map; external imports stay `outside ext:<name>`. Composer PSR-4 mapping itself is unused, so a project does not need `composer.json` for current project-class links.

### PHPUnit fixture forms

Counts for these forms are also recorded in `docs/plan/check-depth-composer-phpunit.md` (§ PHPUnit groups and fixtures); keep both in step when updating.

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| Test classes extending `TestCase` or a project test base | 5 classes (3 direct `TestCase`, 2 derived) | covered by core PHP, `src/languages/php/link/link_nodes.blood`; `examples/php-test-groups/`; no support folder |
| Public test entry (`test*` or docblock `@test`) | 4 `test-entry = phpunit` facts | covered by core PHP plus `src/questions/flow/impact.blood`; `examples/php-test-groups/`; no support folder |
| Docblock `@group` on class or method | 2 facts (one class, one method) | covered by core PHP, `src/languages/php/extract/annotations.blood`; `show`, `src/questions/show/show_groups.blood`; no support folder |
| Class-level `@group` visible on a test method | 0 | not covered; `show` reads only the node's own group fact |
| PHP 8 `#[Group('...')]` / `#[Test]` attributes | 0 | not covered; attributes are extracted, but PHPUnit `Group`/`Test` are not mapped to `group(...)` or `test-entry` |
| Fixture lifecycle methods (`setUp`, `tearDown`, `setUpBeforeClass`, `tearDownAfterClass`) | 0 | not covered; methods and their calls are indexed, but no fixture role/fact is emitted |
| `@dataProvider` / `#[DataProvider]` / `@depends` / `#[Depends]` | 0 | not covered; no provider or dependency relation/fact |

The 5 test classes are `ShopTest`, `BaseCase` and `Base` directly extending `TestCase`, plus `ChildTest` extending `BaseCase` and `InheritedTest` extending `Base`. `PriceCheck extends App\LatestPrice` is not a test class. Protected/private `test*` methods are not public test entries. `@group`, `@test`, including strings, line comments, plain block comments and markdown lookalikes in `examples/php-test-groups/` are rejected and not counted. The Drupal and shapes fixtures contain PHP 8 attributes, but none are PHPUnit `Group` or `Test`.

## Ranked gaps

Ranking is by expected blast radius and likelihood of use in real PHP projects, not by fixture counts above (all missing forms are 0 in the fixtures). Real-project frequency is not known.

| Rank | Area | Missing form | Fixture frequency | First bounded candidate | Proof sketch |
|---:|---|---|---:|---|---|
| 1 | Guzzle clients | Literal `$client->request(...)` and `$client->get/post/...` calls, plus literal `base_uri` | 0 (not measured) | Add proposed `support/php/guzzle/` rules/example and PHP literal client extraction; feed literal method/path into the existing HTTP need/`REQUESTS` path (`src/systems/values/needs/`, `rules/needs/http.json`) | Add `new GuzzleHttp\Client(['base_uri' => 'https://api.example.test'])` with `$client->get('/orders')` and `$client->post('/orders', ...)` to the example. After: caller `-REQUESTS-> http:GET:/orders` and `http:POST:/orders`; a dynamic URL and a non-Guzzle `$cache->get('/orders')` give no link; Laravel/CodeIgniter/PHP route extraction is unchanged |
| 2 | PSR-18 clients | `ClientInterface::sendRequest($request)` with a literal PSR request | 0 (not measured) | Add proposed `support/php/psr-18/` rules/example and bounded tracking of a literal request object through `sendRequest` into the shared HTTP need/`REQUESTS` path | Add a parameter typed `Psr\Http\Client\ClientInterface` and `$request = new Request('GET', '/orders'); $client->sendRequest($request);`. After: caller `-REQUESTS-> http:GET:/orders`; an unknown request object, variable URL or a lookalike `sendRequest` on another type gives no link; Guzzle and route links stay unchanged |
| 3 | Composer/PSR-4 | `composer.json` `autoload.psr-4`, `autoload-dev.psr-4`, `files`/`classmap` entries | 0 (not measured) | Add proposed `support/php/composer/` rules/example, `rules/inputs.json` entry, and a small manifest reader emitting prefix-to-folder facts without changing namespace/use links | Add `"autoload": {"psr-4": {"App\\": "src/"}}` and `"autoload-dev": {"psr-4": {"App\\Tests\\": "tests/"}}`. After: two prefix-root facts exist; malformed, missing or unrelated keys yield none; existing project class links are byte-for-byte unchanged |
| 4 | PHPUnit fixtures | Fixture lifecycle methods (`setUp`, `tearDown`, `setUpBeforeClass`, `tearDownAfterClass`) | 0 (not measured) | Add proposed `support/php/phpunit/` rules/example or a generic PHPUnit fixture rule, plus a small hook in `src/languages/php/link/link_nodes.blood`; reuse `examples/php-test-groups/` | Add all four lifecycle methods to `ShopTest`. After: each gets one `phpunit-fixture` fact (`setUp`, `tearDown`, `beforeClass`, `afterClass`); a non-test class and a lowercase `setup()` get none; normal calls and `test-entry` facts stay unchanged |
| 5 | PHPUnit fixtures | PHP 8 `#[Group('...')]` and `#[Test]` attributes | 0 (not measured) | Extend proposed `support/php/phpunit/` rules plus `src/languages/php/extract/annotations.blood` and `link_nodes.blood`; reuse `examples/php-test-groups/` | Add `#[Group('slow')]` to a public test method and `#[Test]` to a public method. After: `group(slow)` and a `test-entry = phpunit` fact; an unrelated `#[Other\Group('no')]` and a private `#[Test]` give none; docblock cases do not change |
| 6 | PHPUnit fixtures | Class-level `@group` visible on a test method | 0 (not measured) | Make `src/questions/show/show_groups.blood` include ancestor/class `@group` facts for a method while keeping node facts unchanged; reuse `examples/php-test-groups/` | Add a class with `/** @group db */` and method `testQuery`. After: `show` lists `db` for the class and its method; a method-only group appears once; a non-test class or lookalike gets nothing |
| 7 | PHPUnit fixtures | `@dataProvider` / `#[DataProvider]` / `@depends` / `#[Depends]` | 0 (not measured) | Extend proposed `support/php/phpunit/` rules and PHP test-method linking to resolve literal provider/dependency names in the same class to a bounded relation or existing `CALLS` link; reuse `examples/php-test-groups/` | Add `/** @dataProvider rows */` on `testOne` and a `rows()` method. After: `rows` is linked or recorded as the provider for `testOne`; missing method, dynamic `@dataProvider $name` and inherited-ambiguous names give nothing; strings and comments give nothing |

## Open

- No public PHP HTTP project was available in the workspace, so all frequencies are fixture counts or absent (not measured). Run the commands above on a real checkout before treating any ranking as project frequency.
- Symfony HttpClient, curl, PHP stream wrappers and other outbound HTTP clients are outside this bounded check.
- No program, support rule or example was changed by this check; only this document was added.
