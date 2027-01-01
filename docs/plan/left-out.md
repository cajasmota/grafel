# Abilities of the old grafel that the new one may not get

Candidates, not decisions (owner, 2027-01-01: document them, revisit later). Look at this list before the new version replaces `main`. Sources: the MCP tools, commands and skills on `main`, and the abilities in `docs/coverage/registry.json`.

An ability comes back when a real question of an agent needs it and the answer can be right. That the old one had it is no reason.

## Decided: these do not come back
| Ability | Reason | Instead |
|---|---|---|
| Background service | memory, lost connections | the program runs when a question comes |
| File watchers, Git and agent hooks | they act without being asked | the index is renewed with a question |

## Proposed: leave out
| Ability (old tool) | Reason | Instead |
|---|---|---|
| Where code writes logs, metrics, traces | exact text | grep |
| Text templates: log formats, translations (`template_patterns`) | exact text | grep |
| Unsafe input up to a dangerous call, vulnerabilities (`security_findings`, `data_flows`) | partly guessed; a false all-clear is dangerous | special scanners |
| Secrets in code (`secrets`) | exact text, other tools are better | special scanners |
| Licenses of packages (`license_audit`) | no question about the structure of code | special tools |
| Functions without side effects (`pure_functions`) | cannot be certain | `callees`, `show` |
| Control flow and use of variables in one function (`control_flow`, `def_use`) | an agent reads the function itself | `show` |
| Confidence of a link | a link is right, or it is "not known" | open links are counted |
| Communities of the graph (`clusters`) | a computed group has no meaning of its own | `modules` |
| Comparison of an old and a new system (`literal_parity`, `stub_detector`, `response_shape_diff`, `auth_posture_diff`) | made for one kind of migration | none |
| Tests that can never fail (`contract_test_effectiveness`) | a judgement | none |
| Roles for agents (`consult`, personas) | no ability of a graph | the agent itself |

## Open: worth a second look
| Ability (old tool) | For | Against |
|---|---|---|
| Functions without a known caller (`find_dead_code`) | a frequent question before a cleanup | only candidates: hooks and reflection hide callers; never call it dead code |
| Difference of two versions (`diff`, `pr_impact`) | useful in a review | needs two graphs |
| Generated documentation (`docgen`, tech-docs, business-docs) | near to the vision: flows and business logic of an unknown code base | large; could be a skill on top of the answers |
| Notes and decisions kept with the code (`findings`, `apply_doc_semantics`) | answers the question why | they become old without notice |
| An agent completes missing links (`repairs`, `enrichments`, `resolve`) | closes gaps that code alone cannot | guesses must never look like facts |
| Patterns of a project (`patterns`) | how things are done here | agents find them by examples |
| Security report over access rules (`auth_coverage`) | which endpoint has no guard | only after the guards are complete |
| Export of the graph (GraphML, Cypher) | use in other tools | graph.db is open SQLite |
| Anonymous quality report (`feedback`) | reports of users help | `report` covers a part |

## Not on this list
Missing but planned abilities stand in better-than-old.md (templates of views, feature flags, and the partial ones). The dashboard is milestone M8.
