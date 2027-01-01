# Terraform: from resources for code to a readable infrastructure

Measured 2026-12-31 with public projects: `terraform-aws-github-runner` (277 `.tf` files with TypeScript functions), `terraform-aws-eks` (87) and `terraform-aws-lambda` (103).

## Today
- `.tf` files are read and computed: variables, locals, `count`, `for_each`, `dynamic`, local modules, outputs.
- Queues, topics, tables, buckets, functions, rules and streams of AWS become nodes, with triggers, dead letters and the code of a function.

## What is missing, in this order
1. **A block is one node.** A block of a module that several roots call gives a node for each of them: one `aws_lambda_function.this` stands in the graph 14 times or more. (T1268)
2. **A project of only Terraform has an index.** `terraform-aws-eks` gives 0 files: a file counts only if it holds a resource that the table knows. (T1269)
3. **Modules.** Who calls a module, with which values; a module from a registry or from git is a name outside of the project, as a package is. (T1270)
4. **Names that are looked up.** `data` blocks and references join what one folder creates to what another uses. (T1271)
5. **Settings of a function.** `environment` of a function meets the setting that its code reads. (T1272)
6. **Who may do what, and what reaches what:** IAM and security groups. First a check on real questions, then a ticket.

## Not planned
State files, plans, real accounts, values of secrets, the source of modules that are not in the repository. Other providers (Google, Azure, Kubernetes) come by table, when a real project needs them.

## Rules
- The language is general: blocks, references and modules work for each provider. Only kinds and links stand in `support/cloud/<provider>/<service>/terraform.yaml`.
- A lean graph: resources and modules are nodes; variables, outputs and locals are fields of their module, as fields of a class are.
- Secrets: names, never values.
- What the released grafel had: `internal/extractors/hcl/` on `main` and its issues 3527, 3534, 3549 and 6870 (two nodes for one file).
