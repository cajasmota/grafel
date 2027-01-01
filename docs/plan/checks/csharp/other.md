# Depth check: C# Identity, System.Text.Json, tests and cloud SDKs

Checked 2026-12-31. Scope: one public .NET sample repository, eShop at `f75cb1d` (547 `.cs` files; 557 files indexed). Counts below are from source (`git grep`/reading) and from `./grafel index` on that checkout. "Found" means a graph node, fact or link in `graph.db`, not a source occurrence.

## Commands (every number)

```sh
. tools/env.sh
E=<public eShop checkout at f75cb1d>       # 547 .cs files
OUT=<temporary index folder>
GRAFEL_METRICS=0 ./grafel index "$E" "$OUT/eshop"   # 557 files, 2074 functions, 2417 calls
git -C "$E" ls-files '*.cs' | wc -l                  # 547
```
Counts were taken by reading the hits of these source patterns (the same patterns were run over `git ls-files '*.cs'`):
```sh
# Identity
git -C "$E" grep -nE 'IdentityDbContext|AddIdentity|UserManager|SignInManager|IdentityUser|\[Authorize|\[AllowAnonymous' -- '*.cs'
git -C "$E" grep -nE '(userManager|_userManager)\.[A-Za-z]+' -- '*.cs'       # 14 method calls + 3 property checks
git -C "$E" grep -nE '(signInManager|_signInManager)\.[A-Za-z]+' -- '*.cs'   # 5 method calls

# System.Text.Json
git -C "$E" grep -nE 'System\.Text\.Json|JsonSerializer\.|JsonSerializerContext|JsonPropertyName|JsonIgnore|JsonConverter|JsonSerializerOptions|JsonNamingPolicy|JsonSerializerDefaults|JsonNode|JsonDocument|JsonElement|JsonSerializable' -- '*.cs'

# xUnit / NUnit
git -C "$E" grep -nE 'xunit|Xunit|nunit|NUnit|MSTest' -- '*.csproj' '*.props' '*.cs'
git -C "$E" grep -nE '\[Fact\]|\[Theory\]|\[InlineData|Assert\.' -- 'tests/*FunctionalTests/*.cs'

# Azure / AWS
git -C "$E" grep -niE 'Azure|AWS|Amazon' -- '*.cs' '*.csproj' '*.props'
```
Graph counts used:
```sh
sqlite3 "$OUT/eshop/graph.db" "select count(*) from node where kind=9 and extra='aspnet-identity-tables';"  # 7
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like 'ext:System.Text.Json.JsonSerializer.%';"  # 37
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name='ext:JsonSerializerContext';"  # 5
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like 'ext:Xunit.Assert.%';"  # 53
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and (o.name like '%Azure%' or o.name like '%Amazon%' or o.name like '%AWSSDK%');"  # 0
```

## Counts

### ASP.NET Identity

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| `class X : IdentityDbContext<T>` (or non-generic `IdentityDbContext`) | 1 context | `support/csharp/web/identity/` (`rules.yaml`) | Covered: all 7 `AspNet*` shared table nodes and `MAPS_TO` links found (7/7). |
| `IdentityUser` subclass | 1 | generic C# base link; no Identity rule | Covered generically: `ApplicationUser -EXTENDS-> outside ext:IdentityUser` (1/1). |
| `AddIdentity<TUser, TRole>()` registration | 1 call | none | Only a generic outside call; no Identity registration rule or fact. |
| `UserManager<T>` members | 14 method calls + 3 property checks; 9 type mentions | none (identity folder has no `library.yaml`) | Missing as typed calls: 0 `UserManager` outside call links in graph. |
| `SignInManager<T>` members | 5 method calls; 7 mentions (1 is a comment) | none | Missing as typed calls: 0 `SignInManager` outside call links in graph. |
| `[Authorize]` / `[AllowAnonymous]` | 4 / 4 | none (`support/csharp/web/aspnet/` covers routes only) | Missing; adjacent ASP.NET Core authorization, not Identity core. |

### System.Text.Json

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| `JsonSerializer.Serialize` | 13 calls | `support/csharp/language/library-text.yaml` | Signature present (`Serialize: System.String`); 13 unique outside call links. |
| `JsonSerializer.Deserialize` | 23 calls | `support/csharp/language/library-text.yaml` (no entry) | Generic `ext:System.Text.Json.JsonSerializer.Deserialize` calls: 21 unique links (23 call sites); no library return type. |
| `JsonSerializer.SerializeToUtf8Bytes` | 2 calls | same (no entry) | 2 generic outside call links; no library return type. |
| `JsonSerializer.DeserializeAsync` | 1 call | same (no entry) | 1 generic outside call link; no library return type. |
| `JsonSerializer.IsReflectionEnabledByDefault` | 3 property reads | same (no entry) | Missing typed member. |
| `JsonSerializerOptions` | 10 source lines | same (no entry) | Missing library type/signatures. |
| `JsonSerializerContext` subclasses / `[JsonSerializable]` | 5 / 18 | no rule; generic C# base link | 5 `EXTENDS ext:JsonSerializerContext` found; 18 `[JsonSerializable]` have no rule/fact. |
| `[JsonPropertyName]` / `[JsonIgnore]` / `[JsonConverter]` | 34 / 1 / 1 | none | 0 JSON attribute facts/rules. |
| `JsonNamingPolicy` / `JsonSerializerDefaults` | 1 / 1 | no entry | Missing library types. |
| `JsonDocument` / `JsonElement` / `JsonNode` / `Utf8JsonReader` / `Utf8JsonWriter` | 0 | none | Not observed in this corpus. |

Total serializer calls: 39 (13 + 23 + 2 + 1); 37 unique function-to-target links because repeated `Deserialize` calls in one function collapse to one link.

### xUnit / NUnit

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| xUnit test projects (`xunit.v3.mtp-v2`) | 4 functional test projects | `support/csharp/test/xunit/` | Folder has `about.yaml` and `library.yaml` only; no example and no `rules.yaml`. |
| `[Fact]` / `[Theory]` / `[InlineData]` | 14 / 19 / 38 (33 test methods, 38 theory rows) | none | Missing: no test attribute rules or facts; test methods stay ordinary functions. |
| xUnit `Assert` calls | 81 calls, 9 distinct methods across 4 projects | `support/csharp/test/xunit/library.yaml` (15 method names) | 8 of 9 used methods are in the library; all 9 names resolve as generic `ext:Xunit.Assert.*` calls (53 unique links; 81 call sites). `Assert.All` (1 call) is missing from the library. |
| NUnit packages, usings, attributes, asserts | 0 | none | Not observed; no NUnit support folder. |

xUnit assert distribution: `Equal` 59, `NotNull` 11, `True` 2, `Null` 2, `False` 1, `NotEqual` 2, `Contains` 2, `Empty` 1, `All` 1.

### Azure / AWS SDK usage

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| Direct Azure SDK namespaces/clients (`using Azure.*`, Blob/KeyVault/etc.) | 0 | none (`support/cloud/azure/` does not exist) | Not observed; 0 Azure SDK links. |
| Azure Aspire package references | 3 project references (2 `Aspire.Azure.AI.Extensions.OpenAI`, 1 `Aspire.Hosting.Azure.AppContainers`) | none | No cloud/azure support for C# Aspire; generic outside calls only. |
| Azure composition calls (`AddAzureContainerAppEnvironment` / `AddOpenAIClientFromConfiguration`) | 1 / 2 | none | Missing as cloud resources or SDK operations. |
| AWS SDK packages/usings/calls (`AWSSDK.*`, `Amazon.*`, `AWS.*`) | 0 / 0 / 0 | `support/cloud/aws/*` covers CDK, CloudFormation and Terraform only; `rules/calls/aws.json` gates do not include C# SDK packages | Not observed; 0 AWS SDK links. |
| Azure/AWS SDK operation links in graph | 0 | — | 0 found. |

## Ranked gaps

1. **System.Text.Json serializer/options signatures and JSON attributes.**
   Missing: 39 serializer call sites have only one library signature (`Serialize`), and 54 JSON attribute lines (`JsonPropertyName` 34, `JsonIgnore` 1, `JsonConverter` 1, `JsonSerializable` 18) plus 10 `JsonSerializerOptions` lines have no rule/fact. First bounded task: add `Deserialize`, `SerializeToUtf8Bytes`, `DeserializeAsync` return types and `JsonSerializerOptions`/`JsonSerializerContext`/`JsonSerializerDefaults`/`JsonNamingPolicy` types to `support/csharp/language/library-text.yaml`; add a small attribute-fact rule if `JsonPropertyName`/`JsonIgnore`/`JsonConverter`/`JsonSerializable` are to be kept in the graph. Proof sketch: input a DTO with `[JsonPropertyName("user_id")]` and `[JsonIgnore]`, then `JsonSerializer.Deserialize<UserDto>(json)` and `JsonSerializer.SerializeToUtf8Bytes(user)`; expect typed return `UserDto`/`byte[]`, attribute facts on the fields, and no link guessed for a project-local `Deserialize` method or an unknown JSON attribute. Lookalike: `JsonSerializer.Serialize` stays as today.
2. **ASP.NET Identity `UserManager` and `SignInManager` calls.**
   Missing: 14 `UserManager` method calls, 3 `UserManager` property checks and 5 `SignInManager` method calls have 0 typed outside call links. First bounded task: add `support/csharp/web/identity/library.yaml` with `Microsoft.AspNetCore.Identity.UserManager<TUser>`, `SignInManager<TUser>`, their common methods (`FindByNameAsync`, `FindByIdAsync`, `FindByEmailAsync`, `FindByLoginAsync`, `CreateAsync`, `AddClaimsAsync`, `AddLoginAsync`, `CheckPasswordAsync`, `GetSecurityStampAsync`, `PasswordSignInAsync`, `SignInAsync`, `SignOutAsync`, `CreateUserPrincipalAsync`) and the `SupportsUser*` properties; add those forms to the existing identity example. Proof sketch: input `_users.FindByNameAsync(name)` and `_signin.PasswordSignInAsync(...)`; expect typed calls to `ext:Microsoft.AspNetCore.Identity.UserManager.FindByNameAsync` / `SignInManager.PasswordSignInAsync` (or library return types), existing 7 `AspNet*` tables unchanged; lookalike: a project `class UserManager` call keeps its project link, and an unknown method gives nothing.
3. **xUnit test attributes and missing `Assert.All` library entry.**
   Missing: 14 `[Fact]`, 19 `[Theory]` and 38 `[InlineData]` lines have no rule/fact, and `Assert.All` (1 call) is absent from `support/csharp/test/xunit/library.yaml`. First bounded task: add `support/csharp/test/xunit/rules.yaml` to record test method facts for `[Fact]`/`[Theory]`/`[InlineData]`, add `Assert.All` to the library, and add a small `support/csharp/test/xunit/example/`. Proof sketch: input a `[Fact]` method, a `[Theory]` with two `[InlineData]` rows and an `Assert.All` call; expect test facts on the two methods and a typed `Xunit.Assert.All` call; lookalike: a method without an xUnit attribute and a `[Test]`/NUnit method get no xUnit fact, and no NUnit folder is added until a real NUnit project is present.
4. **Azure/AWS SDK gate and operation support (deferred; 0 observed SDK calls).**
   Missing: no C# AWS SDK package gate in `rules/calls/aws.json` (`AWSSDK.`/`Amazon.` are absent), no C# AWS SDK library/operation examples, and no Azure cloud folder for direct Azure SDK or Aspire composition calls. First bounded task (blocked on adding a public C# repository that actually uses an SDK): add the C# AWS SDK gate and prove one operation end to end, e.g. `PackageReference Include="AWSSDK.S3"` with `await _s3.PutObjectAsync(new PutObjectRequest { Bucket = "media", Key = "k" }, ct)` giving `WRITES` to bucket `media` for `PutObject`; lookalike: a local class's `PutObjectAsync` gives nothing, and a project without an AWS SDK gate does not change. Do not implement from a synthetic-only rule: this corpus has 0 AWS SDK calls and 0 direct Azure SDK calls; Azure usage is Aspire packages/composition only.

## Open

- Only one public C# repository was available; no second repository was compared. Frequencies are from that sample, not a broad C# survey.
- eShop's unit-test projects use MSTest; xUnit v3 appears only in the four functional test projects, and NUnit is absent. MSTest was not counted as xUnit/NUnit.
- No direct Azure or AWS SDK clients are used in the sample; Azure appears through Aspire package references and one `AddAzureContainerAppEnvironment` call. Cloud SDK gap frequency is therefore zero, not a measured small number.
- JSON and xUnit attributes have no dedicated graph normal form today; the ranked candidates assume facts on existing nodes unless a new question needs another node kind.
