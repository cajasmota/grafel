# Check: Symfony forms, validation, security and event subscribers

Checked 2026-12-31. This is a bounded depth check, not a full Symfony project
inventory. No Symfony application checkout is available in this offline
workspace and network access is off. The source read is the repository's own
PHP material: `src/languages/php/` (generic extraction, attributes, annotations,
linking), `examples/php-shapes/`, the 150 tracked PHP files under `examples/` and
`support/php/` (`.php`, `.inc`, `.module`, `.install`, `.theme`), and the
existing PHP support folders `support/php/{laravel,drupal,codeigniter}/`. There
is no `support/php/symfony/` folder, and no Symfony-specific PHP rule or example.

**Counting limits.** Every frequency below is a count in those tracked PHP
fixtures, not in a real Symfony project. All Symfony forms below have fixture
count `0`; their project-wide frequency is **not known**. They are listed from
the framework's public API so that the missing areas and their order are clear.
Before a large implementation wave, run the same commands on a real Symfony
checkout and replace the zeroes with project counts. No Symfony checkout was
found in the offline workspace.

## Commands used

```sh
. tools/env.sh
git ls-files | grep -E '^(examples|support/php)/.*\.(php|inc|module|install|theme)$' | wc -l  # 150
git grep -l -F 'Symfony\' -- 'examples/**/*.php' 'support/php/**/*.php' | wc -l             # 0
git grep -h -F '#[' -- 'examples/**/*.php' 'support/php/**/*.php' | wc -l                  # 18 lines (16 non-comment)
git grep -l -F '#[' -- 'examples/**/*.php' 'support/php/**/*.php' | wc -l                  # 6 files
for p in 'extends AbstractType' 'implements FormTypeInterface' 'FormBuilderInterface' \
  'configureOptions' 'Constraints\' 'extends Constraint' 'ConstraintValidator' \
  'extends Voter' 'IsGranted' 'EventSubscriberInterface' 'AsEventListener' \
  'getSubscribedEvents' 'createForm(' 'security.yaml'; do
  printf '%s: ' "$p"; git grep -l -F "$p" -- 'examples/**/*.php' 'support/php/**/*.php' | wc -l
done
# every line above prints 0
git ls-files '*.php' '*.inc' '*.module' '*.install' '*.theme' | xargs grep -l '^namespace ' | wc -l  # 98
git ls-files '*.php' '*.inc' '*.module' '*.install' '*.theme' | xargs grep -l '^use ' | wc -l        # 31
git ls-files '*.php' '*.inc' '*.module' '*.install' '*.theme' | xargs grep -hE '^(abstract )?(class|interface|trait|enum) ' | wc -l  # 359
```

The only YAML `*form*` match in the PHP support examples is Drupal's
`_form: 'Drupal\shop\ShopForm'` entry in
`support/php/drupal/example/sites/all/modules/custom/shop/shop.routing.yml`.
It is a Drupal route default, not a Symfony form type, and is not counted here.

## Counts

### Forms

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Form type class `extends AbstractType` or `implements FormTypeInterface` | 0 | Generic PHP type node only; Symfony base class/interface is external and not resolved as a project link. No form-type role or fact | none (`src/languages/php/` generic only) |
| Form type extension `extends AbstractTypeExtension` (`getExtendedTypes`) | 0 | Generic type and method nodes only; no type-extension fact | none |
| `buildForm(FormBuilderInterface $builder, array $options): void` | 0 | Generic method node and parameter types; no form role, field facts or options | none |
| `configureOptions(OptionsResolver $resolver)` with `setDefaults`, `setRequired`, `setDefined`, `setAllowedTypes` | 0 | Generic method node and calls; external resolver calls are not resolved; no option facts | none |
| `$builder->add('field', TextType::class, [...])`, nested `->add(...)`, `->addEventSubscriber(...)`, `->addEventListener(...)` | 0 | Generic calls only. Literal field names, field type classes, options (`constraints`, `mapped`, `required`, `choices`, `data_class`) and nested fields are not recorded | none |
| `$this->createForm(Type::class, $data, $options)` / `createBuilder(...)` in a controller | 0 | Generic call; no link from controller method to the form type class, and no form submission/validation fact | none |
| Form handling API `handleRequest`, `isSubmitted`, `isValid`, `getData`, `getErrors`, `createView` | 0 | Generic calls; external form API calls stay unresolved; no submitted/invalid/valid facts | none |
| Form events and data transformers: `FormEvents::PRE_SET_DATA`, `PRE_SUBMIT`, `POST_SUBMIT`, `FormEvent`, `DataTransformerInterface`, `->addModelTransformer` | 0 | Generic type/method/call nodes only; no event-listener link, form field fact or transformer link | none |
| Core form type names (`TextType`, `ChoiceType`, `EntityType`, `CollectionType`, `DateType`, `CheckboxType`, etc.) | 0 | No PHP library/type table for Symfony; these names stay external references | none |

### Validation

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Attribute constraints `#[Assert\NotBlank]`, `Length`, `Regex`, `Email`, `Range`, `Choice`, `Valid`, `Type`, `Callback`, `UniqueEntity` on properties, classes or methods | 0 | Generic PHP `attribute` fact with the tail name and raw arguments (`attr(...)`). Field attributes are carried on the enclosing class fact. No target-property constraint fact, no `Symfony\Component\Validator\Constraints` namespace check, no validation group semantics | none (`src/languages/php/` generic attribute fact) |
| Docblock constraints `@Assert\NotBlank`, `@Assert\Length`, `@Assert\GroupSequence` | 0 | Not emitted as a generic `attribute` fact; notes from docblocks are only used by support class rules, and no Symfony class rules exist | none |
| Custom constraint `class X extends Constraint` with `validatedBy()` returning a validator class | 0 | Generic type node and `validatedBy` method node; no constraint-to-validator link and no constraint fact | none |
| Custom validator `class X extends ConstraintValidator` or implements `ConstraintValidatorInterface` with `validate($value, Constraint $constraint)` | 0 | Generic type and method nodes; no validator-to-constraint relation | none |
| Validation calls `ValidatorInterface::validate`, `$validator->validate`, `validateProperty`, and validation groups (`groups: [...]`, `GroupSequence`) | 0 | Generic calls and parameter types; external validator receiver stays unresolved; no validation-call fact or link | none |
| Request payload validation `#[MapRequestPayload]`, `#[MapQueryParameter]` | 0 | Generic PHP attribute fact only; no request-to-validator or validated-parameter relation | none |

### Security

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Voter class `extends Voter` or implements `VoterInterface` with `supports(string $attribute, mixed $subject)` and `voteOnAttribute(...)` | 0 | Generic type and method nodes only; no voter fact, vote attribute fact, or voter-to-decision link | none |
| Vote result constants `Vote::ACCESS_GRANTED`, `ACCESS_DENIED`, `ACCESS_ABSTAIN` | 0 | Generic call/constant expressions are not turned into security facts | none |
| Authorization attribute `#[IsGranted('ROLE_ADMIN')]` or `#[IsGranted(attribute, subject)]` on a controller class or method | 0 | Generic PHP `attribute` fact with the name and raw literal argument; no role/attribute fact and no link to the authorized controller method or route | none |
| Docblock `@Security("...")` annotation | 0 | Not emitted as a generic attribute fact; no Symfony annotation rule exists | none |
| Authorization checks `$this->isGranted(...)`, `$this->denyAccessUnlessGranted(...)`, `AuthorizationCheckerInterface::isGranted(...)` | 0 | Generic call nodes only; no authorization fact or link from the calling method to the voter/role | none |
| Current user access `$this->getUser()`, `#[CurrentUser]`, `UserInterface` parameter/return types | 0 | Generic call/type/attribute nodes only; no current-user fact | none |
| Security config `config/packages/security.yaml`: `security.providers`, `firewalls` (`pattern`, `form_login`, `json_login`, `logout`, `remember_me`, `login_throttling`, `access_token`), `access_control` (`path`, `roles`, `methods`, `allow_if`), `role_hierarchy`, `password_hashers`/`encoders` | 0 | Not read. PHP input names in `rules/inputs.json` are only `*.info.yml`, `*.routing.yml`, `*.services.yml`, and `*.info`; `security.yaml` is ignored as an input and has no facts or nodes | none |
| Security event hooks and service tags (`security.voter`, `kernel.event_listener` for security events, `LoginSuccessEvent`, `AccessDeniedException`) | 0 | Generic type/call nodes where written in PHP; no service YAML tag reading and no security event link | none |

### Event subscribers and listeners

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Subscriber class `implements EventSubscriberInterface` with `public static function getSubscribedEvents(): array` | 0 | Generic type and method nodes; no subscriber fact and no event-to-method links | none |
| Literal subscription shapes: `EventClass::class => 'onEvent'`, `KernelEvents::REQUEST => 'onRequest'`, `EventClass::class => ['onEvent', 10]`, `EventClass::class => [['onFirst', 10], ['onSecond', 0]]` | 0 | Not parsed. Generic return-type `array` only; method names in the returned array are not resolved or linked | none |
| Listener attribute `#[AsEventListener]` (with optional `event`, `method`, `priority`, `dispatcher`) | 0 | Generic PHP `attribute` fact with raw arguments; no listener fact or link to the event | none |
| Service config tags `kernel.event_subscriber` and `kernel.event_listener` in Symfony `services.yaml` | 0 | Not read; Symfony `services.yaml` is not in the PHP input names. Drupal's `.services.yml` reader is Drupal-specific and not configured for Symfony | none |
| Custom event class `class FooEvent extends Event` and event dispatch `$dispatcher->dispatch(new FooEvent(), FooEvent::class)` / `EventDispatcherInterface::dispatch(...)` | 0 | Generic `CREATES` link for a literal project event class in `new FooEvent()`, and generic call node; no event node, no dispatch-to-subscriber/listener link, and external dispatcher calls stay unresolved | none |
| Kernel event constants `KernelEvents::REQUEST`, `CONTROLLER`, `RESPONSE`, `EXCEPTION`, `TERMINATE` | 0 | Constants are not mapped to subscriber methods or dispatch sites | none |

### Covered generic PHP forms and support folders

These are the existing generic PHP forms that Symfony code partially reaches. They
are not Symfony support; the support folder column names the existing owner.

| Generic PHP form | Count in tracked PHP fixtures | Current coverage | Support folder |
|---|---:|---|---|
| PHP file / namespace / `use` import extraction | 150 files, 98 with namespace, 31 with `use` | File, namespace, project type/function imports and external imports (`outside ext:...`) | none (core PHP `src/languages/php/`) |
| Class, interface, trait and enum declarations with `extends`/`implements` between project types | 359 declaration lines (304 classes, 6 interfaces, 48 traits, 1 enum); 36 files with `extends` | Type nodes and project `EXTENDS`/`IMPLEMENTS` links | none (core PHP) |
| Method and function declarations with native parameter/return types | all tracked PHP fixtures | Function nodes, `return-type` facts, parameter type text | none (core PHP) |
| PHP 8 attributes `#[...]` on class/method/property/parameter | 16 non-comment attribute lines in 6 files | One generic `attribute` fact per class/method (fields folded into enclosing class fact) with tail name and raw arguments | none (core PHP) |
| Calls, `new` and literal callables between project symbols | all tracked PHP fixtures | `CALLS`/`CREATES` to resolved project nodes; unknown/external receivers stay unresolved or outside | none (core PHP) |
| PHPUnit test groups and test entry facts | `examples/php-test-groups/` | Generic PHP test entry/group facts; no Symfony test helpers | none (core PHP; Laravel/Drupal/CodeIgniter rules are separate folders) |
| Drupal route `_form` YAML default | 1 Drupal routing entry | Emits Drupal route/`route-yaml` facts, not a Symfony form class or field | `support/php/drupal/` (not Symfony) |

Fixture coverage totals: **0** Symfony form types, **0** constraints,
**0** constraint validators, **0** voters, **0** security config files read,
**0** event subscribers, and **0** event listeners in the tracked PHP fixtures.
The graph contains generic PHP type/method/attribute facts for any such PHP
source if added, but no Symfony role, form field, constraint, voter, security
rule, or subscriber relation.

## Ranked gaps

**Ranking rule.** Every missing form has fixture frequency `0`, so order is by
expected blast radius and dependency in a real Symfony application, not by a
measured project count: form declarations and fields first (the largest shared
surface), then validation, then authorization/security, then event subscribers.
Replace this order after counting a real Symfony checkout. Each candidate is
bounded to literal names and literals; dynamic values and unresolved framework
names must stay unknown, never guessed.

1. **Form type declarations and form field facts** — fixture frequency: 0.
   **Gap:** `extends AbstractType`/`implements FormTypeInterface`, `buildForm`,
   and literal `$builder->add('field', Type::class, [...])` produce no form
   node, field fact or type link.
   **Bounded candidate (10-20 min):** add `support/php/symfony/forms/` with
   `about.yaml`, `rules.yaml`, `example/`. Emit a form-type fact on classes
   extending/implementing the Symfony form type base (by imported/full type
   name only, not a similarly named project class), record each literal
   `->add('name', Type::class)` field as a sorted field fact on the form type,
   and link `$this->createForm(MyType::class)` to the form type when known.
   Reuse generic PHP class/method/attribute extraction; do not guess dynamic
   field names, variable types or unknown option values.
   **Proof sketch:** input `class UserType extends AbstractType { public function
   buildForm(FormBuilderInterface $b, array $o): void { $b->add('email',
   EmailType::class, ['required' => true]); } }` and a controller
   `$this->createForm(UserType::class)` -> type fact `form` on `UserType`,
   field fact `email` (type `EmailType`) and a call/relation from the controller
   method to `UserType`; a class `UserType` with no Symfony base/import gives no
   form fact; `$b->add($name, $type)` gives no field fact or guessed type;
   existing generic PHP calls/attributes stay unchanged. Folders:
   `support/php/symfony/forms/`, `src/languages/php/` only if a new fact hook is
   needed, `support/php/symfony/forms/example/`. Run `python3 tools/examples.py`
   and `$BLOOD check`.

2. **Validation constraints on properties and methods** — fixture frequency: 0.
   **Gap:** `#[Assert\NotBlank]`, `Length`, `Regex`, `Email`, `Choice`, `Range`,
   `Valid`, `UniqueEntity` become one generic tail-name `attribute` fact on the
   class/method; the target property, constraint namespace and literal
   arguments are not represented as constraint facts. Docblock `@Assert\...`
   produces nothing.
   **Bounded candidate (10-20 min):** in
   `support/php/symfony/validation/`, match imported or full
   `Symfony\Component\Validator\Constraints\*` attributes on a project property
   (and class/method for class-level constraints), emit a sorted constraint fact
   naming the property and constraint tail, with only literal scalar/array
   arguments retained. Ignore unrelated `Assert` namespaces and lookalike
   attributes; docblock `@Assert` handling is optional and only with an explicit
   import/gate, otherwise leave unknown.
   **Proof sketch:** input `use Symfony\Component\Validator\Constraints as
   Assert; class User { #[Assert\NotBlank] #[Assert\Length(min: 3)] public
   string $name; }` -> facts `constraint = name:NotBlank;name:Length(min=3)` (or
   the chosen existing fact form) on `User`; a class with
   `#[Other\NotBlank]` and a string `'#[Assert\NotBlank]'` gives none; dynamic
   argument values keep the constraint name without a guessed value; existing
   generic `attribute` facts and all examples stay unchanged. Folders:
   `support/php/symfony/validation/`, `support/php/symfony/validation/example/`.

3. **Custom constraints and constraint validators** — fixture frequency: 0.
   **Gap:** `class X extends Constraint` with `validatedBy()` and `class Y
   extends ConstraintValidator` with `validate(...)` are only generic type/method
   nodes; there is no link from a constraint to its validator or from a
   constrained property to the custom constraint.
   **Bounded candidate (10-20 min):** in the same
   `support/php/symfony/validation/` folder, link a project constraint's literal
   `validatedBy()` return class to its `validate` method when the class is a
   project class; link custom constraint use on a property to the constraint
   type. Do not link a validator from an ambiguous return, variable return or
   missing class.
   **Proof sketch:** input `class AppConstraint extends Constraint { public
   function validatedBy(): string { return AppValidator::class; } }` and
   `class AppValidator extends ConstraintValidator { public function
   validate($value, Constraint $constraint): void {} }` -> the constraint type
   links to `AppValidator.validate` (using the existing link kind for a
   declaration relation); `validatedBy()` with `return $name;` or a missing
   class gives no link; a plain class extending a same-named project class is
   not a Symfony constraint without the Symfony base/import; existing PHP
   links stay unchanged. Folders:
   `support/php/symfony/validation/`, `support/php/symfony/validation/example/`.

4. **Security voters and authorization attributes** — fixture frequency: 0.
   **Gap:** `extends Voter`/`implements VoterInterface` with `supports` and
   `voteOnAttribute`, `#[IsGranted('ROLE_ADMIN')]`, and
   `$this->denyAccessUnlessGranted(...)`/`$this->isGranted(...)` produce no
   voter or authorization facts and no authorized-controller relation.
   **Bounded candidate (10-20 min):** add `support/php/symfony/security/`.
   Emit a voter fact on project classes extending/implementing Symfony's voter
   base by import/full name; record literal `supports`/`voteOnAttribute`
   attribute strings only when literal; record literal `#[IsGranted('ROLE_...')]`
   on a controller class/method as a security fact naming the role/attribute and
   keep a link only when the controller node is known; record literal
   `denyAccessUnlessGranted('ROLE_...')` calls similarly. Dynamic/null literals
   and unknown classes stay unresolved.
   **Proof sketch:** input `#[IsGranted('ROLE_ADMIN')] class AdminController {
   public function index() { $this->denyAccessUnlessGranted('ROLE_USER'); } }`
   and `class PostVoter extends Voter { protected function supports(string
   $attribute, mixed $subject): bool { return $attribute === 'EDIT'; } protected
   function voteOnAttribute(string $attribute, mixed $subject, TokenInterface
   $token): bool { return true; } }` -> voter fact on `PostVoter`, literal
   `ROLE_ADMIN` and `ROLE_USER` facts on the controller/method; a class named
   `Voter` without Symfony base/import is not a voter; `#[IsGranted($role)]` and
   `denyAccessUnlessGranted($name)` give no guessed role; existing generic
   attributes/calls stay unchanged. Folders:
   `support/php/symfony/security/`, `support/php/symfony/security/example/`.

5. **Symfony `security.yaml` config facts** — fixture frequency: 0.
   **Gap:** `config/packages/security.yaml` is not an input file, so firewalls,
   `access_control` rules, providers, role hierarchy and password hashers are
   invisible.
   **Bounded candidate (10-20 min):** add a small PHP/Symfony YAML reader under
   `support/php/symfony/security/` (or the existing PHP YAML route/service
   reader pattern, gated to `security.yaml`) that emits sorted facts for literal
   top-level `providers`, `firewalls` names/patterns, `access_control`
   `path`/`roles`/`methods`, `role_hierarchy` pairs, `password_hashers` and
   `logout`/`form_login`/`json_login` switches. Record only literal values;
   dynamic null values, `allow_if` expressions and unknown keys are not guessed.
   Do not create route/endpoint nodes until Symfony routing exists.
   **Proof sketch:** input `security: { providers: { users: { entity: { class:
   App\Entity\User, property: email } } }, firewalls: { main: { pattern: ^/,
   form_login: { login_path: /login } } }, access_control: [{ path: ^/admin,
   roles: [ROLE_ADMIN] }], role_hierarchy: { ROLE_ADMIN: ROLE_USER } }` -> facts
   listing provider `users`, firewall `main` pattern `^/`, access rule
   `^/admin ROLE_ADMIN`, hierarchy `ROLE_ADMIN -> ROLE_USER`; an unrelated
   `security.yaml` with unknown shape, a non-literal expression and a plain
   project `security.php` give none; no existing graph lines change. Folders:
   `support/php/symfony/security/`, `rules/inputs.json`,
   `support/php/symfony/security/example/`.

6. **Event subscribers and listener attributes** — fixture frequency: 0.
   **Gap:** `implements EventSubscriberInterface` with
   `getSubscribedEvents(): array` and `#[AsEventListener]` create no subscriber
   or listener facts, and literal event-class => method arrays are not joined to
   subscriber methods.
   **Bounded candidate (10-20 min):** add `support/php/symfony/events/`.
   For a project class implementing Symfony's `EventSubscriberInterface` (by
   import/full name), parse only literal string/class-constant keys and method
   names in `getSubscribedEvents`, including `[method, priority]` and lists of
   pairs, and emit sorted subscriber facts plus links to project event classes
   and subscriber methods. For `#[AsEventListener]`, emit a listener fact with
   literal `event`/`method`/`priority` arguments; unresolved event constants or
   dynamic arrays stay unlinked.
   **Proof sketch:** input `class AuditSubscriber implements
   EventSubscriberInterface { public static function getSubscribedEvents():
   array { return [KernelEvents::REQUEST => ['onRequest', 10], OrderPlaced::class
   => 'onOrder']; } public function onRequest(RequestEvent $e): void {} public
   function onOrder(OrderPlaced $e): void {} }` -> subscriber facts
   `REQUEST -> onRequest(10)` and `OrderPlaced -> onOrder`, with links to
   `onRequest`/`onOrder` and `OrderPlaced` when project nodes exist; a plain
   class with `getSubscribedEvents` and no Symfony interface gives no subscriber
   fact; `return [$event => $method];` gives no guessed event/method link; a
   dynamic `#[AsEventListener(event: $event)]` keeps only a listener fact with
   no guessed event. Folders: `support/php/symfony/events/`,
   `support/php/symfony/events/example/`.

7. **Form validation/submission chain and event dispatch edges** — fixture frequency: 0.
   **Gap:** controller `$this->createForm(...)`, `handleRequest`, `isSubmitted`,
   `isValid`, `getData` chains and `EventDispatcherInterface::dispatch(...)` /
   `$dispatcher->dispatch(...)` are generic calls with no form submission or
   dispatch/subscriber relation.
   **Bounded candidate (10-20 min):** after gaps 1-2, link a literal
   `createForm(MyType::class)` call to the form type, and record literal
   `handleRequest`/`isSubmitted`/`isValid` calls as bounded form-lifecycle facts
   on the calling controller method without guessing validation outcomes. After
   gap 6, link a literal project event value in `dispatch(new FooEvent(),
   FooEvent::class)` to matching subscribers/listeners when present. External
   framework receivers or dynamic event names emit nothing.
   **Proof sketch:** input `$form = $this->createForm(OrderType::class);
   $form->handleRequest($request); if ($form->isSubmitted() && $form->isValid())
   { ... }` -> relation from the controller method to `OrderType` and
   form-lifecycle facts `handleRequest`, `isSubmitted`, `isValid`; with
   `$dispatcher->dispatch(new OrderPlaced(), OrderPlaced::class)` and an
   `OrderPlaced` subscriber, a dispatch edge to the subscriber method appears;
   `createForm($type)` and `$dispatcher->dispatch($event)` give no guessed
   target; existing `CALLS`/`CREATES` links and all examples stay unchanged.
   Folders: `support/php/symfony/forms/`, `support/php/symfony/events/`,
   `support/php/symfony/forms/example/`, `support/php/symfony/events/example/`.

## Open

- No representative Symfony project was available in the workspace, so every
  Symfony frequency above is a fixture count `0` and project frequency is not
  known. Re-run the commands on a real checkout before treating the ranking as
  measured; the candidate tasks are still bounded by literal names and have
  proof sketches, but their real-use priority may change.
- Symfony routing, DI/services, Doctrine, Messenger and Twig are outside this
  check (separate Symfony depth checks); this check did not change any program,
  support rule, generated table or example.
