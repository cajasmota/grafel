# Check: WordPress hooks, plugins, shortcodes and REST API depth

Checked 2026-12-31. This is a bounded depth check, not a full WordPress project
inventory. No WordPress checkout is available in this offline workspace and network
access is off, so no external repository was indexed. No private repositories or
paths are used.

Counts are measured over the 150 tracked PHP files in `examples/` and `support/php/`
(`.php`, `.inc`, `.module`, `.install`, `.theme`; 57 under `examples/`, 93 under
`support/php/`). Every WordPress form counted below has frequency **0** in those
fixtures. Their real-project frequency is **not known** and must be measured on a
real WordPress plugin or theme checkout before implementation is called complete.
Forms with count 0 are listed from the WordPress public API, not observed in use.

Read coverage checked: `src/languages/php/` (including `modules.blood`,
`hook_dispatch.blood`, `routes.blood`), `support/php/laravel/`,
`support/php/drupal/`, `support/php/codeigniter/`, and `docs/formats.md` (PHP and
rule-table sections). There is no `support/php/wordpress/` folder and no WordPress
reader, rule table or example.

## Commands used

```sh
. tools/env.sh
files=$(git ls-files '*.php' '*.inc' '*.module' '*.install' '*.theme')
printf '%s\n' "$files" | wc -l                              # 150
printf '%s\n' "$files" | xargs grep -lE '^\s*(final |abstract )?class ' | wc -l
# 107 files declare a class
printf '%s\n' "$files" | xargs grep -cE '^(namespace|use) |^\s*(final |abstract )?class |function ' \
  | awk -F: '{n+=$2} END{print n}'                          # 1319 lines
for pat in add_action add_filter do_action apply_filters remove_action remove_filter \
  has_action has_filter add_shortcode do_shortcode shortcode_atts register_rest_route \
  rest_api_init WP_REST_Request WP_REST_Response register_post_type register_taxonomy \
  register_activation_hook register_deactivation_hook register_uninstall_hook \
  register_setting wp_enqueue_script wp_enqueue_style wp_ajax_ wp_ajax_nopriv_ \
  'Plugin Name' WP_Hook; do
  printf '%s\n' "$files" | xargs grep -lE -- "$pat" | wc -l
done
# every count is 0
```

## Counts

### Baseline PHP coverage

Generic PHP extraction indexes declarations, imports, types, functions, methods,
properties and calls in the 150 tracked PHP files (107 files declare a class). That
generic coverage gives a call row for a function such as `add_action` and a function
node for its named callback, but it does not know WordPress callback, hook, route,
shortcode or plugin meanings. The only PHP hook machinery is Drupal-specific:
`support/php/drupal/rules.yaml` has an `on: method` rule emitting `hook` facts for
canonical Drupal hook suffixes, and `src/languages/php/modules/hook_dispatch.blood` recognizes
only Drupal `module_invoke*` / `user_module_invoke` calls. The PHP route readers read
Laravel `Route::*`, CodeIgniter `$routes->*` and Drupal routing YAML, not WordPress
`register_rest_route`. Covered WordPress forms: **none**.

### Hooks: actions and filters

| Form | Count in tracked PHP fixtures | Current coverage | Support folder |
|---|---:|---|---|
| `add_action('hook', 'callback')` / `add_filter('hook', 'callback')` with string function callback | 0 | Missing. Generic call row and function node only; no hook fact or callback link | none (`support/php/wordpress/` absent) |
| `add_action('hook', [Class::class, 'method'])`, `[$object, 'method']`, `'Class::method'`, or closure callback | 0 | Missing; no guessed target for dynamic or unknown callbacks | none |
| Priority and accepted-args arguments: `add_action('hook', 'cb', 10, 2)` | 0 | Missing | none |
| `do_action('hook', ...)` / `apply_filters('hook', $value, ...)` dispatch and return-value filters | 0 | Missing; not recognized as dispatch (only Drupal `module_invoke_all` is) | none |
| `remove_action` / `remove_filter`, `has_action` / `has_filter`, `did_action`, `doing_action`, `current_filter` | 0 | Missing | none |
| Class method registration inside `plugins_loaded`, `init`, `rest_api_init` or a constructor | 0 | Missing as hook registration; the enclosing method is still a normal function node | none |

### Plugins

| Form | Count in tracked PHP fixtures | Current coverage | Support folder |
|---|---:|---|---|
| Plugin header comment: `Plugin Name:`, `Version:`, `Text Domain:`, `Requires PHP:`, `Requires at least:` in the plugin bootstrap file | 0 | Missing. Comments/docblocks produce no plugin metadata fact | none |
| `register_activation_hook(__FILE__, 'callback')`, `register_deactivation_hook(__FILE__, 'callback')`, `register_uninstall_hook(__FILE__, 'callback')` | 0 | Missing; no plugin lifecycle fact or callback link | none |
| Plugin bootstrap loading/constants: `define('PLUGIN_VERSION', ...)`, `plugin_dir_path(__FILE__)`, `plugin_dir_url(__FILE__)`, `plugins_url(...)` | 0 | Missing as WordPress facts; literal `define` may be a generic call row only | none |
| Post type / taxonomy registration: `register_post_type('book', [...])`, `register_taxonomy('genre', ...)` | 0 | Missing | none |
| Settings and assets: `register_setting(...)`, `wp_enqueue_script(...)`, `wp_enqueue_style(...)`, `admin_enqueue_scripts` hook | 0 | Missing; generic calls only | none |
| Admin AJAX handlers: `wp_ajax_<action>` / `wp_ajax_nopriv_<action>` hooked callbacks | 0 | Missing | none |

### Shortcodes

| Form | Count in tracked PHP fixtures | Current coverage | Support folder |
|---|---:|---|---|
| `add_shortcode('tag', 'callback')` with string function callback | 0 | Missing; generic call row only, no shortcode fact or callback link | none |
| `add_shortcode('tag', [Class::class, 'render'])` / object / closure callback | 0 | Missing | none |
| `do_shortcode('[tag attr="value"]')` literal shortcode dispatch | 0 | Missing; no shortcode reference fact or link | none |
| `shortcode_atts([...], $atts, 'tag')`, `remove_shortcode('tag')`, `shortcode_exists('tag')` | 0 | Missing | none |
| Shortcode callback reading `$atts` and returning markup | 0 | Generic PHP method/function node only; no shortcode role | none |

### REST API

| Form | Count in tracked PHP fixtures | Current coverage | Support folder |
|---|---:|---|---|
| `register_rest_route('namespace/v1', '/items', [...])` on `rest_api_init` | 0 | Missing. No WordPress REST endpoint node; generic call row only | none |
| Route arguments: `methods => 'GET'` or `['GET', 'POST']`, `callback => ...`, `permission_callback => ...`, `args => [...]` | 0 | Missing; no endpoint, callback link or permission link | none |
| Callback forms: string function, `[Controller::class, 'method']`, object method, closure | 0 | Missing as WordPress REST handlers; generic callables may exist only as plain code | none |
| `WP_REST_Request` parameter access (`$request->get_param('id')`) and `WP_REST_Response` return | 0 | Missing as WordPress types/facts; generic method calls only | none |
| Namespace/version and route prefix: `register_rest_route('my-plugin/v1', '/items/(?P<id>\d+)', ...)` | 0 | Missing; no `/wp-json/...` address normalization | none |
| `register_rest_route` inside a class method or conditional `if (function_exists('register_rest_route'))` | 0 | Missing | none |
| REST field and meta forms: `register_rest_field(...)`, `register_post_meta(..., ['show_in_rest' => true])` | 0 | Missing | none |

### Coverage totals in the tracked PHP fixtures

| Area | Forms observed in fixtures | Forms covered in graph | Forms missing from graph | Observation |
|---|---:|---:|---:|---|
| Hooks (actions/filters) | 0 | 0 | 6 form families counted above | No WordPress hook facts or callback links |
| Plugins | 0 | 0 | 6 form families counted above | No plugin header metadata or lifecycle hooks |
| Shortcodes | 0 | 0 | 5 form families counted above | No shortcodes |
| REST API | 0 | 0 | 7 form families counted above | No WordPress REST endpoints or handlers |
| Generic PHP baseline | 150 files, 107 with classes | Declarations, calls and generic type links | No WordPress semantics | Existing support folders are Laravel, Drupal, CodeIgniter only |

## Ranked gaps

**Ranking rule.** All WordPress forms have fixture count 0, so this is not a measured
project ranking. Order is by expected blast radius in real WordPress plugins and
dependency order: hook registration/dispatch underpins plugins, REST and shortcodes;
then plugin identity/lifecycle; then the narrower forms. Each candidate is bounded to
a small task with a new `support/php/wordpress/` table/example where framework names
are needed; shared PHP code stays framework-name-free.

### 1. `add_action` / `add_filter` registration and callback links (fixture count: 0)

**Gap.** `add_action('init', 'my_init')`, `add_filter('the_title', [Formatter::class, 'title'])`
and closures are only generic external calls. No fact names the hook and no link
joins a literal callback to its project function/method.

**Candidate (10-20 min).** Add `support/php/wordpress/rules.yaml` call rules for
literal `add_action`/`add_filter` hook names and callback shapes; emit a hook
registration fact (or existing fact kind) and link the enclosing function to the
literal project callback by `IMPLEMENTS`/existing callback relation, resolving
`Class::method`, `[Class::class, 'method']`, object and closure only when the target
is unambiguous. Folders: `support/php/wordpress/rules.yaml`,
`support/php/wordpress/example/`, `src/languages/php/` (callback resolution if the
rule engine cannot express it).

**Proof sketch.** `add_action('init', 'my_init'); function my_init() {}` records hook
`init` and links `my_init`; `add_filter('title', [Formatter::class, 'title'])` links
`Formatter.title`; dynamic hook `$hook`, dynamic callback `$callback`, an unknown
class/method and a string `'add_action("init", "no")'` or comment give no fact/link;
existing generic calls and examples are byte-for-byte unchanged. `python3
tools/examples.py` and `$BLOOD check` pass.

### 2. `do_action` / `apply_filters` dispatch to registered hooks (fixture count: 0)

**Gap.** Dispatch calls are not distinguished from ordinary external calls. A literal
`do_action('init')` or `apply_filters('the_title', $title)` cannot reach the literal
`add_action`/`add_filter` callbacks of the same hook.

**Candidate (10-20 min).** After gap 1, match literal hook names at dispatch calls and
link the dispatching function to the registered project callbacks (bounded to
literal names and project callbacks; no cross-file guess when duplicate conflicting
callbacks exist). For `apply_filters`, the value passed through is not assumed to be
a call target. Folders: `support/php/wordpress/rules.yaml` and
`src/languages/php/modules/hook_dispatch.blood` (or a small WordPress hook reader),
`support/php/wordpress/example/`.

**Proof sketch.** A file with `add_action('save_post', 'on_save')` and
`do_action('save_post', $id)` links `do_action` caller to `on_save`; a literal
`apply_filters('name', $value)` with one registered filter links that filter; an
unregistered hook gives no guessed target; dynamic hook strings and lookalike
strings/comments give nothing; Drupal `module_invoke*` behavior stays unchanged.

### 3. WordPress REST route endpoints and callback links (fixture count: 0)

**Gap.** `register_rest_route('my-plugin/v1', '/items', ['methods' => 'GET',
'callback' => 'my_items', 'permission_callback' => 'my_perm'])` produces no REST
endpoint, no callback link and no permission link.

**Candidate (10-20 min).** Read literal `register_rest_route(namespace, route,
options)` calls and literal options: turn each literal method into an endpoint with
the WordPress REST address convention (namespace + route, normalized slashes), link
the literal callback and permission callback to project functions/methods, and emit
an endpoint fact/rule id. Reject dynamic namespace/route/methods/callback or unknown
targets without guessing; a `methods` array emits one endpoint per listed verb.
Folders: `support/php/wordpress/rules.yaml`,
`src/languages/php/routes/routes.blood` (or a small WordPress REST reader),
`support/php/wordpress/example/`.

**Proof sketch.** `register_rest_route('my-plugin/v1', '/items', ['methods' =>
['GET', 'POST'], 'callback' => 'items_cb', 'permission_callback' => 'can_items'])`
gives `GET` and `POST` endpoints under `/my-plugin/v1/items` and links both
`items_cb` and `can_items`; `[Controller::class, 'index']` links
`Controller.index`; a dynamic route or method array, missing callback, unknown class
and lookalike comment/string give no endpoint/link; Laravel/CodeIgniter/Drupal route
examples are unchanged.

### 4. Shortcode registration and dispatch (fixture count: 0)

**Gap.** `add_shortcode('gallery', 'render_gallery')` and
`do_shortcode('[gallery ids="1,2"]')` are generic calls with no shortcode fact,
callback link or literal tag reference.

**Candidate (10-20 min).** Add call rules for literal `add_shortcode` registration
and `do_shortcode` literal tag extraction; link literal function/class-method/closure
registrations to their project callback and record the tag as a fact (no format
expansion of shortcode attributes beyond the literal tag). Dynamic tags, callbacks
and string lookalikes stay unresolved. Folders: `support/php/wordpress/rules.yaml`,
`src/languages/php/` (small shortcode reader if needed),
`support/php/wordpress/example/`.

**Proof sketch.** `add_shortcode('gallery', 'render_gallery')` records tag `gallery`
and links `render_gallery`; `do_shortcode('[gallery]')` records a reference to
`gallery` and links the registered callback when known; `add_shortcode($tag,
'cb')`, `do_shortcode($text)`, unknown tag and a string `"add_shortcode('x','y')"`
or comment give no fact/link; existing generic calls stay unchanged.

### 5. Plugin header metadata and bootstrap identity (fixture count: 0)

**Gap.** The `Plugin Name:` header comment in a plugin bootstrap file is invisible:
no plugin name, version, text domain or "this is a plugin" fact exists.

**Candidate (10-20 min).** Read the leading file header comment of PHP files for
literal WordPress plugin headers (`Plugin Name`, `Version`, `Text Domain`,
`Requires PHP`, `Requires at least`) and emit sorted file facts only on the file
that carries `Plugin Name:`; do not treat ordinary docblocks, strings or comments in
the middle of a file as a plugin header. Folders: `src/languages/php/extract/extract.blood`
(header comment reader), `support/php/wordpress/rules.yaml` (fact names if table
driven), `support/php/wordpress/example/`.

**Proof sketch.** A bootstrap file beginning `/* Plugin Name: Demo; Version: 1.2;
Text Domain: demo */` gets those facts; a theme `style.css` is out of scope; a
lookalike `// Plugin Name: Fake` or a docblock class annotation gets none; no
existing PHP fact or graph line changes.

### 6. Plugin lifecycle hooks: activation, deactivation, uninstall (fixture count: 0)

**Gap.** `register_activation_hook(__FILE__, 'activate')`,
`register_deactivation_hook(__FILE__, 'deactivate')` and
`register_uninstall_hook(__FILE__, 'uninstall')` do not link to their callbacks or
record lifecycle facts.

**Candidate (10-20 min).** Add literal call rules for the three hooks when the
first argument is `__FILE__` or a literal plugin path and the second is a literal
project callback; emit a lifecycle fact and link the callback function/method.
Unknown files, dynamic callbacks and non-plugin files give no link. Folders:
`support/php/wordpress/rules.yaml`, `support/php/wordpress/example/`.

**Proof sketch.** `register_activation_hook(__FILE__, 'activate'); function
activate() {}` links `activate` with activation fact; `register_deactivation_hook`
and `register_uninstall_hook` likewise; `register_activation_hook($file, $cb)`,
unknown callback and a lookalike string/comment give nothing; existing PHP call
links unchanged.

### 7. Shortcode attribute and helper forms (fixture count: 0)

**Gap.** `shortcode_atts(['id' => ''], $atts, 'gallery')` and the shortcode callback's
default-attribute merge are not recognized; `remove_shortcode` / `shortcode_exists`
literal tags are plain calls.

**Candidate (10-20 min).** Read literal `shortcode_atts` default-key arrays and
literal tag argument as a shortcode fact/reference on the enclosing callback; treat
literal `remove_shortcode` and `shortcode_exists` the same as registration/reference
for facts without inventing a link. Folders: `support/php/wordpress/rules.yaml`,
`support/php/wordpress/example/`.

**Proof sketch.** `shortcode_atts(['id' => ''], $atts, 'gallery')` records tag
`gallery` and remains linked to the existing shortcode callback; dynamic `$atts` or
dynamic tag gives no guessed fact; a string or comment containing `shortcode_atts`
gives nothing; task 4 registration links unchanged.

### 8. REST callback, permission and request forms (fixture count: 0)

**Gap.** Beyond literal route registration (gap 3), class method callbacks
`[Controller::class, 'index']`, `__return_true` permission callbacks, closures, and
`WP_REST_Request` parameter reads are not represented as REST handler/request roles.

**Candidate (10-20 min).** Extend the WordPress REST reader to handle array/object
callbacks, closures (deterministic handler function only if an existing closure
convention exists, otherwise keep endpoint without a function), and
`WP_REST_Request` typed parameters/method calls as bounded facts; never guess a
permission target when unresolved. Folders: `support/php/wordpress/rules.yaml`,
`src/languages/php/` (small reader), `support/php/wordpress/example/`.

**Proof sketch.** `permission_callback => [Guard::class, 'allow']` links
`Guard.allow`; `'permission_callback' => '__return_true'` records a built-in
permission marker rather than inventing a project link; a `function (WP_REST_Request
$request) { $request->get_param('id'); }` parameter produces a request fact;
dynamic callback, unknown class/method and lookalike strings/comments produce no
link; gap 3 endpoints and other PHP examples unchanged.

### 9. WordPress post type, taxonomy and settings registration (fixture count: 0)

**Gap.** `register_post_type('book', [...])`, `register_taxonomy('genre', 'book',
[...])`, `register_setting('demo', 'demo_option')` and asset enqueue calls produce
only generic call rows.

**Candidate (10-20 min).** Read literal registration calls for post type and
taxonomy names (and literal object type relation for taxonomy) as sorted facts on
the enclosing function/file, plus literal `register_setting` option/group facts;
reject dynamic names and non-literal arrays, and do not emit endpoints or table
links that WordPress does not guarantee. Folders: `support/php/wordpress/rules.yaml`,
`support/php/wordpress/example/`.

**Proof sketch.** `register_post_type('book', ['public' => true])` records
`post-type = book`; `register_taxonomy('genre', 'book', [...])` records taxonomy
`genre` for `book`; `register_post_type($name, $args)` and lookalike strings/comments
give nothing; existing generic calls and examples unchanged.

### 10. Admin AJAX and asset hooks (fixture count: 0)

**Gap.** `wp_ajax_demo_save` / `wp_ajax_nopriv_demo_save` hook names are ordinary
`add_action` calls, and `wp_enqueue_script`/`wp_enqueue_style` are plain calls; no
AJAX action or asset fact exists.

**Candidate (10-20 min).** Once gap 1 links literal `add_action` callbacks, mark
literal hook names with the `wp_ajax_` / `wp_ajax_nopriv_` prefix as AJAX action
facts and link their callbacks; read literal `wp_enqueue_script`/`wp_enqueue_style`
handles as asset facts only when literal, with no guessed file paths. Folders:
`support/php/wordpress/rules.yaml`, `support/php/wordpress/example/`.

**Proof sketch.** `add_action('wp_ajax_demo_save', 'demo_save')` records action
`demo_save` and links `demo_save`; `wp_enqueue_script('demo-js', ...)` records
handle `demo-js`; dynamic hook/handle and lookalike strings/comments give nothing;
gap 1 hook links unchanged.

## Open

- No WordPress checkout was available offline, so every frequency is 0 fixture
  count and real-project frequency is **not known**. Run the commands above against
  a real plugin/theme checkout and replace fixture counts before implementation.
- WordPress themes, Gutenberg blocks/`block.json`, `wp_enqueue_*` file resolution,
  multisite, WP-CLI, database `$wpdb` calls and REST schema validation are outside
  this bounded check.
- No program, support rule, generated table or example was changed by this check.
