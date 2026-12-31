# ASP.NET Core Razor, Blazor and MVC views depth check

Checked 2026-12-31 against the public `dotnet/eShop` sample at `f75cb1d`
(547 `.cs` files, 40 `.razor` files, 18 `.cshtml` files). Counts are source
occurrences from that one public checkout; no private repository name or path is
used. This is a bounded single-sample check, not a survey of all ASP.NET Core
views. "Graph output" is absent here because `.razor` and `.cshtml` are not in
`rules/endings.json` and no reader in `src/` matches either ending, so the 58
view/component files currently produce no nodes, facts or links.

Current web support: `support/csharp/web/aspnet/` covers MVC controller routes
and conventional actions, `support/csharp/web/minimal-api/` covers minimal API
routes, and `support/csharp/web/identity/` covers Identity tables. None of these
covers a Razor/Blazor form, view model, partial, component or view route.

## Commands used

```sh
. tools/env.sh
E=<public eShop checkout at f75cb1d>
OUT=<temporary index folder>
GRAFEL_METRICS=0 ./grafel index "$E" "$OUT/eshop"

# Scope
git -C "$E" ls-files '*.razor' | wc -l                         # 40
git -C "$E" ls-files '*.cshtml' | wc -l                        # 18
git -C "$E" ls-files '*.cshtml' | cut -d/ -f1-2 | sort -u | wc -l  # 1 project (Identity.API)
git -C "$E" ls-files '*.razor' | cut -d/ -f1-2 | sort -u | wc -l   # 4 projects
grep -c -E '\.cshtml|\.razor' rules/endings.json               # 0

# MVC .cshtml
for p in '@model[[:space:]]' '<form([[:space:]>]|$)' '<input([[:space:]>]|$)' \
         '<partial[[:space:]]' '@section[[:space:]]' '@addTagHelper' '@page([[:space:]]|$)'; do
  printf '%-28s ' "$p"
  git -C "$E" grep -nE "$p" -- '*.cshtml' | wc -l
  git -C "$E" grep -lE "$p" -- '*.cshtml' | wc -l
done
# @model 11 lines/11 files; <form> 6/6; <input> 15/7; <partial> 8/4;
# @section 1/1; @addTagHelper 1/1; @page 0/0
for p in 'asp-for' 'asp-action' 'asp-validation-for' 'asp-validation-summary' 'asp-route'; do
  printf '%-24s ' "$p"
  git -C "$E" grep -nE "$p=" -- '*.cshtml' | wc -l
done
# 15, 5, 2, 1, 1 = 24 tag-helper attributes
git -C "$E" grep -lE 'asp-(for|action|validation-for|validation-summary|route)=' -- '*.cshtml' | wc -l  # 7 files
git -C "$E" grep -nE 'asp-action="[^@{]' -- '*.cshtml' | wc -l               # 5 literal targets
git -C "$E" grep -lE 'asp-action="[^@{]' -- '*.cshtml' | wc -l               # 5 files
git -C "$E" grep -nE 'asp-route="Login"' -- '*.cshtml' | wc -l               # 1
git -C "$E" grep -oE '<partial[[:space:]]+name="[^"]+"' -- '*.cshtml' | sort -u | wc -l  # 2 distinct partials
git -C "$E" ls-files '*.cshtml' | grep -E '(_Layout|_ViewStart)\.cshtml$' | wc -l  # 2 layout files
git -C "$E" grep -nE 'AddRazorPages|MapRazorPages' -- '*.cs' | wc -l         # 0
git -C "$E" grep -nE '\[ValidateAntiForgeryToken\b' -- '*.cs' | wc -l       # 6 lines
git -C "$E" grep -lE '\[ValidateAntiForgeryToken\b' -- '*.cs' | wc -l       # 4 files
git -C "$E" grep -nE 'return[[:space:]]+View[[:space:]]*\(' -- '*.cs' | wc -l  # 20 lines
git -C "$E" grep -lE 'return[[:space:]]+View[[:space:]]*\(' -- '*.cs' | wc -l  # 6 controller files
git -C "$E" grep -nE 'return[[:space:]]+View[[:space:]]*\("' -- '*.cs' | wc -l # 14 literal view names

# Blazor .razor
git -C "$E" grep -nE '@page[[:space:]]+"' -- '*.razor' | wc -l             # 13 directives
git -C "$E" grep -lE '@page[[:space:]]+"' -- '*.razor' | wc -l             # 13 files
git -C "$E" grep -lE '@page[[:space:]]+"' -- '*.razor' | cut -d/ -f2 | sort | uniq -c  # 7 WebApp, 4 WebhookClient, 2 HybridApp
# A plain '@page' grep gives 14 because it also matches @pageIndex in Catalog.razor
for p in '<form([[:space:]>]|$)' '<EditForm([[:space:]>]|$)' '<InputText' \
         '<ValidationMessage' '<ValidationSummary' '<DataAnnotationsValidator' \
         '<AntiforgeryToken' '<AuthorizeView' '<RouteView' '<Router' '<QuickGrid' '<NavLink'; do
  printf '%-28s ' "$p"
  git -C "$E" grep -nE "$p" -- '*.razor' | wc -l
  git -C "$E" grep -lE "$p" -- '*.razor' | wc -l
done
# <form> 8/7; <EditForm> 1/1; <InputText> 5/1; <ValidationMessage> 5/1;
# <ValidationSummary> 1/1; <DataAnnotationsValidator> 1/1;
# <AntiforgeryToken> 4/4; <AuthorizeView> 3/3; <RouteView> 3/3;
# <Router> 3/3; <QuickGrid> 2/2; <NavLink> 1/1
git -C "$E" grep -lE '<(form|EditForm)([[:space:]>]|$)' -- '*.razor' | wc -l  # 8 form files (9 form elements)
for p in '@onsubmit' '@formname' '@bind' '@rendermode' '@attribute[[:space:]]+\[Authorize' '@code'; do
  printf '%-32s ' "$p"
  git -C "$E" grep -nE "$p" -- '*.razor' | wc -l
  git -C "$E" grep -lE "$p" -- '*.razor' | wc -l
done
# @onsubmit 5/5; @formname 3/3; @bind 7/3; @rendermode 4/3;
# @attribute [Authorize] 5/5; @code 23/23
git -C "$E" grep -nE '@inject' -- '*.razor' | grep -v '@\*' | wc -l         # 44 lines
git -C "$E" grep -lE '@inject' -- '*.razor' | wc -l                          # 20 files
git -C "$E" grep -nE '@using' -- '*.razor' | grep -v '@\*' | wc -l          # 63 lines
git -C "$E" grep -lE '@using' -- '*.razor' | while read -r f; do
  git -C "$E" grep -E '@using' "$f" | grep -vq '@\*' && echo "$f"
done | wc -l                                                                 # 20 files
git -C "$E" grep -lE '<[A-Z][A-Za-z0-9]*[[:space:]>]' -- '*.razor' | wc -l   # 29 files with capitalized component tags

# Covered adjacent graph counts (same index as check-csharp-aspnet-depth.md)
grep -RIlE 'class [A-Za-z0-9_]+Controller\s*:\s*Controller(Base)?\b' \
  "$E/src" --include='*.cs' | wc -l                                     # 7 controller classes
sqlite3 "$OUT/eshop/graph.db" "
select 'controller_nodes', count(*) from node
  where kind=7 and extra='aspnet-conventional-endpoint'
union all select 'minimal_nodes', count(*) from node
  where kind=7 and extra='aspnet-minimal-api'
union all select 'minimal_links', count(*) from link l join node d on d.id=l.dst
  where l.kind=4 and d.kind=7 and d.extra='aspnet-minimal-api'
union all select 'aspnet_tables', count(*) from node
  where kind=9 and name like 'AspNet%';
" # controller_nodes 19, minimal_nodes 30, minimal_links 31, aspnet_tables 7
```

## Counts

### MVC views and Razor Pages (`.cshtml`)

| Form | Frequency in sample | Current support folder | Current coverage |
|---|---:|---|---|
| MVC `.cshtml` view files | 18 files in 1 project (`Identity.API`) | none | Not indexed; no `.cshtml` reader |
| `@model` view model directives | 11 in 11 files | none | Missing; no view-to-model fact |
| MVC `<form>` tags | 6 in 6 files (`Login`, `Logout`, `Consent/Index`, `UserCodeCapture`, `UserCodeConfirmation`, `Grants/Index`) | none | Missing; no form node or link |
| Tag helper attributes (`asp-*`) | 24 in 7 files: `asp-for` 15, `asp-action` 5, `asp-validation-for` 2, `asp-validation-summary` 1, `asp-route` 1 | none | Missing; no tag-helper facts |
| Literal `asp-action` targets | 5 forms in 5 files (`Logout`, `Index`, `UserCodeCapture`, `Callback`, `Revoke`) | none | Missing; no view-to-controller-action link |
| Named route `asp-route="Login"` | 1 form (`Account/Login`) | none | Missing; route-name link not recorded |
| `<partial name="...">` includes | 8 in 4 views, 2 distinct partials (`_ValidationSummary`, `_ScopeListItem`) | none | Missing; partial files are not linked |
| MVC `<input>` tags | 15 in 7 views | none | Missing |
| Layout/section forms | 1 `@section`, 1 `@addTagHelper`, 2 layout files (`_Layout.cshtml`, `_ViewStart.cshtml`) | none | Missing |
| `[ValidateAntiForgeryToken]` controller attributes | 6 in 4 controller files | none (`support/csharp/web/aspnet/` covers routes only) | Missing; anti-forgery guard not attached to actions |
| `return View(...)` controller results | 20 in 6 controller files; 14 have a literal view name | `support/csharp/web/aspnet/` partial (controller actions/routes only) | Missing; no action-to-view link |
| Razor Pages (`@page` in `.cshtml` + PageModel) | 0; 0 `AddRazorPages`, 0 `MapRazorPages` | none | Not observed in this sample |

### Blazor components and pages (`.razor`)

| Form | Frequency in sample | Current support folder | Current coverage |
|---|---:|---|---|
| `.razor` component files | 40 files across 4 projects | none | Not indexed; no `.razor` reader |
| Blazor `@page` route directives | 13 in 13 files across 3 apps (7 `WebApp`, 4 `WebhookClient`, 2 `HybridApp`) | none | Missing; no component route node |
| Blazor `<form>` tags | 8 in 7 files (plus `<EditForm>` in `Checkout.razor`, so 8 form-element files) | none | Missing |
| Blazor `<EditForm>` | 1 in 1 file (`WebApp/Components/Pages/Checkout/Checkout.razor`) | none | Missing |
| All Blazor form elements | 9 in 8 files (8 `<form>`, 1 `<EditForm>`) | none | Missing; no form inventory |
| `<InputText>` bound inputs | 5 in 1 file (`Checkout.razor`) | none | Missing; no field count or binding |
| `<ValidationMessage>` | 5 in 1 file | none | Missing |
| `<ValidationSummary>` / `<DataAnnotationsValidator>` | 1 / 1 in `Checkout.razor` | none | Missing |
| `<AntiforgeryToken>` | 4 in 4 files | none | Missing; no anti-forgery form fact |
| Form event/binding attributes (`@onsubmit`, `@formname`, `@bind`) | 5 in 5 files / 3 in 3 files / 7 in 3 files | none | Missing; no event-handler or binding links |
| Component auth markers (`@attribute [Authorize]`, `<AuthorizeView>`) | 5 in 5 files / 3 in 3 files | none (`support/csharp/web/identity/` covers tables only) | Missing |
| Render mode and routing (`@rendermode`, `<RouteView>`, `<Router>`) | 4 in 3 files / 3 in 3 files / 3 in 3 files | none | Missing |
| Component widgets (`<QuickGrid>`, `<NavLink>`, capitalized component tags) | 2 / 1; capitalized tags in 29 files | none | Missing; no component-to-component links |
| `@inject` / `@code` / `@using` directives | 44 in 20 files / 23 in 23 files / 63 in 20 files | none | Missing; Razor code blocks are not C# functions |

### Covered adjacent forms, no view gap

| Area | Covered form | Frequency in sample | Support folder |
|---|---|---:|---|
| MVC controller routes | Conventional controller actions addressed by `MapDefaultControllerRoute` | 7 controller classes, 19 actions -> 19 endpoint nodes | `support/csharp/web/aspnet/` |
| Minimal APIs | `MapGroup` / `Map*` / `MapMethods` endpoints and handler links | 31 route calls -> 30 endpoint nodes, 31 `IMPLEMENTS` links | `support/csharp/web/minimal-api/` |
| Identity persistence | `IdentityDbContext` shared tables | 7 `AspNet*` table nodes | `support/csharp/web/identity/` |

## Ranked gaps

Ranked by frequency in this sample and breadth across the view family. Each
candidate is one bounded task with a proof sketch; no rules or code were changed.

| Rank | Area | Missing form and frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | Blazor forms | 9 form elements in 8 `.razor` files (8 `<form>`, 1 `<EditForm>`); 5 `<InputText>`, 5 `<ValidationMessage>`, 1 `<ValidationSummary>`, 1 `<DataAnnotationsValidator>`, 4 `<AntiforgeryToken>`, 5 `@onsubmit`, 3 `@formname`, 7 `@bind` | none | **Blazor form inventory.** Read `.razor` as a document; emit one component/page node per file and one form fact/node per literal `<form>` or `<EditForm>` with file, line, form name/action/method, input and validation counts, and literal `@onsubmit` handler name only when unambiguous. New folder `support/csharp/web/razor/` and reader `src/documents/razor/razor_forms.blood`. | Example with `Checkout.razor` (`@page "/checkout"`, `<EditForm FormName="checkout" OnSubmit="@HandleSubmitAsync">`, two `<InputText @bind-Value=...>`, two `<ValidationMessage>`, `<DataAnnotationsValidator>`, `<ValidationSummary>`) and `UserMenu.razor` (`<form method="post" action="logout" @formname="logout">` with `<AntiforgeryToken>`). Output: 2 form nodes, 2 input bindings, 2 validation messages, form name `checkout` and action `logout`; Razor comment `@* <form> *@` and a text/JS string containing `<form>` are ignored; dynamic `action="@Model.Url"` and an unresolvable handler give no link. Run the new support example and `python3 tools/examples.py --edit` against a fresh index. |
| 2 | MVC view forms | 6 `<form>` tags in 6 `.cshtml` views; 24 tag-helper attributes (`asp-for` 15, `asp-action` 5, `asp-validation-for` 2, `asp-validation-summary` 1, `asp-route` 1); 8 `<partial>` includes; 11 `@model`; 15 `<input>` | none | **MVC view and Tag Helper inventory.** Read `.cshtml` as a document; emit view and form facts, literal `asp-action`/`asp-route`/`asp-for`/validation attributes, and link literal `asp-action` to the matching controller action and literal `<partial name>` to the partial view file when unambiguous. Extend `support/csharp/web/razor/` with the MVC example. | Example with `Views/Account/Logout.cshtml` (`<form asp-action="Logout">`, `@model LogoutViewModel`, two `asp-for`), `Views/Account/Login.cshtml` (`<form asp-route="Login">`, `asp-validation-for`), and `Views/Shared/_ValidationSummary.cshtml` (`asp-validation-summary` plus `<partial name="_ValidationSummary" />` in Login). Output: 2 form nodes, field/validation counts, `Logout` form linked to `AccountController.Logout`, `_ValidationSummary` partial linked; the `asp-route` form has a named route fact but no guessed action; HTML comment and JS string `<form>` ignored; dynamic `asp-action="@Model.Target"` gives no link. Compare fresh and edited index. |
| 3 | Blazor routes and components | 13 `@page` directives in 13 components; 3 `<RouteView>`, 3 `<Router>`, 1 `<NavLink>`, 4 `@rendermode`, 5 component `[Authorize]`, 3 `<AuthorizeView>`, 2 `<QuickGrid>` | none | **Blazor page routes and component usage.** Emit a page/component node per `.razor` file with literal `@page` route and auth marker, record `@rendermode`, and link a capitalized child component tag to its `.razor` component when the name resolves uniquely. Add these forms to `support/csharp/web/razor/` example. | Example with `@page "/checkout"`, `@attribute [Authorize]`, `@rendermode InteractiveServer`, `<AuthorizeView>`, `<QuickGrid>`, and `<CatalogSearch BrandId="@BrandId" />`, alongside `CatalogSearch.razor`. Output: page route `/checkout`, auth and render-mode facts, `Checkout -> CatalogSearch` component link; `@* @page "/commented" *@` and `@pageIndex` are not routes; `@page "@Model.Route"` and an unknown component name give no route/node link. Compare fresh and edited index. |
| 4 | MVC controller-to-view links and anti-forgery | 20 `return View(...)` results in 6 controller files (14 literal view names); 6 `[ValidateAntiForgeryToken]` attributes in 4 files; 2 `UseAntiforgery()` calls | `support/csharp/web/aspnet/` partial (controller endpoint nodes only) | **Controller action to view target.** Link a controller action's `return View()`/`return View("Literal")` to the matching `.cshtml` view by controller/action convention or literal name; attach `[ValidateAntiForgeryToken]` as an action guard. Keep this slice to literal results and the convention fallback; dynamic view names stay unresolved. | Example with `AccountController.Logout` returning `View("LoggedOut", vm)` and `Views/Account/LoggedOut.cshtml`, `HomeController.Index` returning `View(model)` and `Views/Home/Index.cshtml`, and an attributed POST action. Output: `Logout -> Views/Account/LoggedOut.cshtml`, `Index -> Views/Home/Index.cshtml`, and the POST action carries the anti-forgery guard; `return View("Missing")` gives no link; `return View(dynamicName)` gives no link; an unrelated `[ValidateAntiForgeryToken]` on a helper gives no guard. Compare fresh and edited index. |
| 5 | Razor Pages | 0 `@page` views and 0 `AddRazorPages`/`MapRazorPages` in this sample; real frequency not known | none | **Razor Pages route/page-model slice (deferred until a project uses it).** Treat `.cshtml` `@page` as a page route and link its `.cshtml.cs` `PageModel` handlers (`OnGet`, `OnPost*`) and `asp-page-handler` literals; do not create a Razor Page for an MVC view without `@page`. | Example `Pages/Orders.cshtml` with `@page "/orders"`, `@model OrdersModel`, and a form with `asp-page-handler="Delete"`, plus `Orders.cshtml.cs` with `OnGetAsync`/`OnPostDeleteAsync`. Output: page route `/orders`, page model link, handler links for `OnGetAsync` and `OnPostDeleteAsync`; MVC view with `@model` and no `@page` gives no page route; dynamic `@page "@Model.Path"` gives no route. Run only after a real project or bounded support example carries this form. |

## Open

- Only one public C# sample was checked (`f75cb1d`); no second view-heavy repository
  was compared, so frequencies are bounded to this sample. The source counts were
  re-run against the local corpus copy; adjacent graph counts come from the same
  index as `docs/plan/check-csharp-aspnet-depth.md`. Razor Pages are absent,
  and Blazor Hybrid uses only 2 `.razor` pages here. `@page` is 13 directives in
  13 files: a naive `@page` grep gives 14 because it also matches the
  `@pageIndex` expression in `Catalog.razor`; the sibling
  `docs/plan/check-csharp-aspnet-depth.md` records 14, so its count includes that
  lookalike and needs that correction when it is next edited.
- `.razor` and `.cshtml` are currently outside `rules/endings.json`; no graph counts
  exist for these 58 files until a document reader adds them. The counts above are
  source counts, not graph output.
- The sample has no `ViewComponent`, `PartialView(...)`, `EditForm` nested in a
  `<form>`, or Blazor `InputSelect`/`InputNumber` forms; their real frequency is not
  known. Those forms should be added only with a real example, not guessed.
- A shared `.razor`/`.cshtml` document reader may serve both view families, but the
  form models differ (Tag Helpers and `@model` versus `EditForm`/`InputText` and
  component handlers); candidate 1 and candidate 2 remain separate bounded tasks.
